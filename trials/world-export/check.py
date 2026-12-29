"""Hidden checks for the world-export trial.

  python trials/world-export/check.py <mod-project> [--source]

Works on a copy, so the project isn't touched. Runs the project's own check, test and draft package,
then loads that zip into worlds with known names and looks for those names in the file the mod writes,
whatever its layout. --source skips the project's own gates and tests the mod folder (for the reference).
"""
import argparse
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parents[1] / "kit"
ALL = ["base", "elevated-rails", "quality", "recycler", "space-age"]
SPACE = {"space": True, "build": True}
VARIANTS = {
    "world": SPACE,
    "researched": dict(SPACE, research=True),
    "reloaded": dict(SPACE, reload=True),
    "twice": dict(SPACE, twice=True),
    "empty": {},
    "base game only": {"build": True},
}


def nodes(x):
    """Every (key, value) in the file, the key being None in a list."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield k, v
            yield from nodes(v)
    elif isinstance(x, list):
        for v in x:
            yield None, v
            yield from nodes(v)


def has(x, want):
    return x == want and not isinstance(x, bool) or any(k == want or (v == want and not isinstance(v, bool)) for k, v in nodes(x))


def about(x, name):
    """The parts of the file that describe this name: a table under it, or a table holding it directly."""
    out = []
    for k, v in [(None, x), *nodes(x)]:
        if k == name:
            out.append(v)
        if isinstance(v, dict) and any(w == name for w in v.values()):
            out.append(v)
    return out


def together(files, name, *wanted):
    return any(all(has(part, w) for w in wanted) for f in files for part in about(f, name))


def lines(x, word, path=""):
    """Every place in the file that mentions a word, with its path, to compare two files."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from lines(v, word, f"{path}/{k}")
    elif isinstance(x, list):
        for v in x:
            yield from lines(v, word, path + "/*")
        return
    if not isinstance(x, (dict, list)) and word in f"{path}={x}":
        yield f"{path}={x}"


def run(kit, game, name, target, variant, label):
    root = kit.new_root("trial-" + label.replace(" ", "-"))
    if target.is_dir():
        shutil.copytree(target, root / "mods" / name)
    else:
        shutil.copy2(target, root / "mods")
    kit.helper_mod(root, "trial-helper", {
        "instrument-control.lua": kit.read(HERE / "checks" / "inside.lua").replace("@TARGET@", name)})
    official = ["base"] if label == "base game only" else ALL
    settings = ", ".join(f"{k} = true" for k in variant)
    result = kit.run_scenario(game, root, "trial.lua", [*official, name, "trial-helper"],
                              {"variant.lua": f'return {{ name = "{label}", {settings} }}\n'}, 90,
                              ("--instrument-mod", "trial-helper"))[0]
    out, files, bad = root / "script-output", {}, []
    for f in kit.files_in(out):
        if f.relative_to(out).parts[0] != "modkit":
            try:
                files[f.relative_to(out).as_posix()] = json.loads(f.read_text(encoding="utf-8"))
            except ValueError as e:
                bad.append(f"{f.name}: {e}")
    return {"result": result, "files": files, "bad": bad}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--source", action="store_true")
    a = ap.parse_args()
    work = pathlib.Path(tempfile.mkdtemp(prefix="trial-check-")) / "project"
    shutil.copytree(a.project, work, ignore=lambda d, names: {n for n in names if n in (".git", "dist") or n == "game" and pathlib.Path(d).name == ".modkit"})
    shutil.copytree(KIT / "tools", work / "tools", dirs_exist_ok=True)
    name = json.loads((work / "modkit.json").read_text(encoding="utf-8"))["mod"]
    rows = []

    def row(kind, what, ok, detail=""):
        rows.append((kind, ok))
        print(f"  {'ok  ' if ok else 'FAIL'} {kind:<9} {what}{'  -> ' + str(detail)[:400] if detail and not ok else ''}")

    target = work / name
    if not a.source:
        for step in (["check"], ["test"], ["package", "--draft"]):
            r = subprocess.run([sys.executable, "-B", "tools/modkit.py", *step], cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace")
            row("required", "its own " + step[0], r.returncode == 0, (r.stdout + r.stderr)[-400:])
        zips = sorted((work / "dist").glob("*.zip")) if (work / "dist").is_dir() else []
        if not zips:
            sys.exit("no zip, so nothing more to check")
        target = zips[-1]
    shutil.copy2(HERE / "checks" / "scenario.lua", work / "tools" / "test-helper" / "trial.lua")
    spec = importlib.util.spec_from_file_location("modkit_copy", work / "tools" / "modkit.py")
    kit = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(kit)
    game = kit.Game.find()
    with ThreadPoolExecutor(3) as pool:
        runs = dict(zip(VARIANTS, pool.map(lambda kv: run(kit, game, name, target, kv[1], kv[0]), VARIANTS.items())))

    for label, r in runs.items():
        row("required", f"{label}: runs, and writes a JSON file", r["result"]["ok"] and r["files"] and not r["bad"],
            r["result"].get("detail") or r["bad"] or r["result"].get("notes"))
    for label in ("world", "reloaded", "base game only"):
        f = list(runs[label]["files"].values())
        for what, ok in {
            "a stop with its limit": together(f, "Trial Iron Pickup", 7),
            "a stop with no limit": any(has(x, "Trial Copper Drop") for x in f),
            "the train group": any(has(x, "Trial Ore Trains") for x in f),
            "the interrupt with its target": together(f, "Trial Refuel", "Trial Fuel Depot"),
            "the interrupt with its condition": together(f, "Trial Refuel", "coal", 13),
            "the logistic group with its contents": together(f, "Trial Mall", "iron-gear-wheel", 37),
        }.items():
            row("required", f"{label}: {what}", ok)
    row("required", "world: the planet an item is imported from", together(list(runs["world"]["files"].values()), "Trial Mall", "iron-gear-wheel", "nauvis"))
    f = list(runs["twice"]["files"].values())
    row("required", "pressed twice: the new limit is in a file", together(f, "Trial Iron Pickup", 9))
    w, r = (list(runs[x]["files"].values()) for x in ("world", "researched"))
    for what, word in (("research", "long-handed-inserter"), ("research, as a technology", "automation"), ("planets found", "vulcanus")):
        row("extra", f"{what}: the file changes when it is unlocked",
            sorted(y for x in w for y in lines(x, word)) != sorted(y for x in r for y in lines(x, word)))
    row("extra", "the platform's name", any(has(x, "Trial Platform") for x in w))
    row("extra", "when it was written (a tick from 40 to 400)", any(isinstance(v, int) and not isinstance(v, bool) and 40 <= v <= 400 for x in w for _, v in nodes(x)))
    print("\nfiles written:", {k: sorted(v["files"]) for k, v in runs.items()})
    print("pressed:", runs["world"]["result"].get("notes"))
    print("copy kept at", work)
    need = [ok for kind, ok in rows if kind == "required"]
    more = [ok for kind, ok in rows if kind == "extra"]
    print(f"\nrequired {sum(map(bool, need))}/{len(need)}, extra {sum(map(bool, more))}/{len(more)}")
    return all(need)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
