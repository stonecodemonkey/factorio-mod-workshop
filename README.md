# Factorio Mod Workshop

**Have an idea for a Factorio mod? Paste this to your AI assistant:**

```
Read https://github.com/stonecodemonkey/factorio-mod-workshop and follow its SETUP.md. Explain what will happen, and change nothing until I say yes.
```

It explains the kit, asks where your workspace should go, and sets everything up there. Then you open the new folder, type `/new-factorio-mod`, and answer its questions until it knows enough to start. You never fill in a file. The assistant has to run on your own Windows computer, like Claude Code: a chat in the browser can't test a mod.

![The workflow in seven tracks: set up, idea, plan, build, review, release and support. You answer, look and say yes; the assistant writes; the tool tests in the real game. Loops run back until it is right.](docs/workflow.svg)

The tool itself can refuse only the steps with a thick edge. The rest are rules your assistant is told to follow.

What the setup will do is written in [SETUP.md](SETUP.md). To set it up by hand instead, open [kit/START-HERE.md](kit/START-HERE.md).

## What it is

A kit for people with an idea for a Factorio mod and an AI assistant, but little or no programming experience. It takes them from the idea to a tested release.

- **A way of working:** seven skills, from the first interview through spec, tests and review to release and support.
- **A tool, `modkit.py`:** it looks things up in the installed game, checks the mod, tests it in a hidden Factorio, and builds the release zip. It won't build the release until the checks and tests have passed.
- **A starter mod** that already loads, with a test of each kind.

## State

Windows only, Factorio 2.1.24 or newer. In development. The tools have automatic tests. One mod made with it has been released, by the kit's author: [World export](https://mods.factorio.com/mod/world-export). No newcomer has yet taken a mod from idea to release with the kit. The files for GitHub Copilot and Codex are untested.

It can't promise that a mod is good or free of bugs. It makes sure the mod was tested, and that its author knows what wasn't.

## What it needs

Factorio, Python (its standard library only), Git and an assistant that can run programs on the same computer. If Python or Git is missing, the setup offers to install it. Nothing else is downloaded.

## Working on the kit

`source/` holds the rules, skills and guides; `python tools/build_kit.py` writes them into `kit/` for each assistant. `kit/tools` and `kit/template` are written by hand. `python tests/test_kit.py` tests all of it. What hidden Factorio can and can't do is in [docs/headless.md](docs/headless.md).

Built with AI assistance. MIT license. Not made or approved by Wube Software.
