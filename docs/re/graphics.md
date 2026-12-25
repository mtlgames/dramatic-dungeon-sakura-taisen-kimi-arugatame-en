# Graphics-text survey (static sweep, phase 1)

Sheets: `tools/gfx_sheets.py`; `@hex` is the offset inside a CPK entry. The marker tour (phases 5 and 8) adds
anything the sweep missed. All Japanese rows are to be redrawn unless marked kept (decision D5).

| # | Element | Source | Plan |
|---|---|---|---|
| G1 | Location banners (top screen), about 170 | `cinema/top_place_*.bin` | redraw |
| G2 | Top-screen panel titles (MAP etc., "演目" banner seen in menus), 12 | `cinema/top_screen_title_00..11.bin` | redraw |
| G3 | Button guide strips (ボタンガイド, 撃つ, 必殺攻撃, 自動回復, マイク入力, 上画面切替 / 送り) | `cinema/top_change_txt.NCER`, `subStatus/top_change_txt.bin` | redraw |
| G4 | Eyecatch place names (15) | `icat/eyecatch0*_*.bin` | redraw |
| G5 | Chapter cards (第一話 to 最終回) | CPK 1379-1382 (CLUT), 1540@29920, 1542@20b80, 1544@1bbe0, containers 1539-1544 | redraw |
| G6 | "終劇" end card | CPK 1418 | redraw |
| G7 | Ending character lines (about 36 captions) | CPK 1559-1562 sprite sets | redraw |
| G8 | Staff credits and cast | CPK containers 1551, 1553, 1554, 1556, 1563 | redraw in English (D3) |
| G9 | "タッチペンの準備をしてね！" | CPK 1179 and the cell sets next to it | redraw |
| G10 | Timed-choice (LIPS) lettering: ポーズ！, はぐれた, 風林火山, いいや etc., per-character sprites | `lips/lips01_0*_00.NCER` | redraw / re-layout |
| G11 | Command kanji 風林火山心技体 | `icon/taicho.NCER`, `EF_STD_075_taicho_*.ntft` | decide at redraw: word or keep emblem |
| G12 | "ウワサですよ！" effect | `EF_CHR_028_yuri.ntft` | redraw |
| G13 | "金" (money) in the status digits | `mainStatus` cells | redraw |
| G14 | Game logo (title screen, eyecatches, CPK 1378, 1538, 1546-1548) | | kept: no official English logo exists for this game (D5) |
| G15 | Japanese on shop signs inside background art | CPK backgrounds (e.g. 1265) | kept: scenery, not UI |

English already: Presented by / Licensed by, PRESS START BUTTON, theatre signs, map caption.

Not covered by the sweep (unknown formats, see `files.md`): CPK `NFI` and `CMAP` entries, `dwc/utility.bin`
(Nintendo Wi-Fi setup screens), `.nca/.nci/.nch`. The `eyecatch_parts`, `face`, `itemwin`, `rmap` art has no text.
