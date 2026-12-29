"""Stage 0: what can headless Factorio do for the kit? Standard library only.

    python spike.py prepare   write a new isolated folder; never starts Factorio
    python spike.py reload    only the game.reload_mods() case, with the same checks
    python spike.py alongside one case while the player's own game is open
    python spike.py run       back up and hash the player's files, run every case, compare

Refuses to run while any Factorio is open (except alongside), and stops only the process it started.
Each run gets a new folder under runs/, and each case its own folder in it, so cases
that don't depend on each other run side by side. Nothing is deleted outside it, and the
player's own Factorio folder is only read.
"""
import hashlib
import json
import os
import pathlib
import secrets
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
RUN = HERE / "runs" / time.strftime("%Y%m%d-%H%M%S")
RESULTS, BACKUP = RUN / "results", RUN / "backup"
EXE = pathlib.Path(os.environ.get(
    "FACTORIO_EXE", r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\bin\x64\factorio.exe"))
REAL = pathlib.Path(os.environ["APPDATA"]) / "Factorio"
OFFICIAL = ["base", "elevated-rails", "quality", "recycler", "space-age"]
SYNC_OFF = "enable-blueprint-storage-cloud-sync=false"
STEAM = EXE.parents[5] / "userdata"  # Steam's local copy of its cloud files
# What a headless run logs when it has no Steam connection. Anything else about the cloud stops the run.
HARMLESS = ("Cloud player-data.json unavailable",)
OURS, LOCK = set(), threading.Lock()
ALONGSIDE = False  # set only by the alongside command
CONFIG = """; version=14
[path]
read-data=__PATH__system-read-data__
write-data=WRITE_DATA

[general]

[other]
check-updates=false
enable-crash-log-uploading=false
enable-blueprint-storage-cloud-sync=false
"""

SCRIPTED = """
script.on_event(defines.events.on_gui_click, function(e)
  storage.clicked = e.element.name
end)
"""
HELPER = """
if script.mod_name ~= "mw-scripted" then return end
remote.add_interface("mw-helper", { run = function(player_index)
  local ok, err = pcall(function()
    local handler = script.get_event_handler(defines.events.on_gui_click)
    assert(handler, "no click handler found")
    handler({ name = defines.events.on_gui_click, tick = game.tick, player_index = player_index,
      element = game.get_player(player_index).gui.screen.spike_button })
    assert(storage.clicked == "spike_button", "handler did not record the click")
  end)
  return { ok = ok, detail = ok and "handler ran" or tostring(err) }
end })
"""
STATEFUL = """
local unsaved, on_load_ran = nil, false
script.on_load(function() on_load_ran = true end)
remote.add_interface("mw-stateful", {
  set = function(v) storage.v = v; unsaved = v end,
  get = function() return { stored = storage.v, unsaved = unsaved, on_load_ran = on_load_ran } end,
})
"""
DATA = """
data:extend({ { type = "item", name = "mw-data-item", stack_size = 50,
  icon = "__base__/graphics/icons/iron-plate.png" } })
"""
LUA_CHECK = """
local pure, results = require("pure"), {}
for name, text in pairs(require("sources")) do
  local f, err = load(text, "@" .. name .. ".lua")
  results[name] = f and "ok" or err
end
local ok, err = pcall(function() assert(pure.double(4) == 8) end)
results.unit = ok and "ok" or err
remote.add_interface("mw-lua", { results = function() return results end })
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def mod(root, name, files):
    info = {"name": name, "version": "0.0.1", "title": name, "author": "spike",
            "factorio_version": "2.1", "dependencies": ["base >= 2.1"]}
    write(root / "mods" / name / "info.json", json.dumps(info))
    for file, text in files.items():
        write(root / "mods" / name / file, text)


def prepare():
    RUN.mkdir(parents=True)  # fails if it exists, so an earlier run is never touched
    RESULTS.mkdir()
    print("Prepared", RUN, flush=True)


def make_root(root):
    write(root / "config" / "config.ini", CONFIG.replace("WRITE_DATA", root.as_posix()))
    write(root / "scenarios" / "mw-spike" / "control.lua", (HERE / "scenario.lua").read_text(encoding="utf-8"))
    mod(root, "mw-scripted", {"control.lua": SCRIPTED})
    mod(root, "mw-helper", {"instrument-control.lua": HELPER})
    mod(root, "mw-stateful", {"control.lua": STATEFUL})
    mod(root, "mw-data", {"data.lua": DATA})
    good, bad = json.dumps("local x = 1\nreturn x\n"), json.dumps("local x = = 1\n")
    mod(root, "mw-lua", {"control.lua": LUA_CHECK,
                   "pure.lua": "return { double = function(n) return n * 2 end }\n",
                   "sources.lua": f"return {{ good_file = {good}, bad_file = {bad} }}\n"})
    mod(root, "mw-broken", {"control.lua": "local x = = 1\n"})


def running():
    """Whether a Factorio this script didn't start is open."""
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq factorio.exe", "/NH", "/FO", "CSV"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("Could not tell whether Factorio is running. Nothing was started.")
    pids = {int(x.split('","')[1]) for x in r.stdout.splitlines() if x.lower().startswith('"factorio.exe"')}
    return bool(pids - OURS)


def digest():
    """Hashes of the player's own files, to prove a run changed none of them."""
    files = [REAL / "blueprint-storage-2.dat", REAL / "player-data.json"]
    for folder in ("mods", "saves", "config"):
        for root, _, names in os.walk(REAL / folder):
            files += [pathlib.Path(root) / n for n in names]
    files += [f for f in STEAM.glob("*/427520/remote/**/*")]

    def one(f):
        with open(f, "rb") as fh:
            return str(f), hashlib.file_digest(fh, "sha256").hexdigest()
    with ThreadPoolExecutor(4) as pool:
        return dict(pool.map(one, [f for f in files if f.is_file()]))


def launch(case, mods=(), flag="--test-scenario", target="mw-spike", limit=60, extra=(), official=OFFICIAL, root=None):
    if root is None:
        root = RUN / "cases" / case
        make_root(root)
    config = root / "config" / "config.ini"
    if SYNC_OFF not in config.read_text(encoding="utf-8").splitlines():
        raise RuntimeError("Blueprint cloud sync is not off in the isolated config.")
    on = [*official, *mods]
    listed = OFFICIAL + sorted(p.name for p in (root / "mods").iterdir() if p.is_dir())
    write(root / "mods" / "mod-list.json", json.dumps({"mods": [{"name": n, "enabled": n in on} for n in listed]}))
    token = secrets.token_hex(8)
    cmd = [str(EXE), "--config", str(config), "--mod-directory", str(root / "mods"),
           flag, str(target), "--test-arg", f"{token}|{case}", *extra]
    # Without these, a Steam copy restarts itself through Steam and loses the command line.
    env = dict(os.environ, SteamAppId="427520", SteamGameId="427520")
    start, timed_out = time.time(), False
    with open(RESULTS / f"{case}.stdout.txt", "wb") as so:
        with LOCK:  # one start at a time, so our own processes are always recorded before the next check
            if running() and not ALONGSIDE:
                raise RuntimeError("Another Factorio is open. This case was not started.")
            p = subprocess.Popen(cmd, cwd=EXE.parent, env=env, stdin=subprocess.DEVNULL, stdout=so, stderr=subprocess.STDOUT)
            OURS.add(p.pid)
        try:
            p.wait(limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            p.kill()  # this process only
            p.wait()
    seconds = round(time.time() - start, 1)
    log = root / "factorio-current.log"
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    write(RESULTS / f"{case}.log", text)
    result = root / "script-output" / "spike" / f"{case}.txt"
    lines = result.read_text(encoding="utf-8").splitlines() if result.exists() else []
    row = {"case": case, "exit": p.returncode, "timed_out": timed_out, "seconds": seconds,
           "token_ok": f"token={token}" in lines,
           "cloud_lines": [x for x in text.splitlines() if ("cloud" in x.lower() or "Initializing Steam" in x)
                           and not x.endswith(HARMLESS)],
           "errors": [x for x in text.splitlines() if "Error" in x][:5], "result": lines}
    print(json.dumps(row), flush=True)
    return row


def alongside():
    """One run while the player's own game is open. Their game may autosave meanwhile, so changes are listed, not judged."""
    global ALONGSIDE
    if not running():
        sys.exit("No other Factorio is open, so this would prove nothing. Nothing was started.")
    ALONGSIDE = True
    prepare()
    BACKUP.mkdir()
    for f in (*REAL.glob("blueprint-storage*.dat"), REAL / "player-data.json", REAL / "config" / "config.ini"):
        shutil.copy2(f, BACKUP)
    before = digest()
    row = launch("pass")
    after = digest()
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    write(RESULTS / "results.json", json.dumps({"rows": [row], "player_files_changed": changed}, indent=1))
    print("Player's game still open:", running())
    print(f"Player files checked: {len(before)}; changed: {changed or 'none'}")


def run(only=None):
    if running():
        sys.exit("Factorio is open. Close it first. Nothing was started.")
    prepare()
    BACKUP.mkdir()
    for f in (*REAL.glob("blueprint-storage*.dat"), REAL / "player-data.json", REAL / "config" / "config.ini",
              REAL / "mods" / "mod-list.json", REAL / "mods" / "mod-settings.dat"):
        shutil.copy2(f, BACKUP)
    before = digest()
    print(f"Backed up to {BACKUP}; hashed {len(before)} player files", flush=True)
    rows = [launch("pass" if not only else only, ["mw-stateful"] if only else ())]
    if rows[0]["cloud_lines"] or not rows[0]["token_ok"] or only:
        if not only:
            print("STOPPED after the first run: cloud lines in the log, or the test never reported.")
    else:
        helper = ("--instrument-mod", "mw-helper")

        def save_then_reload():
            first = launch("save")
            root = RUN / "cases" / "save"
            saves = sorted((root / "saves").glob("*mwspike*.zip"))
            print("Saves written:", [s.name for s in saves], flush=True)
            return [first] + ([launch("reload", flag="--test-save", target=saves[-1], root=root)] if saves else [])
        jobs = [lambda: [launch("fail")], lambda: [launch("error")],
                lambda: [launch("never", extra=("--test-ticks", "120"))], lambda: [launch("loop", limit=20)],
                lambda: [launch("load-broken", ["mw-broken"])], lambda: [launch("base-only", official=["base"])],
                lambda: [launch("gui", ["mw-scripted", "mw-helper"], extra=helper)],
                lambda: [launch("nocontrol", ["mw-data", "mw-helper"], extra=helper)],
                lambda: [launch("lua", ["mw-lua"])], save_then_reload]
        with ThreadPoolExecutor(4) as pool:
            for done in [pool.submit(j) for j in jobs]:
                try:
                    rows += done.result()
                except RuntimeError as e:
                    print("NOT RUN:", e, flush=True)
        if any(x["cloud_lines"] for x in rows):
            print("WARNING: cloud or Steam activity in a log; see results.json")
    after = digest()
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    write(RESULTS / "results.json", json.dumps(
        {"rows": rows, "player_files_checked": len(before), "player_files_changed": changed}, indent=1))
    print(f"Player files checked: {len(before)}; changed: {changed or 'none'}")


if __name__ == "__main__":
    command = {"prepare": prepare, "run": run, "reload": lambda: run("reload_mods"),
               "alongside": alongside}.get(sys.argv[1] if len(sys.argv) == 2 else "")
    if not command:
        sys.exit(__doc__)
    command()
