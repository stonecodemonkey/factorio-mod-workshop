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

**The short way:** if your assistant already runs on this computer, let it do steps 1 to 5. Paste this to it:

```
Read https://github.com/stonecodemonkey/factorio-mod-workshop and follow its SETUP.md. Explain what will happen, and change nothing until I say yes.
```

**By hand:** if you don't have the kit yet, open that page in your browser, choose **Code**, then **Download ZIP**, and unzip it. This file is in its `kit` folder.

**1. Install Python.** Get it from [python.org](https://www.python.org/downloads/). In the installer, tick **Add python.exe to PATH**. Open a terminal (press the Windows key, type `terminal`, press Enter) and type:

```
python --version
```

It should answer with 3.9 or higher.

**2. Install Git.** Get it from [git-scm.com](https://git-scm.com/downloads). The suggested choices are fine. Open a **new** terminal and type:

```
git --version
```

**3. Tell Git who you are.** This name and address go into your project's history, and everyone can read them if you publish it. A nickname is fine. Don't use your real address:
- With a GitHub account, use its no-reply address, from Settings, Emails.
- Without one, use a made-up address that ends in `.invalid`, such as `your-nickname@example.invalid`. Git doesn't check it, and nobody can own it. If you open a GitHub account later, change it then.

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

**5. Make your mod's folder.** The name is only a start. You choose the real one with your assistant once the idea is clear:

```
python tools\modkit.py new my-first-mod
```

It prints where the folder is.

**6. Install your assistant**, if you don't have it yet.

*Claude Code* needs a paid Claude plan; the free one doesn't include it. Open a terminal and type:

```
irm https://claude.ai/install.ps1 | iex
```

Then open a **new** terminal and type `claude --version`. It should answer with a number. If the first command isn't recognized, the terminal isn't PowerShell: open **PowerShell** from the Windows menu instead. More help is in [Claude's own guide](https://code.claude.com/docs/en/setup).

*The beta assistants:* follow the maker's guide for [Copilot in VS Code](https://code.visualstudio.com/docs/copilot/setup) or [Codex](https://learn.chatgpt.com/docs/quickstart).

**7. Open your mod's folder in the assistant**, the one step 5 printed, not this one.

- *Claude Code:* in a terminal, go to the folder and start it. The first time, it opens your browser so you can sign in.

  ```
  cd "C:\path\to\my-first-mod"
  claude
  ```

- *Copilot:* in VS Code, choose **File**, then **Open Folder**. Say yes when it asks whether you trust the folder. Open the chat and choose **Agent** below the message box.
- *Codex:* choose the folder as your project.

Then type:

```
/new-factorio-mod
```

If your assistant doesn't know that, say: "Use the new-factorio-mod skill."

It asks you questions, one at a time, until it knows enough to start. Answer in your own words. "I don't know" and "you choose" are good answers. You never fill in a file. From there it leads you step by step, and each time you are needed, it ends with **Your turn**.

To go on another day, open the same folder and say "go on".

## What it will ask permission for

| It asks to | |
| --- | --- |
| Run `python tools/modkit.py ...` | Yes. This is how it tests |
| Run `python tools/modkit.py look ...` | Yes, when you have closed your own Factorio. It opens the game on a small test world, not your save |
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
