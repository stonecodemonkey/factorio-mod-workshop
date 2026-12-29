# Start here

You have an idea for a Factorio mod. You don't need to know how to program. You do need to know what you want, to try what gets built, and to say when it isn't right.

An AI assistant writes the mod. This kit gives it a way of working, and tools that check the result in the real game.

**You need**
- Windows. macOS and Linux haven't been tested, and the tools stop there.
- Factorio 2.1.24 or newer, installed on this computer
- An AI assistant that can run programs on this computer:

| Assistant | State |
| --- | --- |
| Claude Code | The one this kit is developed with |
| GitHub Copilot, agent mode in VS Code | Beta: the files are here, but nobody has built a mod with them yet |
| ChatGPT's Codex, running on this computer | Beta, as above. Its locked room may stop it from starting Factorio |
| A chat in the browser | Won't work: it can't run the tests |

Assistants cost money or have limits. A mod takes many messages, so start small.

## The first hour

**1. Install Python.** Get it from [python.org](https://www.python.org/downloads/). In the installer, tick **Add python.exe to PATH**. Open a terminal (press the Windows key, type `terminal`, press Enter) and type:

```
python --version
```

It should answer with 3.9 or higher.

**2. Install Git.** Get it from [git-scm.com](https://git-scm.com/downloads). The suggested choices are fine. Open a **new** terminal and type:

```
git --version
```

**3. Tell Git who you are.** This name and address go into your project's history, and everyone can read them if you publish it. A nickname is fine. If you have a GitHub account, use its no-reply address, from Settings, Emails.

```
git config --global user.name "your-nickname"
git config --global user.email "your-no-reply-address"
```

**4. Check everything.** In the terminal, go to the folder this file is in, then run the doctor:

```
cd "C:\path\to\this\folder"
python tools\modkit.py doctor
```

It names anything that is missing and how to fix it.

**5. Make your mod's folder.** Choose a short name with small letters and dashes:

```
python tools\modkit.py new my-first-mod
```

It prints where the folder is.

**6. Open that folder in your assistant**, not this one, and say what you want:

> I want a mod that shows me which chests are almost empty. Use the mod-idea skill.

It will ask you a few questions. From there it leads you step by step, and each time you are needed, it ends with **Your turn**.

## What it will ask permission for

| It asks to | |
| --- | --- |
| Run `python tools/modkit.py ...` | Yes. This is how it tests |
| Create or change files inside your mod's folder | Yes |
| Save a commit | Yes, if you like the result. It is a point you can go back to. Before the first one, it shows you the name and address your commits carry |
| Run `install --yes` or `uninstall --yes` | Read what it says first. This changes your own mods folder |
| Change or delete something outside your mod's folder | No. Ask why |
| Start or close Factorio some other way | No |
| Download or install another program | Not needed. Ask why |
| Know a password, or publish something for you | No. You upload the mod yourself |

## Your part

- **Say no.** If something isn't what you meant, say so. That is the most useful thing you can do.
- **Look at it yourself.** Tests can't tell whether a mod is pleasant to use.
- **Understand it.** Before a release you should be able to say what the mod does to a save. Ask until you can.
- **Try new mods on a copy of your save.**

## More

- [Words you will meet](docs/glossary.md)
- [When something goes wrong](docs/troubleshooting.md)
- [Lessons from real mods](docs/lessons.md)
- [Writing tests](docs/testing.md), mostly for your assistant

This kit isn't made or approved by Wube Software, the makers of Factorio.
