# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/Jersey10-Regular.ttf` | https://github.com/google/fonts/tree/main/ofl/jersey10 (2026-12-26) | OFL 1.1 (`fonts/Jersey10-OFL.txt`) | yes | graphics text, large | none |
| `fonts/Tiny5.ttf` | https://github.com/google/fonts/tree/main/ofl/tiny5 (2026-12-26) | OFL 1.1 (`fonts/Tiny5-OFL.txt`) | yes | graphics text, small | none |
| `fonts/DMSerifDisplay-Regular.ttf`, `fonts/DMSerifDisplay-Italic.ttf` | https://github.com/google/fonts/tree/main/ofl/dmserifdisplay (2026-12-26) | OFL 1.1 (`fonts/DMSerifDisplay-OFL.txt`) | yes | chapter cards, "The End" | none |
| `font/LD937742.dat` (in the ROM) | the game's own font | the player's own copy of the game | only as a difference against the ROM: reordered records, widths and 3 redrawn quote marks | all English text | ASCII order, left-aligned ink, advance in the spare byte (`tools/engine.py`) |
