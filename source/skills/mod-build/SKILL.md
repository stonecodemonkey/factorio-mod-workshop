---
name: mod-build
description: Build one milestone of a Factorio mod, with tests first. Use when the spec is approved and there is a milestone to build, or when the person asks for a feature that is in the spec.
---

# Build one milestone

Work on one milestone at a time, in the order of the spec.

1. Tell the person in one or two sentences what this milestone gives them.
2. Write its tests first (`docs/kit/testing.md`). Run them and see them fail for the right reason.
3. Write the smallest code that passes. Look up every API name before you use it.
4. If something can be seen, add a scene in `tests/scenes`.
5. Run `python tools/modkit.py check`, then `python tools/modkit.py test`. It also builds every scene in the hidden game. Fix the cause of a failure, never the test.
6. Show it to them. You run the command, not they:
   - Say that Factorio will open on a small test world, not their save. Ask them to save and close their own Factorio and to say when they are ready.
   - Then run `python tools/modkit.py look <scene>` yourself.
   - End with **Your turn**: what to do in the game, what they should see, to close the game when they have seen enough, and one question about how it feels.
7. When they are happy, write it in section 9 of the spec, Progress: the milestone, the date, what was tested, what was measured and what nobody has tried yet. Offer to commit.
8. **Before the first commit**, show them the name and address that `python tools/modkit.py status` prints. Everyone can read them if the project is ever published. If they have a GitHub account and may publish there, suggest its no-reply address (on GitHub: Settings, Emails). If they agree: `python tools/modkit.py approve identity "..."`. If not, change them first (`docs/kit/troubleshooting.md`).

In the first milestone, replace the template's example item, script, texts and tests. Nothing of the example may stay in the mod.

If the person asks for something that isn't in the spec, say so. Small and fitting: add it to the spec and build it. Large: put it under later milestones and finish this one first.

If the same thing fails three times, stop changing code. Read `.modkit/game/<run>/factorio-current.log`, say what you know and don't know, and use `mod-probe`.

**Done when** the tests pass and the person has seen it work. After the last milestone, use `mod-review`.
