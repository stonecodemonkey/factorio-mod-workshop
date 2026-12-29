# Headless Factorio: what works

Measured on Factorio 2.1.28 (Steam, Windows, Space Age), 2026-12-29, with `spike/spike.py`. Each case ran once, except `pass`, which ran twice.

| Question | Answer |
| --- | --- |
| Does the Steam copy start directly, headless, in an isolated folder? | Yes, with `SteamAppId` and `SteamGameId` set |
| How long does a run take? | About 2 seconds; 1.2 with the base game only. Four ran side by side without trouble |
| Does it reach Steam Cloud? | No sign of it. The log lacks the normal game's "Initializing Steam API" and says "Cloud player-data.json unavailable" |
| Are the player's own files unchanged? | Yes: 197 files (mods, saves, config, player data, blueprint library, Steam's cloud folder) had the same hashes before and after |
| Is there a player with a character? | Yes |
| Does a failed test exit 1? | Yes |
| Does a runtime error exit 1? | Yes, with the error in the log |
| Does a mod that can't load exit 1? | Yes, with the mod's name in the log |
| Does a test that never finishes exit 0 (`--test-ticks`)? | **Yes: a false pass.** Only the missing token shows it |
| Does the time limit catch an endless loop? | Yes |
| Can Space Age be switched off? | Yes, in the isolated `mod-list.json` |
| Can the helper call a mod's click handler? | Yes: `--instrument-mod`, a remote interface and `script.get_event_handler` |
| Is a mod with no `control.lua` handled? | Yes: no interface, and the scenario tests it directly |
| Can the game check Lua syntax and run unit tests? | Yes: `load()` gives the file name, line and message |
| Can a test write a save for `--test-save`? | **No.** `game.auto_save` wrote no file and logged nothing |
| Does `game.reload_mods()` stand in for save and reload? | Yes: `storage` kept, plain locals reset, `on_load` ran |

## What this means for the kit

- The runner uses `--test-scenario`. The visible-window fallback isn't needed.
- Save and reload tests use `game.reload_mods()`. That is not a real save file, so `mod-review` also asks the person to save and load once in their own game.
- A pass always needs the token as well as exit code 0.
- `lupa` isn't needed.

## Not tested

- More than one run while the player's own game is open. One run on 2026-12-29 passed in 1.9 s, their game stayed open and no checked file changed.
- `--test-save` itself, which would need a save made by hand. It matters for testing upgrades from an older version.
- Installs that didn't come from Steam, macOS and Linux.
