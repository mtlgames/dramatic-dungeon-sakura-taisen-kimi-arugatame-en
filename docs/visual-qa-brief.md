# Visual-QA reviewer brief - Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only.

Kinds of sheets (the yellow label over each tile is its frame):
- `sNNN`, `m_*`, `t_*`, `boss*`, `shop*`, `r_*`: whole frames, DS top screen above the bottom screen.
- `ovNN_*`: every page of the story, cropped to the dialogue box at 2x. `ovNN_*/choices`: choice boxes, bottom screen.
- `box_*`: strings shown by a debug viewer, up to 8 unrelated ones per window. Judge only the lettering: missing or
  garbled glyphs, Japanese, text past the frame. Their order, grouping and sense mean nothing.
- `g_*`: pictures with lettering (place banners, chapter cards, endings, credits).

## Judge
An `issue` is any of:
- Japanese still visible (exceptions below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line that would fit above;
- an empty box where text belongs;
- a cursor or icon covering a letter; two choices joined on one line; a page whose first row is blank; text left over from
  the previous entry or screen; a credits or list line cut at a page edge; Japanese pixels left beside English;
- a name that differs from the glossary; a typo; a sentence that is not English.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`.

Standing non-bugs, `ok`:
- text still typing out (a line that stops mid-word with no orange arrow under the box), a box mid-fade or mid-scroll;
- a black or half-loaded map or scene after a warp; the same page twice in a row;
- a portrait or a background that doesn't suit the line: the viewer shows all pages over one background;
- the Japanese game logo (title screen and eyecatches), the round emblems with kanji on the top screen, the six order emblems
  (one kanji each, with the order's English name beside them), Japanese shop signs painted into backgrounds;
- in the viewer, `%s` names are always "Coquelicot" and numbers 99, whoever is meant;
- the name-entry and password keyboards list kana: they are data;
- a sentence that goes on in the next box;
- anything identical in the original's sheet.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
