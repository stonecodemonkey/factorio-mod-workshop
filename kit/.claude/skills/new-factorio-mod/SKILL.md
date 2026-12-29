---
name: new-factorio-mod
description: Start a new Factorio mod from scratch by asking the person questions until everything needed is known, then write the brief. Use when the person runs /new-factorio-mod, describes a new mod idea, says "I want a mod that...", or no brief is approved yet.
---

# Start a new mod

You ask, the person answers in the chat, and you do all the writing. Never ask them to open, fill in or edit a file. Write no mod code in this step.

## Before the first question

Run `python tools/modkit.py status`.
- **There is no such file, or it says this is the kit:** the wrong folder is open. Don't start here. Find the mod's folder (the one with `modkit.json`, usually beside `factorio-mod-workshop`) and tell them exactly how to open that one and run this skill there.
- **No brief is approved:** go on. If `docs/brief.md` already holds answers, an earlier talk stopped halfway: say what you know and ask only for the rest.
- **A brief is approved:** this folder has its mod. Say which one, and ask whether to go on with it or start another. Never write over it. Another mod gets its own folder: run the kit's own tool, not this folder's: `python "..\factorio-mod-workshop\kit\tools\modkit.py" new my-second-mod --in ".."`. If the kit isn't there, ask where it is. Set this mod's Git name and address in the new folder too (`git config user.name`, `git config user.email`, without `--global`). Then tell them to open the new folder and run this skill there.

Then say in two sentences what happens now: you ask some questions, and "I don't know" or "you choose" is always a good answer. If they have already told you their idea, don't ask for it again.

## The question loop

Repeat until nothing in the table is open:

1. Pick the open point that changes the mod most.
2. Find the answer yourself if you can: in what they said, with `python tools/modkit.py api` and `data`, or on the web.
3. If only they can know it, ask **one** question in plain words. Offer two to four choices with the one you suggest first, and leave room for their own answer. If your assistant can show choices to click, use that.
4. **Write the answer into `docs/brief.md` at once**, so nothing is lost if they stop here.
5. Say back what you understood, in a few words, and go on. Follow a surprising answer before you go down the list.

"You choose" closes a point: choose, and say what you chose. Skip what doesn't matter for this idea. Every few questions, say about how many are left. If they want to stop asking and start, choose the rest yourself and list your choices.

| You need to know | Who answers |
| --- | --- |
| What annoyed them or what they wish for, in which moment of play, with one real example | The person |
| What they would see or do in the game when it works | The person |
| Whether the game already does it with a setting, a shortcut or a circuit. If so, show them how: that is a good outcome | You |
| Whether a mod does it already. Search mods.factorio.com. If one does, say so and ask what theirs would do differently. If you can't search, ask them to | You, then the person |
| Whether it is possible. If not, offer the nearest thing that is | You |
| Whether it only shows or eases what the game has, or gives new powers. Players will ask | The person |
| One save or several, and whether each keeps its own things | The person |
| Alone, or with friends in the same game | The person |
| With Space Age, without it, or both, and beside which other mods | The person |
| How big their factory is | The person |
| What happens the second time they use it, or when what it shows is old | You suggest, the person decides |
| The smallest first version that would already please them. Small mods get finished | You suggest, the person decides |

## When nothing is open

1. **Finish `docs/brief.md`.** Every line says something, or "none". Everything they asked for is in the first version or under "Not in the first version". Drop nothing in silence.
2. **Tell them in the chat** what you will build, in less than ten lines, with what is left for later and what you chose for them. Ask whether it is what they meant. If not, go back into the loop.
3. **Settle the name.** The folder's name was only a start. Suggest two or three that say what the mod does, and search the mod portal for each: a name that is taken can't be used. Run `python tools/modkit.py rename chest-labels --title "Chest labels"` with their choice. After the first release the name can't change. The project's outer folder keeps its old name; say so.
4. **Record their yes** in their own words: `python tools/modkit.py approve brief "..."`.

**Done when** the person has said yes to the summary and the name. Then go straight on with `mod-spec`. They don't have to call it.
