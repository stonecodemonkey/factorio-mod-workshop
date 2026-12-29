# Trials: does the kit guide a person to a good mod?

The kit is a guided tour for people who don't program. So a trial looks at two things: whether the mod is good, and whether the person was led there, with questions they can answer and nothing they have to know. It isn't a contest between Claude with and without the kit, and no trial runs without it.

Each trial gives a fresh Claude Code session the kit and a newcomer's wish, and nothing else. When the session has ended, hidden checks score the mod.

| File | What it is |
| --- | --- |
| `<trial>/person.md` | What the person wants, knows and decides. Fixed before the run. Replies come from it, and nothing in it tells the session how to build |
| `<trial>/check.py`, `checks/` | The hidden checks. Fixed before the run; the session never sees them |
| `<trial>/reference/` | A minimal mod that passes them, which shows the checks are fair |
| `run_turn.py` | Sends one message to the session and records the reply, time and cost |
| `<trial>/results.md` | What happened, to the mod and to the person |

The mod is built outside this workspace. The session may not read this workspace, `install` into the real game or open the visible game.

These are smoke tests. A few runs prove little, so don't quote them as proof that the kit works.
