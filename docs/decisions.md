# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 come from the owner's standing answers for harness runs.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-26 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first (not asked) |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); the Japanese logo stays only if it has no official English version |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint |
| D7 | 2026-12-26 | Saves or savestates from the user | - | None provided; build the debug tool |
| D8 | 2026-12-26 | Review agent | claude, codex, opencode, antigravity | `antigravity:gemini-4-neon-high` through the skill's `review_agent.py` up to phase 7; from phase 8 `codex` with its configured model (harness setting, 2026-12-27) |
| D9 | 2026-12-26 | Publishing | - | Push commits to main, but never run `gh release create` or change the repo's visibility; stop at a verified release zip |
| D10 | 2026-12-26 | Sagitta / Rikaritta or the US release's Cheiron / Rosarita | in-game English profile names, US names of "So Long, My Love" | The game's own profile names (typos fixed: Sagitta, Reni Milchstrasse, Subaru Kujo): they match the Japanese voices. 王 is Wong: "Oh" reads as an interjection. Not asked; easy to swap later |
| D11 | 2026-12-26 | Japanese kept in graphics besides the logo | redraw, keep | Exceptions to D5, not asked. G11 (風林火山心技体, order icons and effects): emblems, the English order name is game text beside them; phase 8 checks that the `EF_STD_075_taicho_*` effects never show without it. G15 (shop signs inside background art): scenery, no information for the player |
| D12 | 2026-12-26 | The build outgrew the 64 MiB cart (redraws stored uncompressed, 64.9 MiB) | write a CRILAYLA compressor, declare a 128 MiB cart | 128 MiB (header 0x14 = 10, 0xFF-padded, header CRC kept): a standard chip size, no new code to get wrong. Not asked. A compressor would bring it back to 64 MiB |
| D13 | 2026-12-27 | "Attack +0: Defense +0" overflows the Unit Status row | move the column in code, abbreviate | "Atk" / "Def" there only: flagged last resort under D4 (the column's position in code wasn't traced). Not asked |
| D14 | 2026-12-27 | Publish v1.0 | - | User: "publish then clean up". Repo made public, release `v1.0` created, disk cleaned. D9 still holds for later releases |
