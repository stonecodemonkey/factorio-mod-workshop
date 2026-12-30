# Factorio Mod Workshop: working on the kit

This repo makes the kit in `kit/`. The rules in `kit/AGENTS.md` are for people building a mod with it, not for work here. If the person wants to make a mod, not change the kit, follow `SETUP.md` instead of this file. If their mod's folder already exists beside this one, tell them to open that.

- `source/` is the one source of the rules, skills and guides. Edit there, then run `python tools/build_kit.py`. Never edit the generated files in `kit/`.
- `SETUP.md` is what a visitor's assistant follows, sent there by the one sentence in the README. That sentence is also in `source/START-HERE.md`; keep them the same.
- `kit/tools/` (modkit.py and the test drivers) and `kit/template/` are written by hand.
- `docs/workflow.svg`, shown in the README, is drawn by `python tools/build_diagram.py`. Change it there when the workflow changes.
- `spike/` answered stage 0's questions. The answers are in `docs/headless.md`.
- Tests: `python tests/test_kit.py files` needs no game; `game` starts about 40 hidden games. Run both after a change to `kit/tools` or `kit/template`.

## Rules

- **The kit is a guided tour for people who don't program.** Judge every change by whether it leads such a person to a good mod. Don't measure it against an assistant without the kit.
- **No outside dependencies.** Python standard library only. Nothing copied, downloaded or required from other repos or packages.
- Never put game files (art, locale, prototype dumps) or anything personal in the repo.
- Hidden games must never reach Steam: blueprint sync stays off, and any cloud line but the known harmless one stops the run.
- A visible game must use the player's normal settings: with its own settings folder it could replace theirs in Steam Cloud.
- A pass needs exit code 0 and the run's token.
- Text in `source/` is read by people who don't program: plain words, short sentences.
- Claim only what was tested. Copilot and Codex stay "beta" until someone has built a mod with them.
- Commit, push and publish only when asked.
