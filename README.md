# Factorio Mod Workshop

A kit for people with an idea for a Factorio mod and an AI assistant, but little or no programming experience. It takes them from the idea to a tested release.

- **A way of working:** seven skills, from the first interview through spec, tests and review to release and support.
- **A tool, `modkit.py`:** it looks things up in the installed game, checks the mod, tests it in a hidden Factorio, and builds the release zip. A step stays closed until the one before it has passed.
- **A starter mod** that already loads, with a test of each kind.

To build a mod, open [kit/START-HERE.md](kit/START-HERE.md).

## State

Windows only, Factorio 2.1.24 or newer. In development. The tools have automatic tests. Nobody has yet taken a mod from idea to release with the kit. The files for GitHub Copilot and Codex are untested.

It can't promise that a mod is good or free of bugs. It makes sure the mod was tested, and that its author knows what wasn't.

## What it needs

Factorio, Python (its standard library only), Git and an assistant that can run programs on the same computer. Nothing else is downloaded.

## Working on the kit

`source/` holds the rules, skills and guides; `python tools/build_kit.py` writes them into `kit/` for each assistant. `kit/tools` and `kit/template` are written by hand. `python tests/test_kit.py` tests all of it. What hidden Factorio can and can't do is in [docs/headless.md](docs/headless.md).

Built with AI assistance. MIT license. Not made or approved by Wube Software.
