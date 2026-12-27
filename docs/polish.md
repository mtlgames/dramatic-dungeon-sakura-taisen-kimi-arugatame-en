# Polish list

Minor findings of the reviewers. `tools/review.py --story` adds them as `- [ ]`; the phase 6 and 7 checks fail while a
line is unticked. Settled ones are summed up per round; wordings that are final are in `glossary.md` (Decisions).

- [x] Story pass, rounds 1-4: each Minor was applied or declined. Declined: "EXP" -> "Experience" (window width), "Kana"
  -> "Katakana" (the keyboard's label), "plating" -> "coating" for メッキ, "Cleared the ... basement!" (reads better than
  the dungeon's name), and rewordings that a later round took back.
- [x] Story pass, round 5 (all 39 chapters): 78 applied. Declined: no room in the box for ov01:0069f4, ov31:0057fc,
  ov31:005b0c, ov32:000c84, citr:04613 04639 04665 04691, citr:06647, arm9:1a7295; ov14:006fa4 "N-Not good" is stiffer
  than "O-Oh no"; campdata:00542's second colour tag has no effect on screen and the lint wants the original's count.
- [x] Story pass, round 6 (the 37 changed chapters): 47 of 53 applied. Declined: campdata:00542 again; ov14:0067c8 keeps
  "swords" (Ogami fights with two); ov33:007568 ", right?" (だろう？); ov24:005198 "him" (Ogami is the subject of the scene);
  ov15:003478 (its own round 5 wording taken back); ov06:0026bc (そ、それは…… is that stammer).
- [x] Story pass, round 7 (the 23 changed chapters): 18 of 23 applied. Declined: ov21:0040d0 "Haaah" (はあ is a sigh);
  ov19:0033d8 (それって…… leads into the joke branch as well); ov28:003b40 (round 6's own wording); ov10:001ffc (vowel
  count); ov32:001204 "fiend" (外道: here it is an insult, not the monster family).
- [x] Story pass, round 8 (the 12 changed chapters, all `ok`): 9 of 17 applied. Declined: arm9:18a034 and arm9:18a174
  "Reckon" (round 6 called that a drawl), arm9:18ab9c, ov31:00543c and ov03:003260 (stretched vowels), ov04:00273c,
  ov04:0034f4, ov25:00337c: a matter of taste, each fits its voice row.
- [x] Story pass, round 9 (5 changed chapters, all `ok`): 2 of 3 applied. Declined: ov21:004380 (no room in the box).
- [x] Story pass, round 10 (ov21 alone, `ok`): 1 of 2 applied. Declined: ov21:0030fc keeps the lawyer's formal
  introduction.
- [x] Story pass, round 11 (ov21 alone, `ok`): both declined. ov21:0030fc again; ov21:005894 "strap yourself to
  something" is what 体を固定して says.
- [x] Phase 7 review fixes (new item names, reworded %s lines): all five Minor applied (arm9:197f28, 1982ac, 1ad8cc,
  ov14:0054d0, 00571c).
- [x] Story pass after those fixes: arm9:18ab9c declined ("Here I come" reads naturally for a battle call).
- [x] Phase 7 second review fixes (%s item lines, Secret Book, Onohiko's "darling", two item names): the story pass's
  Minor applied (arm9:178044, 17dbb8, 17dc00, 1797ec, 197a20, 1ad6d0, 1867f4, 187534). Declined: arm9:1a1a78 (leftover
  debug item, never shown), 1aa754 (the build adds the trailing [n] back).
- [x] Phase 8 (codex reviews from here on): two-line answers broken after the sentence that is also a choice (55 units,
  `tests/test_rom.py::test_choices_are_whole`). Story pass on the 22 changed chapters: all Minor applied but ov17:004248
  ("Captain" is a glossary term). Copies to other scenes undone: ov02:003480, ov03:0021a8, ov19:004b84.
- [x] Phase 8, second story pass: all 41 findings applied (arm9:19a5fc, citr:02539 shortened to fit).
- [x] Phase 8, third story pass: all 41 findings applied (ov31:004ce8 shortened to fit; ov05:002fd0 copied from ov12:002440).
- [x] Phase 8, fourth story pass: 20 of 21 applied (arm9:19a9a4 reworded to fit). Kept: ov21:002ac4 (Sunnyside answers "Next time we settle this! Sunnyside...!!", the branch where Shinjiro gives his boss's name).
- [x] Phase 8, fifth story pass: all 10 applied (arm9:18972c is "Hotcaketree", as in its book entry).
- [x] Phase 8, sixth story pass: every chapter ok; 8 Minor kept as they are, the lines follow the Japanese (citr:00185, 00345, 00697, 01161, 06531, arm9:19a7bc, 19a848, 1a5d14). From here on only Critical and Important findings are applied: each pass finds new Minor ones in lines earlier passes accepted.
- [x] Phase 8, passes 7-14 on the voice and item chapters (four false entries removed: `docs/re/text.md` §Extraction): every Critical and Important finding applied, most Minor ones too; the rest kept as they are.
- [x] Phase 8, menu fixes round: ov28:0030c0, 003458, 003694, 0038dc and ov29:002e3c applied. Declined: 特技 -> "Move" (arm9:177bd8, 1a15d4, 1a5c90): in a dungeon crawler "Move" reads as walking.
