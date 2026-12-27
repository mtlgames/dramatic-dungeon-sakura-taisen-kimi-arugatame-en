# Agent playtest of the release candidate (2026-12-27)

Five playtesters, a warped start per chapter plus a cold boot, hubs, menus and shops (`work/playtest/*_report.md`).
Not reached: dungeon floors past the first of episode 5, most other choice branches, the end of the credits.

## Fixed

- [x] Unit Status: "Attack +0: Defense" ran off the screen, value unseen -> "Atk +%2d: Def +%2d" (D13).
- [x] Eyecatch "Elysees Sewers" against the banner "Champs-Elysees Sewers" -> full name (`tools/gfx_eyecatch.py`).
- [x] Rescue reply broke before a lone "I" (episodes 14a-14c) -> rephrased.
- [x] Dungeon log: "Defeated X!" / "Took care of X!" follow a name line -> lower case.
- [x] Banners "... Flat" where the dialogue says apartment -> "Apartment".

## Ruled: not a bug

- [x] "Sortie to Sortie", black command room (same on the original ROM), "Ring:" with no name, Ogami-dono then
  Shinjiro-dono in shops: the debug warp's new-game state.
- [x] Profile shows the name twice: the original shows kanji and then its own romaji line.
- [x] Dungeon log line without a subject: the original also writes three lines into the two-line log.
- [x] Choice "What is Jeanne after?" spoken as "Jeanne and the others": the Japanese differs the same way.
- [x] "Program" as a place banner: the original's 演目. "Identification" close to its frame: inside it, passes the width
  gate. Keyboard tab "Kana": "Katakana" is 3 px too wide for the tab. "What did you say..": typing still running.
- [x] "Victory pose... Strike it!": the series catchphrase, kept.
