# Setting up a workspace: for the AI assistant

A person pointed you here because they want to make a Factorio mod. They may never have programmed. This page is for you, the assistant. Set up a workspace for them, and change nothing before they say yes.

## 1. Look, and change nothing

- Read [README.md](README.md) and [kit/AGENTS.md](kit/AGENTS.md), so you can explain the kit in your own words.
- Can you run programs on the person's own computer, and is it Windows? If not, say so and stop. A browser chat or a cloud session can't test a mod. On macOS and Linux the tools don't run.
- See what is there: `python --version` (3.9 or newer) and `git --version`.
- Find Factorio and its version. Look in `C:\Program Files (x86)\Steam\steamapps\common\Factorio`, in the other Steam libraries listed in `C:\Program Files (x86)\Steam\steamapps\libraryfolders.vdf`, and in `C:\Program Files\Factorio`. The version is in `data\base\info.json` there. It must be 2.1.24 or newer. If you can't find it, ask where it is. If they don't have the game, or it is too old, that comes first: say so and stop.
- If they say you did part of this already, check what is there and go on from that point.

## 2. Explain, then ask

Tell them in plain words, in less than a page:

- **What they get:** a folder with a small working mod, tools that test it in the real game, and a way of working that takes them from idea to release.
- **What you will do:** download this kit from GitHub, make their mod's folder, and run one test. The test starts Factorio hidden, with its own settings and saves.
- **What is missing**, if Python or Git is. Say that you would install it, that this accepts its license and the terms of Windows' own installer, and that Windows may ask them to allow changes.
- **What you won't touch:** their saves, their mods, their Factorio settings and their Git settings for other projects.
- **What it asks of them:** answering questions, looking at the result in the game, and saying when it isn't right. A mod takes many messages, which cost money or count towards their plan's limits.
- **What it can't promise:** that the mod is good or free of bugs.

Then ask three things, together:

1. Where should the workspace go? Suggest a new folder, `factorio-mods`, in their user folder. Avoid folders that OneDrive or another program syncs, and Factorio's own folders.
2. What nickname should the project carry? Not their real name, unless they want that: it can become public if they ever publish the mod.
3. Shall I go ahead?

Wait for a clear yes. If they say no, stop. Nothing has changed.

## 3. Set it up

Use PowerShell. Put their choices in place of `PLACE` and `NICKNAME` (in the address, without spaces).

1. Install only what is missing, and only what they agreed to:

   ```
   winget install --id Python.Python.3.13 -e --source winget --accept-source-agreements --accept-package-agreements
   winget install --id Git.Git -e --source winget --accept-source-agreements --accept-package-agreements
   ```

   A new program is often not found until you are restarted. If so, tell them to close and reopen you, and give them this to paste, with their choices filled in:

   > Read https://github.com/stonecodemonkey/factorio-mod-workshop and follow its SETUP.md. Python and Git are installed now. I have already said yes: the workspace goes in PLACE, and my nickname is NICKNAME. Go on from there.

2. Download the kit and make the mod's folder. If either folder is already there, don't overwrite it: ask.

   ```
   git clone --depth 1 https://github.com/stonecodemonkey/factorio-mod-workshop "PLACE\factorio-mod-workshop"
   python "PLACE\factorio-mod-workshop\kit\tools\modkit.py" new my-first-mod --in "PLACE"
   ```

   You may have read a shortened copy of this page on the web. Read `PLACE\factorio-mod-workshop\SETUP.md` now, and follow that one from here.

   `my-first-mod` is only a start. They choose the real name once the idea is clear.

3. Set the name for this project only. Don't use `--global`. The address is made up on purpose: Git doesn't check it, and nobody can own it. It can be changed before anything is saved or published.

   ```
   git -C "PLACE\my-first-mod" config user.name "NICKNAME"
   git -C "PLACE\my-first-mod" config user.email "NICKNAME@example.invalid"
   ```

4. Check that it works:

   ```
   python "PLACE\my-first-mod\tools\modkit.py" doctor
   python "PLACE\my-first-mod\tools\modkit.py" check
   python "PLACE\my-first-mod\tools\modkit.py" test
   ```

   If `doctor` can't find Factorio, ask where it is and run `doctor --factorio "THE FOLDER"`. If something else fails, show them the message. [Troubleshooting](kit/docs/troubleshooting.md) covers the common ones. Never say it is ready unless all three passed.

## 4. Hand over

Say what you made and where, and what passed. Then end with **Your turn**:

1. Open `PLACE\my-first-mod` in your assistant, as a new session. Give the exact steps for the assistant you are. The rules and skills load only from that folder. Not `factorio-mod-workshop`: that is the kit itself, which they can leave alone.
2. Type `/new-factorio-mod`. If your assistant doesn't know that, say: "Use the new-factorio-mod skill."

Tell them three more things, briefly:
- **Permission.** Running `python tools/modkit.py ...` and changing files inside the mod's folder is normal: say yes. For anything outside that folder, or another program to install, ask why first. Nobody needs their passwords.
- **Their part.** If something isn't what they meant, they should say so. That helps most.
- **Another day.** Open the same folder and say "go on".

It asks them questions until it knows enough to start. They answer in the chat and never fill in a file. If they have already told you their idea, give them the line with the idea in it: `/new-factorio-mod show me which chests are almost empty`. Don't start building here.
