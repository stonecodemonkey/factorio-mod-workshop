---
name: mod-review
description: Review a Factorio mod before release, for speed, saves, multiplayer, upgrades, other mods and honest tests. Use when all milestones are done, before a release, or when the person asks whether the mod is good.
---

# Review with fresh eyes

Read the whole mod as if someone else wrote it. If your assistant can start a second agent or a new chat, do the review there: give it the spec and the code, not your opinion.

For each finding, give the file and line, what a player would notice, and the fix. Don't list matters of taste.

- **Does it match the spec?** Go through the spec line by line. Nothing missing, nothing extra.
- **Speed.** What runs every tick, or for every building? Measure it with `t.measure` at a large factory's size, and compare with the spec's cost target.
- **Save and load.** Is all state in `storage`? Does a test with `before` and `after` cover it? Ask the person to save, close and load once in their own test save: the reload test isn't a real save file.
- **Upgrades.** Will a save made with the last released version still work? Look for new `storage` fields without `on_configuration_changed`, and for renamed items without a migration. Test it: an inside test puts `storage` in its old form and calls `t.updated("1.0.0")`.
- **Adding and removing.** Can it be added to an old save? What disappears if it is removed?
- **Multiplayer.** Any state in local variables? Anything that treats player 1 as the only player? Do two players with the window open get in each other's way?
- **Things that vanish.** Buildings destroyed, players leaving, surfaces deleted, windows closed while in use.
- **Other mods.** Hidden assumptions about item names, recipes or the number of ingredients?
- **The tests themselves.** Look at every change to `tests/`. Was a test weakened to pass? Would each test fail if the feature broke?
- **Text.** Is it clear to a player who has never heard of the mod?

Fix what matters, each fix with a test. Write the rest in the spec under known limits, and ask for the person's word on the spec again.

## Get it ready for release

The person's approval covers the mod exactly as it is, so make these changes before you ask for it. Several improvements in one release are kinder to players than many small releases.

1. **Version and changelog.** Set `version` in `info.json`: higher than the last release, if there was one. Put the same version at the top of `changelog.txt`, written for players: what changed for them.
2. **What players see first.** In `info.json`, ask the person which author name to show (a nickname is fine) and agree one or two sentences for `description`. Check the title and the name too: after the first release the name can't change.
3. **License.** Ask how others may use the mod, and explain the choices briefly. MIT, "use it freely and keep my name on it", is common. Put the text in a `LICENSE` file in the mod's folder, beside `info.json`.
4. **Thumbnail.** `thumbnail.png` beside `info.json`, 144 x 144. It must be the person's own work or something they may use. Don't use the Factorio logo.
5. Run `python tools/modkit.py check`, then `test`.

## Ask for their word

Explain to the person, in plain words, what the mod does to their save, what it costs and what wasn't tested. They will have to answer players' questions, so ask whether anything is unclear.

**Done when** every finding is fixed or listed: `python tools/modkit.py approve reviewed "..."`. Any later change to the mod or its tests needs a new look at what changed. Then use `mod-release`.
