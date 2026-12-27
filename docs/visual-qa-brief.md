# Visual-QA reviewer brief - Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only.

Kinds of sheets (the yellow label over each tile is its frame):
- `sNNN`, `m_*`, `t_*`, `boss*`, `shop*`, `bag*`, `step*` (step95: the end roll): whole frames, DS top screen above the bottom screen.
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
- text still typing out (a line that stops mid-word with no orange arrow under the box), a box mid-fade or mid-scroll, an
  empty dialogue or choice box between two pages;
- a battle message whose first line has scrolled away ("was hit by X and / took N points of damage.");
- the floor number on the top screen blank before the "F" outside a dungeon; a choice without a full stop;
- a black or half-loaded map or scene after a warp; the same page twice in a row;
- a portrait or a background that doesn't suit the line: the viewer shows all pages over one background;
- the Japanese game logo (title screen and eyecatches), the round emblems with kanji on the top screen, the six order emblems
  (one kanji each, with the order's English name beside them), Japanese shop signs painted into backgrounds;
- in `box_*`, names are always "Coquelicot" and numbers 99, whoever is meant (two in a row can touch), and lines break
  where the text's real window, narrower than the viewer's, makes them; pieces the game joins into one line ('Read it to
  learn "', '".') stand on lines of their own; the "quotes" round Trick Attack names are original;
- in `ovNN_*`, names and items put in by the game are blank (a blank row, "Good work, ."), a pink bar lies at the bottom
  left of choice sheets, and two alternatives of one line can share a box or be split over two (half of it blank);
- a short last line, even one word: the text area ends 8 px before the frame, and most speakers have a face in play that
  the viewer leaves out, which takes 40 px of the line. A script checks every break (a word split in two is an issue);
- word puzzles: a choice box with syllables or letters scattered on purpose ("PO S E !", "RIN KA FU ZAN");
  the tiles drift and pass over each other, in the original too;
- a box that starts in lower case after "...": one sentence over two boxes ("You and I, Sakura-kun..." / "no matter what...");
- "Lv." for level, "BM" for Black Market, "......" for a silence; the red mark on the paper Seal lying on the floor;
- foreign speech on purpose: Orihime ("siesta", "Nippon", "smooth shipping", "You are surprised, is it not!?", "It is the grand success!!" (a mimic), stretched words), Coquelicot, Ci, Rikaritta;
- the name-entry and password keyboards list kana: they are data;
- in `boss*`, the first frames: a leftover debug menu (seven Japanese rows), no way to it in play;
- red item names that end in a colon ("Med:", "Ring:", "Bag:[5]"): not identified and not nicknamed yet, as in the original;
- "HP100/100", "SP100/100" without a space, as in the original; a profile with the name twice (the original has it in two scripts);
- "seal" in lower case inside a sentence: the object, not an item's name; "Elysees Sewers" on a save card (no room for more);
- the small yellow triangle of a list touching the first letter of its line, as in the original (over the letter is an issue);
- in `step95`, the characters' last lines are two pictures side by side ("Subaru said" + "Thank you."), as in the original;
- in `step95`, credits scroll over both screens: a row cut at a screen's edge; staff names in small print (6 px letters);
- a sentence that goes on in the next box;
- anything identical in the original's sheet.

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
