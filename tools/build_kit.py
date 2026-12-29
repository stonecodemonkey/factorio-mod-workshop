"""Writes the generated files in kit/ from source/. Standard library only.

    python tools/build_kit.py           write them
    python tools/build_kit.py --check   fail if any differs from its source

Hand-written in kit/: tools/ and template/. Everything else there is generated.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE, KIT = ROOT / "source", ROOT / "kit"
SKILL_FOLDERS = {".claude/skills": "Claude Code", ".github/skills": "GitHub Copilot", ".agents/skills": "Codex"}
HAND_WRITTEN = ("tools", "template", ".modkit")
COPILOT = """# Instructions for GitHub Copilot

Read [AGENTS.md](../AGENTS.md) in the project folder before you do anything, and follow it: it holds all the rules. The skills it names are in `.github/skills`.

- Never guess a Factorio API name: look it up with `python tools/modkit.py api`.
- After every change run `python tools/modkit.py check`, then `test`.
- Never write to the person's Factorio folder, and never weaken a test to make it pass.
"""


def wanted():
    out = {"AGENTS.md": (SOURCE / "rules.md").read_text(encoding="utf-8"), "CLAUDE.md": "@AGENTS.md\n",
           ".github/copilot-instructions.md": COPILOT,
           "START-HERE.md": (SOURCE / "START-HERE.md").read_text(encoding="utf-8"),
           "LICENSE": (ROOT / "LICENSE").read_text(encoding="utf-8")}
    for doc in sorted((SOURCE / "docs").glob("*.md")):
        out[f"docs/{doc.name}"] = doc.read_text(encoding="utf-8")
    for skill in sorted((SOURCE / "skills").glob("*/SKILL.md")):
        for folder in SKILL_FOLDERS:
            out[f"{folder}/{skill.parent.name}/SKILL.md"] = skill.read_text(encoding="utf-8")
    return out


def differences():
    files = wanted()
    have = {p.relative_to(KIT).as_posix() for p in KIT.rglob("*") if p.is_file() and p.relative_to(KIT).parts[0] not in HAND_WRITTEN}
    changed = [n for n, text in files.items() if n not in have or (KIT / n).read_text(encoding="utf-8") != text]
    return files, sorted(changed), sorted(have - files.keys())


def main():
    files, changed, extra = differences()
    if "--check" not in sys.argv[1:]:
        for n in changed:
            (KIT / n).parent.mkdir(parents=True, exist_ok=True)
            (KIT / n).write_text(files[n], encoding="utf-8", newline="\n")
        print(f"{len(files)} files, {len(changed)} written")
        changed = []
    for n in changed:
        print("differs from its source:", n)
    for n in extra:
        print("in kit/ but in no source (delete it, or add a source):", n)
    return 1 if changed or extra else 0


if __name__ == "__main__":
    sys.exit(main())
