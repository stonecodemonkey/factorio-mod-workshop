---
name: mod-release
description: Prepare a Factorio mod for the mod portal, with a description, AI disclosure and a tested zip. Use when the person wants to release, publish or share the mod.
---

# Release

1. **Start from a reviewed mod.** Run `python tools/modkit.py status`. If `reviewed` doesn't say yes, use `mod-review` first. It also sets the version, changelog, author, license and thumbnail. Don't change the mod after that: any change needs the person's word on the review again.
2. **Description** in `docs/portal.md`: what it does for the player in the first two sentences, then pictures, how to use it, known limits and what it costs. No boasting, and no claim that isn't in the test results. Ask the person to take the pictures.
3. **AI disclosure.** Put one plain line near the end of the description:

   > Built with AI assistance. Tested in game on 2.1.28.

   Use the version `status` shows, and claim only tests that passed. This is the default because players ask, and an author who said it first has nothing to explain. The person may change or remove the line. If a player asks, the answer is the truth. We know of no official rule from Factorio's makers; ask the person to check the portal's current terms.
4. **Build.** Run `check`, `test`, then `python tools/modkit.py package`. It tests the zip itself. It stops if the person hasn't agreed to the names in the Git history: show them the names, and let them decide.
5. **Play it.** Run `python tools/modkit.py install`, show the person what it says, and use `--yes` only when they agree. They play with it for a while on a **copy** of their save. Ask what felt wrong. When they are happy: `python tools/modkit.py approve played "..."`.
6. **Check** `python tools/modkit.py status`. Every line under "Tested by the tools" says passed, and every line under "Said by the person" says yes. If anything changed since, repeat that step.
7. **Your turn.** The person uploads `dist/<name>_<version>.zip` on mods.factorio.com under their own account, and pastes the description. Never ask for their password.
8. Offer to commit, and to mark the version with a Git tag.
