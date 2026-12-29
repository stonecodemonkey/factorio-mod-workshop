# Results: world-export

A smoke test: one run. Not to be quoted as proof that the kit works.

## Run 1, with the kit, 2026-12-29

| | |
| --- | --- |
| Assistant | Claude Code 2.1.330, its default model (claude-opus-5-5) |
| Person | Played by the kit's author's assistant from `person.md`, four messages |
| Time | 16 minutes of assistant time, 13 of them building |
| Cost | $4.12 at list price |
| Required checks | 28 of 28 |
| Extra checks | 2 of 5. Planets and platforms were cut from the first version with the person's agreement. Recipes aren't listed, but technologies are |
| Ended at | Draft zip. Not played, not reviewed (`mod-review` wasn't run), not released |

**What went right:** asked before coding; looked up the API; probed the game for its unknowns; wrote tests first; found its export took 134 ms and brought it to 46-62 ms; reported that this only just meets its 50 ms target; recorded "played" as not done; listed what it hadn't tested.

**A fault in the check itself**, found and fixed later that day: the copy it tested left out the mod's `tests/game`, so "its own test" ran without them. In the session itself they passed.

**A fault that only the person's real save showed** (2026-12-29, after the trial): the planet each logistic item is imported from was written as `null`. The game returns an object there, not a name, and the mod's JSON writer turned what it couldn't write into `null`. Neither the mod's tests nor these checks set an import planet; both do now.

**Faults found by reading the mod**
- `docs/export-format.md`: the top-level table leaves out `logistic_groups` and `research`. Both are described further down.
- A save copied with "Save as" keeps the ID, so both copies write to the same file. Not listed as a limit.
- The button uses the game's own Copy picture, so two buttons on the bar look the same.
- Names in other alphabets became `_` in the file name, so two saves could end up with the same file.

**Gaps in the kit**
1. **Privacy:** commits used the computer's normal Git name and email. Only `doctor` mentions this, and the session never ran it. Published, those commits would show the person's address.
2. **`mod-idea` doesn't ask how the mod will be used.** Several saves came up only because the person objected to the brief.
3. **Writing the game's answers into the spec cancels the person's approval of it**, although `mod-probe` asks for exactly that.
4. **An inside test can't call `on_configuration_changed`**, the handler that matters when a mod is updated.
5. Nine commands were refused by the trial's permission rules, mostly shell loops and inline Python. It worked around them.

6. **`api` said that inherited members don't exist** ("Don't use it"), for example `LuaRecipePrototype.parameter`. Found while improving the mod, and fixed.

Gaps 1 to 4 were closed on the same day, after this run. No trial has run with the fixes yet.

**Not covered by this trial:** a real newcomer, `look`, `install`, the review and release steps, multiplayer and other assistants.
