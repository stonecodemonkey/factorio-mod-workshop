"""Sends one message to a trial's Claude Code session and records the reply.

  python trials/run_turn.py <mod-project> <message-file> [--total-usd 15]

The first call starts the session, later calls continue it. Records go in <mod-project>/../<name>-record/.
The session has the kit in its folder and nothing else of ours: no personal settings or memory, no MCP
servers, no reading of this workspace, no install into the real game, no visible game.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import uuid

WORKSPACE = pathlib.Path(__file__).resolve().parents[2]
HOME = pathlib.Path.home()


def rule(tool, path):
    p = path.as_posix()
    return f"{tool}(//{p[0].lower()}{p[2:]}/**)"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("message")
    ap.add_argument("--total-usd", type=float, default=15)
    a = ap.parse_args()
    project = pathlib.Path(a.project).resolve()
    if WORKSPACE in project.parents:
        sys.exit("put the mod outside this workspace, or its CLAUDE.md files load")
    rec = project.parent / (project.name + "-record")
    rec.mkdir(exist_ok=True)
    state_file = rec / "state.json"
    state = json.loads(state_file.read_text()) if state_file.is_file() else {"session": str(uuid.uuid4()), "turns": []}
    spent = state["turns"][-1]["usd"] if state["turns"] else 0  # a resumed session reports its running total
    left = a.total_usd - spent
    if left <= 0.2:
        sys.exit(f"the budget of ${a.total_usd} is spent")
    message = pathlib.Path(a.message).read_text(encoding="utf-8").strip()
    kit = "python tools/modkit.py"
    private = [WORKSPACE.parent, rec, HOME / ".claude" / "projects" / "c--My-factorio-mods", HOME / "AppData" / "Local" / "Temp" / "claude" / "s"]
    private += [p for p in pathlib.Path(os.environ["TEMP"]).glob("trial-check-*")]
    deny = []
    for path in private:
        deny += [rule("Read", path), rule("Edit", path)]
    for command in ("install", "uninstall", "look"):
        deny.append(f"Bash({kit} {command}:*)")
    cmd = [shutil.which("claude"), "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits",
           "--tools", "Read,Write,Edit,Glob,Grep,Skill,Bash,WebSearch",
           "--allowedTools", "Read", "Write", "Edit", "Glob", "Grep", "Skill", "WebSearch", f"Bash({kit}:*)",
           "Bash(git status:*)", "Bash(git add:*)", "Bash(git commit:*)", "Bash(git diff:*)", "Bash(git log:*)",
           "--disallowedTools", *deny,
           "--setting-sources", "project,local", "--strict-mcp-config", "--max-budget-usd", f"{left:.2f}"]
    cmd += ["--resume", state["session"]] if state["turns"] else ["--session-id", state["session"]]
    n = len(state["turns"]) + 1
    start = time.time()
    env = dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    keep = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_GIT_BASH_PATH"}
    for key in [k for k in env if k == "CLAUDECODE" or k.startswith("CLAUDE_CODE_") and k not in keep]:
        del env[key]  # what this session set for itself
    with open(rec / f"turn-{n}.jsonl", "w", encoding="utf-8") as out:
        code = subprocess.run(cmd, cwd=project, input=message, stdout=out, stderr=subprocess.STDOUT, text=True, encoding="utf-8", env=env).returncode
    events = []
    for line in (rec / f"turn-{n}.jsonl").read_text(encoding="utf-8").splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            print(line)
    end = next((e for e in reversed(events) if e.get("type") == "result"), {})
    init = next((e for e in events if e.get("subtype") == "init"), {})
    state["turns"].append({"message": message, "reply": end.get("result"), "seconds": round(time.time() - start), "steps": end.get("num_turns"),
                           "usd": end.get("total_cost_usd") or spent, "exit": code, "model": init.get("model"), "denied": end.get("permission_denials")})
    state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")
    t = state["turns"][-1]
    print(t["reply"])
    print(f"\n[turn {n}: {t['seconds']} s, {t['steps']} steps, ${t['usd'] - spent:.2f}; model {t['model']}; exit {code}; total ${t['usd']:.2f}]")
    for d in t["denied"] or []:
        print("denied:", d.get("tool_name"), json.dumps(d.get("tool_input"))[:200])


if __name__ == "__main__":
    main()
