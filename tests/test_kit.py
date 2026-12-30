"""Tests of the kit, standard library only.

    python tests/test_kit.py files    no game needed
    python tests/test_kit.py game     starts about 40 hidden games, 6 at most at once
    python tests/test_kit.py          both

Every mod is made in a new temporary folder. Nothing outside it is written.
"""
import ast
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
TEMP = pathlib.Path(tempfile.mkdtemp(prefix="modkit-tests-"))


def tool(folder, *args):
    r = subprocess.run([sys.executable, "-B", str(folder / "tools" / "modkit.py"), *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def make(case):
    code, out = tool(KIT, "new", "test-mod", "--in", str(TEMP / case), "--title", 'The "Test" Mod')
    assert code == 0, out
    return TEMP / case / "test-mod"


def change(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} not in {path}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")


def fault(case, command, file, old, new, expect):
    """Plant one fault; the command must fail and name it."""
    def run():
        p = make(case)
        change(p / file, old, new)
        code, out = tool(p, command)
        assert code != 0, "not caught:\n" + out
        assert expect in out, f"caught, but without {expect!r}:\n{out}"
    return case, run


def static(case, file, old, new, expect, also=None):
    """The same without a game: calls the file checks directly."""
    def run():
        p = make(case)
        change(p / file, old, new)
        if also:
            change(p / also[0], *also[1:])
        code = ("import sys; sys.path.insert(0, 'tools'); import modkit as m\n"
                "p, found, g = m.Project(), [], m.Game.find()\n"
                "src = {f.relative_to(m.HOME).as_posix(): m.read(f) for f in m.files_in(p.mod) if f.suffix == '.lua'}\n"
                "m.check_info(p, found); m.check_changelog(p, found); m.check_locale(p, src, found)\n"
                "r = m.gui_reserved(g); [m.check_lua(k, v, r, found) for k, v in src.items()]\nprint('\\n'.join(found))")
        out = subprocess.run([sys.executable, "-B", "-c", code], cwd=p, capture_output=True, text=True, encoding="utf-8")
        text = out.stdout + out.stderr
        assert (expect in text) if expect else not text.strip(), text or "not caught"
    return case, run


def only_standard_library():
    for f in KIT.rglob("*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) else []
            for n in names:
                assert n.split(".")[0] in sys.stdlib_module_names, f"{f.name} imports {n}"
    for f in KIT.rglob("*"):
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            assert not re.search(r"git clone|pip install|npm install|submodule|urllib|requests\.", text), f"{f} fetches something"


def kit_matches_source():
    r = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "build_kit.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def skills_are_valid():
    names = {p.parent.name for p in (ROOT / "source/skills").glob("*/SKILL.md")}
    assert len(names) == 7, names
    for n in names:
        text = (ROOT / "source/skills" / n / "SKILL.md").read_text(encoding="utf-8")
        head = re.match(r"---\nname: ([a-z-]+)\ndescription: (.+)\n---\n", text)
        assert head and head.group(1) == n and len(head.group(2)) <= 1024 and ": " not in head.group(2), f"{n}: bad header"
    rules = (KIT / "AGENTS.md").read_text(encoding="utf-8")
    assert all(f"`{n}`" in rules for n in names), "a skill is missing from the rules"


def documents_are_true():
    """Every command, test function and link the documents name must exist."""
    source = (KIT / "tools/modkit.py").read_text(encoding="utf-8")
    commands = set(re.findall(r'command\("(\w+)"', source))
    drivers = "".join((KIT / "tools/test-helper" / f).read_text(encoding="utf-8") for f in ("scenario.lua", "inside.lua"))
    for f in [*(ROOT / "source").rglob("*.md"), ROOT / "README.md", ROOT / "SETUP.md"]:
        text = f.read_text(encoding="utf-8")
        for c in re.findall(r"modkit\.py\"? (\w+)", text):
            assert c in commands, f"{f.name} names the command {c}"
        for fn in re.findall(r"\bt\.([a-z]+)\(", text):
            assert f"function t.{fn}(" in drivers, f"{f.name} uses t.{fn}"
    for f in [*KIT.glob("*.md"), *(KIT / "docs").glob("*.md"), ROOT / "README.md", ROOT / "SETUP.md"]:
        for link in re.findall(r"\]\(([^)#]+)\)", f.read_text(encoding="utf-8")):
            assert link.startswith("https://") or (f.parent / link).exists(), f"{f.name} links to {link}"


def nothing_private():
    # The names come from this computer, so the repo never holds them itself.
    email = subprocess.run(["git", "config", "--global", "--get", "user.email"], capture_output=True, text=True).stdout.strip().lower()
    home = pathlib.Path.home().as_posix().lower()
    mine = [w for w in (home, home.replace("/", "\\"), "users/" + pathlib.Path.home().name.lower(), email,
                        ROOT.parent.as_posix().lower(), str(ROOT.parent).lower()) if w]
    assert any(w in f"see {pathlib.Path.home()} here".lower() for w in mine), "this check can't find anything"
    for f in [p for d in ("kit", "source", "tools", "docs", "tests", "spike") for p in (ROOT / d).rglob("*") if p.is_file()] + [ROOT / "README.md", ROOT / "SETUP.md", ROOT / "CLAUDE.md", ROOT / "LICENSE"]:
        if ".modkit" in f.parts or "runs" in f.parts or "__pycache__" in f.parts:
            continue
        assert f.suffix in (".md", ".lua", ".py", ".json", ".txt", ".cfg", ".svg", "") , f"unexpected file {f}"
        text = f.read_text(encoding="utf-8").lower()
        for word in mine:
            assert word not in text, f"{f} holds {word}"


def new_has_everything():
    p = make("everything")
    for f in ("AGENTS.md", "CLAUDE.md", ".gitignore", ".github/copilot-instructions.md", "docs/brief.md", "docs/kit/testing.md", "tools/LICENSE",
              ".claude/skills/new-factorio-mod/SKILL.md", ".github/skills/new-factorio-mod/SKILL.md", ".agents/skills/new-factorio-mod/SKILL.md"):
        assert (p / f).is_file(), f + " is missing"
    for f in ("START-HERE.md", "AGENTS.md"):
        assert "/new-factorio-mod" in (KIT / f).read_text(encoding="utf-8"), f + " doesn't name the way in"
    assert not (p / "LICENSE").exists(), "the author picks the mod's license"


def looks_up():
    code, out = tool(KIT, "api", "LuaEntity.get_recipe")
    assert code == 0 and "get_recipe" in out, out
    code, out = tool(KIT, "api", "on_gui_click")
    assert code == 0 and "element" in out, out
    code, out = tool(KIT, "api", "LuaRecipePrototype.parameter")
    assert code == 0 and "LuaPrototypeBase.parameter: boolean" in out, "a member of the parent class:\n" + out
    code, out = tool(KIT, "api", "LuaEntity.make_everything_legendary")
    assert code == 1 and "Don't use it" in out, out


def gates_start_closed():
    p = make("closed")
    code, out = tool(p, "package", "--draft")
    assert code == 1 and "check is not run" in out, out
    code, out = tool(p, "install", "--yes")
    assert code == 1 and "package is not run" in out, out


def fill(p):
    brief, spec = p / "docs/brief.md", p / "docs/spec.md"
    brief.write_text(re.sub(r":\*\*$", ":** something", brief.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8", newline="\n")
    text = re.sub(r"^(## (?!6|7|9).*)$", r"\1\n\nnone", spec.read_text(encoding="utf-8"), flags=re.M)
    spec.write_text(text.replace("| --- | --- | --- |\n", "| --- | --- | --- |\n| 1 | A list | It opens |\n"), encoding="utf-8", newline="\n")


def approvals_hold():
    """The spec's records may change without a new approval; its design and the names in Git may not."""
    p = make("approvals")

    def git(*args):
        r = subprocess.run(["git", *args], cwd=p, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr

    def state(what):
        code, out = tool(p, "status")
        assert code == 0, out
        return re.search(rf"^  {what} +(yes|not yet|changed since)", out, re.M).group(1), out
    for what in ("brief", "spec"):
        code, out = tool(p, "approve", what, "yes")
        assert code == 1 and "says nothing yet" in out and state(what)[0] == "not yet", "an empty document was approved:\n" + out
    fill(p)
    for what in ("brief", "spec"):
        code, out = tool(p, "approve", what, "good")
        assert code == 0 and state(what)[0] == "yes", out
    change(p / "docs/spec.md", "the game answered\n", "the game answered\n\n1. Yes, on 2.1.28.\n")
    change(p / "docs/spec.md", "## 9. Progress\n", "## 9. Progress\n\nMilestone 1 is built.\n")
    assert state("spec")[0] == "yes", "a record cancelled the approval"
    change(p / "docs/spec.md", "| 1 | A list |", "| 1 | A longer list |")
    assert state("spec")[0] == "changed since", "a change of design kept the approval"

    git("config", "user.name", "Some One")
    git("config", "user.email", "one@example.com")
    s, out = state("identity")
    assert s == "not yet" and "Some One <one@example.com>" in out, out
    git("add", "-A")
    git("commit", "-q", "-m", "first")
    tool(p, "approve", "identity", "fine")
    assert state("identity")[0] == "yes"
    git("config", "user.name", "nick")
    git("config", "user.email", "nick@users.noreply.github.com")
    assert state("identity")[0] == "changed since"
    guide = (KIT / "docs/troubleshooting.md").read_text(encoding="utf-8")
    fix = re.search(r'^git rebase --root --exec "(.+)"$', guide, re.M).group(1)
    git("rebase", "-q", "--root", "--exec", fix)
    s, out = state("identity")
    assert "one@example.com" not in out and "nick@users" in out, "the guide's fix left the old address:\n" + out


def starter_text_stays_home():
    """A release can't carry the starter mod's name, author or description."""
    code, out = tool(KIT, "new", "my-first-mod", "--in", str(TEMP / "starter"))
    assert code == 0, out
    p = TEMP / "starter" / "my-first-mod"
    assert "new my-first-mod" in (KIT / "START-HERE.md").read_text(encoding="utf-8"), "START-HERE uses another starter name"
    code, out = tool(p, "package")
    assert code == 1 and "starter text for: name, author, description" in out, out
    change(p / "my-first-mod/info.json", "your name", "nick")
    change(p / "my-first-mod/info.json", "Describe your mod in one or two sentences.", "Labels chests.")
    code, out = tool(p, "rename", "chest-labels")
    assert code == 0, out
    code, out = tool(p, "package")
    assert code == 1 and "check is not run" in out, out


def renames():
    p = make("rename")
    (p / "test-mod/graphics/test-mod-set").mkdir(parents=True)
    (p / "test-mod/graphics/test-mod-set/test-mod-icon.png").write_bytes(b"test-mod")
    change(p / D, "data:extend", '-- __test-mod__/graphics/test-mod-set/test-mod-icon.png, not my-test-mod or test-mods\ndata:extend')
    code, out = tool(p, "rename", "tests")
    assert code == 1 and "already exists" in out and (p / "test-mod").is_dir(), out
    code, out = tool(p, "rename", "Bad Name")
    assert code == 1 and (p / "test-mod").is_dir(), out
    code, out = tool(p, "rename", "chest-labels", "--title", 'Chest "Labels" é')
    assert code == 0, out
    assert not (p / "test-mod").exists() and (p / "chest-labels/graphics/chest-labels-set/chest-labels-icon.png").read_bytes() == b"test-mod"
    info = json.loads((p / "chest-labels/info.json").read_text(encoding="utf-8"))
    assert (info["name"], info["title"]) == ("chest-labels", 'Chest "Labels" é'), info
    assert (p / "docs/brief.md").read_text(encoding="utf-8").startswith('# Brief: Chest "Labels" é\n')
    text = (p / "chest-labels/data.lua").read_text(encoding="utf-8")
    assert "__chest-labels__/graphics/chest-labels-set/chest-labels-icon.png, not my-test-mod or test-mods" in text, text
    left = [f for f in p.rglob("*") if f.suffix in (".lua", ".json", ".cfg") and "tools" not in f.parts
            and "test-mod" in f.read_text(encoding="utf-8").replace("my-test-mod or test-mods", "")]
    assert not left, left


def doctor_accepts_the_guides_address():
    p = make("doctor")
    address = re.search(r"\S+@\S+\.invalid", (KIT / "START-HERE.md").read_text(encoding="utf-8")).group(0).strip("`*.,")
    for value, fine in ((address, True), ("one@example.com", False)):
        subprocess.run(["git", "config", "user.email", value], cwd=p, check=True)
        code, out = tool(p, "doctor")
        assert ("becomes public" not in out) == fine, out
        assert fine or "docs/kit/troubleshooting.md" in out, out
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    subprocess.run(["git", "config", "--unset", "user.email"], cwd=p, check=True)
    r = subprocess.run([sys.executable, "-B", str(p / "tools/modkit.py"), "doctor"], capture_output=True, text=True, encoding="utf-8", env=env)
    assert r.returncode == 1 and 'git config user.email' in r.stdout and "--global" not in r.stdout, r.stdout


def wrong_folder():
    """The kit names the mods beside it, and never makes one inside the downloaded repo."""
    place = TEMP / "wrong folder"
    kit = place / "factorio-mod-workshop" / "kit"
    shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns(".modkit", "__pycache__"))
    shutil.copy2(ROOT / "SETUP.md", kit.parent)
    code, out = tool(kit, "status")
    assert code == 1 and "This is the kit" in out and "new my-first-mod" in out, out
    code, out = tool(kit, "new", "first-mod")
    assert code == 0 and (place / "first-mod/modkit.json").is_file(), out
    code, out = tool(kit, "status")
    assert code == 1 and str(place / "first-mod") in out, out


def setup_works():
    """The one sentence is the same everywhere, and SETUP.md's own commands make a workspace without global Git settings."""
    setup, readme = ((ROOT / f).read_text(encoding="utf-8") for f in ("SETUP.md", "README.md"))
    sentence = re.search(r"^Read https://.+$", readme, re.M).group(0)
    assert sentence in (KIT / "START-HERE.md").read_text(encoding="utf-8"), "START-HERE has another sentence"
    url = re.search(r"https://\S+", sentence).group(0)
    lines = [x.strip() for block in re.findall(r"```\n(.*?)```", setup, re.S) for x in block.splitlines()]
    assert f'git clone --depth 1 {url} "PLACE\\factorio-mod-workshop"' in lines, "SETUP.md downloads something else"
    place = TEMP / "set up here"  # a space, as in many user names
    shutil.copytree(KIT, place / "factorio-mod-workshop" / "kit", ignore=shutil.ignore_patterns(".modkit", "__pycache__"))
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")  # a computer where Git is new
    run = [x for x in lines if x.startswith(("python", "git -C")) and not x.endswith((" check", " test"))]
    assert len(run) == 4, run
    for line in run:
        for word, value in (("PLACE", str(place)), ("NICKNAME", "nick")):
            line = line.replace(word, value)
        line = re.sub("^python", lambda m: f'"{sys.executable}" -B', line)
        r = subprocess.run(line, capture_output=True, text=True, encoding="utf-8", env=env, cwd=TEMP)
        assert r.returncode == 0, f"{line}\n{r.stdout}{r.stderr}"
    assert "Ready." in r.stdout, r.stdout


def refuses_to_overwrite():
    make("twice")
    code, out = tool(KIT, "new", "test-mod", "--in", str(TEMP / "twice"))
    assert code == 1 and "already exists" in out, out


C, D, L = "test-mod/control.lua", "test-mod/data.lua", "test-mod/locale/en/locale.cfg"
HANDLER = "script.on_init(function() storage.crafted = {} end)"
FILES = [
    ("only the standard library", only_standard_library), ("kit matches its source", kit_matches_source), ("skills", skills_are_valid),
    ("documents are true", documents_are_true), ("nothing private", nothing_private), ("new has everything", new_has_everything),
    ("api", looks_up), ("gates start closed", gates_start_closed),
    ("new refuses to overwrite", refuses_to_overwrite), ("approvals", approvals_hold),
    ("setup", setup_works), ("wrong folder", wrong_folder), ("starter text", starter_text_stays_home), ("rename", renames), ("doctor and the address", doctor_accepts_the_guides_address),
    static("clean template", D, "stack_size = 50", "stack_size = 51", ""),
    static("empty text", L, "=Example item", "=", "is empty"),
    static("missing text", C, HANDLER, HANDLER + '\nlocal x = { "test-mod.nope" }', "test-mod.nope is missing",
           also=(L, "[item-name]", "[test-mod]\nhello=Hello\n\n[item-name]")),
    static("require in a handler", C, "storage.crafted = {} end", 'storage.crafted = {} require("counts") end', "require inside a function"),
    static("wrong changelog version", "test-mod/changelog.txt", "Version: 0.1.0", "Version: 0.2.0", "newest entry is 0.2.0"),
    static("short dashes", "test-mod/changelog.txt", "-----", "----", "exactly 99 dashes"),
    static("reserved window name", C, HANDLER, HANDLER + '\nlocal function f(p) p.gui.screen.add({ type = "label", name = "caption" }) end', "can't be named"),
    static("bad mod version", "test-mod/info.json", '"0.1.0"', '"1.0"', "version must look like"),
]


def whole_path():
    p = make("whole")
    change(p / "test-mod/info.json", "your name", "nick")
    change(p / "test-mod/info.json", "Describe your mod in one or two sentences.", "A test.")
    for step in (["check"], ["test"], ["package", "--draft"]):
        code, out = tool(p, *step)
        assert code == 0, f"{step}:\n{out}"
    code, out = tool(p, "status")
    assert out.count("passed") == 3, out
    subprocess.run(["git", "config", "user.email", "one@example.com"], cwd=p)
    code, out = tool(p, "package")
    assert code == 1 and "may become public" in out and "one@example.com" in out, out
    tool(p, "approve", "identity", "fine")
    code, out = tool(p, "package")
    assert code == 1 and "thumbnail.png is missing" in out, out
    code, out = tool(p, "install")
    assert code == 0 and "Nothing was changed" in out, out
    change(p / D, "stack_size = 50", "stack_size = 51")
    code, out = tool(p, "package", "--draft")
    assert code == 1 and "check is out of date" in out, out


def renamed_mod_works():
    p = make("renamed")
    code, out = tool(p, "rename", "chest-labels")
    assert code == 0, out
    for step in (["check"], ["test"], ["package", "--draft"]):
        code, out = tool(p, *step)
        assert code == 0, f"{step}:\n{out}"
    assert (p / "dist/chest-labels_0.1.0.zip").is_file()


def no_control():
    p = make("nocontrol")
    for f in (p / C, p / "test-mod/counts.lua", p / "tests/unit/test_counts.lua", p / "tests/inside/test_crafting.lua"):
        f.unlink()
    for step in (["check"], ["test"], ["package", "--draft"]):
        code, out = tool(p, *step)
        assert code == 0, f"{step}:\n{out}"


def finds_data():
    p = make("data")
    code, out = tool(p, "data", "electronic", "circuit")
    assert code == 0 and "item/electronic-circuit" in out, out


def notes_and_times():
    p = make("notes")
    change(p / "tests/game/test_example.lua", "return {", """return {
  ["probe"] = function(t) t.note("hello " .. 7) t.measure("adding", 1000, function() local x = 1 + 1 end) end,""")
    change(p / "tests/inside/test_crafting.lua", "return {", 'return {\n  ["probe in"] = function(t) t.note("inside " .. 8) end,')
    skill = (ROOT / "source/skills/mod-probe/SKILL.md").read_text(encoding="utf-8")
    example = re.search(r"```lua\n(.*?)```", skill, re.S).group(1)
    (p / "tests/game/probe_furnace.lua").write_text(example, encoding="utf-8")
    code, out = tool(p, "test")
    assert "what an idle furnace reports: status " in out, out
    assert code == 0 and "probe: hello 7" in out and "probe in: inside 8" in out and re.search(r"time +adding: .*\d", out), out


def updates():
    """t.updated reaches the mod's on_configuration_changed, and the guide's example has the right shape."""
    p = make("updates")
    change(p / C, HANDLER, HANDLER + """
script.on_configuration_changed(function(e)
  local mine = e.mod_changes[script.mod_name]
  if mine and mine.old_version == "0.0.9" then storage.crafted = storage.crafted or {} end
end)""")
    test = """return {
  ["an old save gets its list"] = function(t)
    local now = storage.crafted
    storage.crafted = nil
    t.updated("0.0.9")
    t.ok(storage.crafted, "made again")
    storage.crafted = now
  end,"""
    change(p / "tests/inside/test_crafting.lua", "return {", test)
    code, out = tool(p, "test")
    assert code == 0, out
    change(p / C, "storage.crafted = storage.crafted or {}", "")
    code, out = tool(p, "test")
    assert code == 1 and "made again" in out, out


def scenes_and_missing_mods():
    """Scenes run after everything else, and a mod this computer lacks is never shown as tested."""
    p = make("scenes")
    change(p / "tests/inside/test_crafting.lua", "return {", """return {
  ["scenes come later"] = function(t) t.ok(not t.player.force.technologies["automation-3"].researched, "a scene ran first") end,""")
    change(p / "modkit.json", '"quality", "recycler", "space-age"', '"quality", "recycler", "made-up-mod"')
    code, out = tool(p, "test")
    assert code == 0 and "NOT TESTED with made-up-mod" in out and "recycler, made-up-mod:" not in out, out
    assert "not with made-up-mod" in tool(p, "status")[1]
    change(p / "tests/scenes/example.lua", "assembling-machine-2", "assembling-machine-99")
    code, out = tool(p, "test")
    assert code == 1 and "scene example: builds" in out and "assembling-machine-99" in out, out


def slow_test(case, body):
    def run():
        p = make(case)
        change(p / "modkit.json", '"mod":', '"time_limit": 12,\n  "mod":')
        change(p / "tests/game/test_example.lua", "return {", f'return {{\n  ["a slow one"] = function(t) {body} end,')
        code, out = tool(p, "test")
        assert code == 1 and "timed out" in out, out
    return case, run


G = "tests/game/test_example.lua"
GAME = [
    ("idea to tested zip", whole_path), ("a renamed mod", renamed_mod_works), ("a mod with no control.lua", no_control), ("data", finds_data), ("notes and times", notes_and_times), ("a mod update", updates), ("scenes and missing mods", scenes_and_missing_mods),
    fault("syntax error", "check", C, HANDLER, "local x = = 1", "control.lua:4: unexpected symbol"),
    fault("runtime error in the mod", "test", C, HANDLER, 'script.on_event(defines.events.on_tick, function() error("planted") end)', "planted"),
    fault("load error", "test", D, "data:extend", 'error("planted")\ndata:extend', "planted"),
    fault("failing game test", "test", G, "products_finished, 2", "products_finished, 3", "got 2, want 3"),
    fault("failing unit test", "test", "tests/unit/test_counts.lua", "all[1] == 5", "all[1] == 6", "got 5"),
    fault("failing inside test", "test", "tests/inside/test_crafting.lua", "before + 2", "before + 3", "got 2, want 3"),
    fault("no update handler", "test", "tests/inside/test_crafting.lua", "return {", 'return {\n  ["u"] = function(t) t.updated("0.0.9") end,', "has no on_configuration_changed"),
    fault("lost on reload", "test", G, 'count = 3 })', 'count = 2 })', "got 2, want 3"),
    slow_test("endless loop", "while true do end"),
    slow_test("never finishes", "t.after(1000000000, function() end)"),
]


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    cases = (FILES if which in ("files", "all") else []) + (GAME if which in ("game", "all") else [])
    start, failed = time.time(), 0
    with ThreadPoolExecutor(2) as pool:  # each case can start 3 games, so 6 at most
        for name, done in [(n, pool.submit(f)) for n, f in cases]:
            try:
                done.result()
                print("ok    ", name)
            except Exception as e:  # report every case, then fail
                failed += 1
                print("FAILED", name, "\n       ", str(e).replace("\n", "\n        "))
    print(f"{len(cases) - failed} passed, {failed} failed, {time.time() - start:.0f} s; mods in {TEMP}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
