# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate: all text and graphics are in English; batch review fixes and the story pass are running.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string
  viewer; `docs/re/scripts.md`), phase 3 (identity build), phase 4 (extract to `script/*.json`), phase 5 (proportional
  ASCII engine, marker build, width gate `tools/boxgate.py`; `docs/re/text.md`).
- **Phase 6 so far:** 15,498 units translated in 93 batches (`tools/batches.py`); 16 graphics groups redrawn or kept
  (`docs/re/graphics.md`, `tools/gfx.py`, words in `gfx/*.tsv`); word puzzles rebuilt in English and played once in s076;
  menu windows grow to their text; Kotodama tags are drawn at their English width (`docs/re/text.md` §English on top of
  the engine). Batch reports in `work/review/`, story reports in `work/qa/story/reports`. `tools/translated.py` proves the
  done-when.
- **Next:** phase 7 (`tools/romdiff`-style check of writes outside allowed ranges, one-command check, `docs/polish.md`
  fully ticked), then the emulator tour of phase 8.
- **To look at in phase 8:**
  - Kotodama tag row of gear in the item window (tags past x 220 aren't drawn) and the slot rule.
  - The password keyboard and revival passwords are kana (data, not text): they stay; check that the pages read well.
  - Every word puzzle set, not only s076 (`docs/word-puzzles.md`); endings, credits and chapter cards in game.
  - Profile pages show the name twice (Japanese and English lines in the original).
  - A few log lines read "1 items": the count is a variable.
- **Debug tool gaps:** ending/credits not reached; allies' dungeon lines (`voice`) never came up in play, their box is
  read from code and shown through the string viewer; no save editor (stress cases by RAM writes); scenes run on
  new-game flags.
- **Open bugs:** none.
- **For later:** the proof shots in `work/qa/shots/` and the review and story reports aren't in git, so the width gate
  and `tools/translated.py` fail on a fresh clone until they are made again.
- **Waiting on the user** (nothing holds up the work):
  - Names of the New York cast follow the game's own English profiles (Sagitta, Rikaritta), not the US release of
    "So Long, My Love" (Cheiron, Rosarita): D10. Say so if you prefer the US names.
  - Readings of some staff names in the credits are guesses: 伊井俊一, 受田直之, 大園泰樹, 佐藤暢, 内田佐武郎, 松澤大茂,
    高野竜維, 糸井豊樹, 嘉者熊伸夫, 中島享生, 福井隆, 浅海和宏, 村山直, 山下雅水, 鈴木由布子, 西野陽 (`gfx/credits.tsv`).
