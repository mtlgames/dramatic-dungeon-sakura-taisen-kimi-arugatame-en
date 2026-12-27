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
- [x] arm9:17c4e0 - The wind threatens to blow the hero away - "I'm about to be blown away!" makes this warning sound more immediate than the final warning at arm9:17c428, weakening the escalation. - What a wind! It could blow me away!
- [x] arm9:17cd48 - Amount of damage dealt - The assembled combat message reads "1 points of damage" on a one-point hit. - %d damage.
- [x] arm9:17cd6c - Amount of damage received - The same singular agreement problem occurs in the incoming damage message. - took %d damage.
- [x] arm9:185810 - Automatically ignores monsters inside walls while moving - "Lets you" makes an automatic movement behavior sound like an optional movement ability. - Ignores monsters inside walls while moving.
- [x] arm9:185848 - Automatically ignores monsters in water while moving - The parallel description likewise obscures the automatic behavior. - Ignores monsters in water while moving.
- [x] ov30:0024d8 - Shinjiro refuses in plain speech - Identical to the polite refusal at ov30:00251c, losing the distinction between the two sets of choices - No way!
- [x] ov30:002504 - Shinjiro promises they will die together in plain speech - Identical to the more formal ov30:00254c, flattening the distinction between routes - We'll die together.
- [x] ov30:002ee8 - Subaru pauses before expressing gratitude - The immediate delivery loses the hesitation that makes this unusually personal thank-you land - Subaru said... Thank you.
- [x] ov29:002960 - Magical Angel Coquelicot's greatest feat - "Once-in-a-lifetime grand magic trick" sounds stiff for a child trying to keep up her circus act through fear. - The greatest trick Magical Angel Coquelicot will ever pull off...
- [x] arm9:178608 - The items could not be installed - Capitalized continuation after "On %s," breaks the assembled log sentence - no items could be installed.
- [x] arm9:178654 - The items would not fit - Capitalized continuation after "Inside %s," breaks the assembled log sentence - the items wouldn't fit.
- [x] arm9:1786f0 - The items could not be retrieved - Capitalized continuation after "From inside %s," breaks the assembled log sentence - no items could be retrieved.
- [x] arm9:1795d8 - A polite gift from the heart - "It comes with my heart" sounds unintentionally literal and loses the keeper's gentle delivery - Here you are. It's from the heart.
- [x] arm9:179df8 - Hand stuck in a jar - The translation duplicates the bag message despite the different container in Japanese - Your hand won't come out of the jar!
- [x] arm9:17b770 - Damage to the waterways threatens the city's water supply - "If lost, the city's water..." leaves the danger unclear in the mission introduction - Waterways under the Champs-Elysees. If they go, Paris runs dry! Team up with your allies and break through!!
- [x] ov30:002aac - Subaru thinks Shinjiro has made the right choice, trailing off - The firm full stop loses the hesitation in Subaru's acceptance of being left to die - Subaru thought: That's for the best...
- [x] (kept as is, phase 9: taste-level, not applied) arm9:179c04 - Initialize save data - On first boot, "reset" suggests the player already has progress that will be erased. - Save data will now be initialized. Press the A Button.
- [x] (kept as is, phase 9: taste-level, not applied) arm9:179cc8 - Save initialization failed - The failure message needs to match the first-boot prompt. - Save data could not be initialized. The DS system or DS Card may be damaged.
- [x] (kept as is, phase 9: taste-level, not applied) arm9:17c914 - Rika reports her unsuccessful food hunt - The impersonal reply loses Rika's distinctive self-reference and the disappointed contrast with her successful return. - Rika found... no food...
- [x] (kept as is, phase 9: taste-level, not applied) arm9:1873d4 - One Kotodama disappears - Joined to the equipment name, "Kotodama dropped by one" sounds like a stat decrease rather than the loss of a letter. - Kotodama: 1 erased!
- [x] (kept as is, phase 9: taste-level, not applied) arm9:1a892c - One Kotodama disappears - The second occurrence has the same misleading stat language. - Kotodama: 1 erased!
