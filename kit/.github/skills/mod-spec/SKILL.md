---
name: mod-spec
description: Write or change the specification of a Factorio mod, with milestones and a cost target. Use after the brief is agreed, or when the person changes what the mod should do.
---

# The specification

`docs/spec.md` is the one place that says what the mod does. The code follows it.

You write it. The person only talks with you: never ask them to open or edit the file.

1. Read `docs/brief.md`. If something is still open that only the person can know, ask, one question at a time.
2. Fill the sections already in `docs/spec.md`:
   - **What the game already does**, so the mod doesn't repeat it.
   - **What this mod adds**, as things a player can see or do.
   - **Rules it keeps**: for example read-only, or no changes to existing recipes.
   - **How the player uses it**: every button, window and setting, and what happens when something is missing or wrong.
   - **Cost**: what runs all the time, and a target. For a small mod, aim for well under 0.1 ms a tick.
   - **Unknowns**: everything you are not sure the game does. Be honest here; `mod-probe` answers them.
   - **Milestones**: three to five steps. Each ends in something the person can see, with a "done when" that can be checked.
   - **Known limits.**
   - **Progress**: leave it empty. `mod-build` fills it.
   Write "none" where there is nothing to say.
3. Set `official_mods` in `modkit.json` to match the brief. Needs Space Age: remove `["base"]`. Only for the base game: keep only `["base"]`. Both: leave it. If the tests say something was **NOT TESTED** because this computer doesn't have it, tell the person.
4. The first milestone is the smallest thing that works from start to end.
5. Tell the person in the chat, in plain words, what they will see and do, what the mod won't do, and the milestones. Leave out the technical parts unless they matter to them. Ask what they would change.

**A spec holds only the current design.** When something changes, rewrite the section. Don't keep old versions or a list of changes; Git has those.

**Done when** the person approves: `python tools/modkit.py approve spec "..."`. A later change needs their word again, except in Unknowns and Progress: those are records of what was found and done. Then use `mod-probe`, or `mod-build` if nothing is unknown.
