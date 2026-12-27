# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: not started. Phase 8 is done: 170 scene runs, 56 page-viewer blocks, 522 contact sheets, all with
  a current `ok` from codex on the build of 2026-12-27 (`qa_gate.py check`); every string shown or waived (`tools/cover.py`,
  `docs/text_unshown.tsv`); `tools/check.py --fit` and the smoke test pass.
- **Done:** phase 0 (setup), phase 1 (recon: `docs/re/`), phase 2 (debug tool: `tools/debug/`; `docs/re/scripts.md`),
  phase 3 (identity build), phase 4 (extract to `script/*.json`), phase 5 (proportional ASCII engine, marker build, width
  gate; `docs/re/text.md`), phase 6 (translation, 16 graphics groups, word puzzles), phase 7 (insert, fit, check), phase 8
  (QA tour).
- **Next:** phase 9. `tools/release.py` doesn't exist yet: copy the skill's `assets/release.py` and fill in its CONFIG
  (build, tests, smoke, jp_left, textcover, boxes, debug_off; xdelta for this 128 MiB image). It also wants
  a README without template placeholders, 4 page screenshots in `docs/screenshots/`, an English menu title in the NDS banner
  and `patchaudit.py` clean. Never `gh release create`.
- **Any change to the build** makes the tour stale: run it again (AGENTS.md, QA tour), or `qa_gate.py waive` with the reason
  when the changed screens were checked some other way. Editing any English also makes that chapter's story verdict stale:
  `tools/review.py --story` reviews the changed chapters and writes the verdicts (never by hand); settle its Minor findings
  in `docs/polish.md`, then `tools/translated.py`. `batches.py fix` copies English to lines with the same Japanese and
  speaker and prints each copy: read them, a reply can be wrong in the other scene.
- **Found by the tour and fixed:** s066 hung (five words that only looked like text pointers were rewritten:
  `docs/re/text.md` §Extraction); choices cut mid-sentence; nicknamed item prefixes; the dungeon menu's face covered the name
  and level; off-centre "Options" and "Hint"; the Wi-Fi setup screens were Japanese (now Nintendo's own English ones).
- **Debug tool gaps:** allies' dungeon lines (`voice`) never came up in play, their box is read from code and shown through
  the page viewer; no save editor (full bags by RAM writes); scenes run on new-game flags.
- **Open bugs:** none known. Once in 18 runs on the final build the emulator itself crashed in s122 while the game wrote its
  save (exit 3221225477); 17 re-runs of s122 were clean. Cause not found: if a save ever fails on hardware, start there.
- **For later:** the tour, the proof shots in `work/qa/shots/` and the review and story reports aren't in git, so the phase 6
  to 8 gates fail on a fresh clone until they are made again.
- **Waiting on the user** (nothing holds up the work):
  - Names of the New York cast follow the game's own English profiles (Sagitta, Rikaritta), not the US release of
    "So Long, My Love" (Cheiron, Rosarita): D10. Say so if you prefer the US names.
  - Readings of some staff names in the credits are guesses: 伊井俊一, 受田直之, 大園泰樹, 佐藤暢, 内田佐武郎, 松澤大茂,
    高野竜維, 糸井豊樹, 嘉者熊伸夫, 中島享生, 福井隆, 浅海和宏, 村山直, 山下雅水, 鈴木由布子, 西野陽 (`gfx/credits.tsv`).
