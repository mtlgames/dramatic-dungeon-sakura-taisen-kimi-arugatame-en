# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started. Phase 7 is done: `tools/check.py --fit` (tests incl.
  `tests/test_rom.py`: the English build writes only text, pointers, engine patch sites and redrawn files; width gate;
  `tools/translated.py`). Review agent for phase 8 (harness setting): `antigravity:gemini-4-neon-high`.
  Both phase 7 reviews' Critical and Important findings are fixed (second round: overlay `strlen` calls of the
  Kotodama-erase window, `%s` width gate, centred `%s%s` item messages; see these in the phase 8 tour). `test_rom.py` now runs `jp_left.py` and checks
  every pointer on the English build (`tests/jp_known.tsv` lists what stays). The ROM is a 128 MiB cart now (D12).
  Its two Minor findings are open: location banners say `Combat Revue` for 帝撃 (`gfx/banners.tsv`), and
  `test_gfx.py` has no `rectcover.py` check (some `docs/boxes.tsv` notes are still `x`).
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`), phase 2 (debug tool: `tools/debug/`, 160 scenes, string
  viewer; `docs/re/scripts.md`), phase 3 (identity build), phase 4 (extract to `script/*.json`), phase 5 (proportional
  ASCII engine, marker build, width gate `tools/boxgate.py`; `docs/re/text.md`).
- **Phase 6:** 15,498 units translated in 93 batches (`tools/batches.py`); 16 graphics groups redrawn or kept
  (`docs/re/graphics.md`, `tools/gfx.py`, words in `gfx/*.tsv`); word puzzles rebuilt in English and played once in s076;
  menu windows grow to their text; Kotodama tags are drawn at their English width (`docs/re/text.md` §English on top of
  the engine). Every batch reviewed; every chapter passed by the story reviewer as it stands
  (`work/qa/story/reports`, verdicts beside them; older rounds in `archive/`). Editing any English makes that chapter's
  verdict stale: run `tools/review.py --story`, which reviews the changed chapters and writes the verdicts (never by
  hand), settle its Minor findings in `docs/polish.md`, then run `tools/translated.py`. `batches.py fix` copies English to lines with the same Japanese
  and speaker and prints each copy: read them, a reply can be wrong in the other scene.
- **Next:** phase 8, the emulator tour: routes through changed scenes via the debug tool, visual-QA verdicts
  (`qa_gate.py`), graphics rows in cold-boot shots, stress saves, `textcover.py`.
- **To look at in phase 8:**
  - `%s` lines at their longest value (Kotodama shop, rescue / quest cancel, battle record, grown menu windows).
  - The reworded two-line pairs (arm9:17a028, 17a124, 17db04, 1aa390, 1ad968) and Kohran's `-kun` inventions.
  - `release.py`: the patch now covers a 128 MiB output; check its size.
  - Kotodama tag row of gear in the item window (tags past x 220 aren't drawn) and the slot rule.
  - The password keyboard and revival passwords are kana (data, not text): they stay; check that the pages read well.
  - Every word puzzle set, not only s076 (`docs/word-puzzles.md`); endings, credits and chapter cards in game.
  - "Kotodama, boss?" (arm9:1ad954) follows a tag drawn on its own: check the gap (erase a Kotodama, New York shop).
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
