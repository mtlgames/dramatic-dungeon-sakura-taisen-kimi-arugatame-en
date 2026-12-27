# Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: the SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Setup:    `git config core.hooksPath tools/hooks`; `python -X utf8 tools/setup_check.py` proves the setup
- Build:    `python -X utf8 tools/build.py`        -> build/sakura-kimi-arugatame_en.nds (from phase 3; checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this; `--fit` adds width gate + translated.py)
- Smoke:    `python -X utf8 tools/smoke.py`  (cold boot of the build to the title menu, or of the dump while there is no build)
- Extract:  `python -X utf8 tools/extract.py`   -> `script/*.json` from the dump; keeps `en` (`docs/re/text.md`)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/sakura-kimi-arugatame_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 5000 --sheet` (scenes: `tools/debug/scenes.tsv`; never ask the user to play to a scene; `docs/re/scripts.md`)
- Scenes:   `python -X utf8 tools/debug/regen.py` (every scene from a cold boot -> `work/states/`, ~10 min)
- Strings:  warp with `--var "SCENE='s050'" --var "VIEW='citr:100,ov14:22801c8'" --mash 40` (ids: warp.lua header; English: `tools/debug/view.py`); `--var BOOK=1` fills the three books
- QA tour:  `tools/debug/pages.py ROM work/qa/tour` (every text page) and `tools/debug/tour.py ROM work/qa/tour/scenes --frames 5400` (every scene, full bags, credits; ~1 h), `tools/qa_sheets.py` (again with `--tour work/qa/tour/scenes`), the skill's `qa_gate.py init/todo/check` + `vqa.py codex`, `tools/cover.py`
- Boxes:    `python -X utf8 tools/boxgate.py` (width gate: `docs/boxes.tsv`; `--groups` lists them). Marker build: `tools/build.py --marker`, `tools/debug/tour.py`, then `tools/boxlog.py LOGDIR... --check` and `tools/debug/marker_left.py LOGDIR...` (`docs/re/text.md` §Boxes)
- Text:     `python -X utf8 tools/batches.py lint` (all English against every rule), `fix FILE` (id<TAB>English rows), `chapters` (story-pass files); `--help`
- Graphics: `python -X utf8 tools/gfx.py GROUP` draws one group's English into `work/gfx/` (the build does all; words in `gfx/*.tsv`)
- Review:   `python -X utf8 tools/review.py FILE...` (pairs files) or `--story` (every chapter changed since its report; writes the verdicts, never write one by hand), then `tools/findings.py REPORT... --minor --out FIX.tsv` and `batches.py fix`
- Release:  `python -X utf8 tools/release.py` (from phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/desmume/` (release `qa-6`, https://github.com/mtlgames/desmume/releases/download/qa-6/desmume-qa-219209b-win64.zip; gitignored; fetch with `python "$(python tools/skill.py)/scripts/fetch_emu.py" desmume --version qa-6`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (from phase 4). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- A boot without a save first formats it and waits for A; Start does nothing there (`tools/routes/boot.txt` handles it).
- Emulator slots are shared with other projects on this machine: don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
