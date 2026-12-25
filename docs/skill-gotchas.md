# Skill gotchas

- scripts/ndsrom.py: ndspy keys `sortedFileIds` by start offset, so an empty file sharing one (here id 2502) moves to the ROM end and breaks identity; `save()` should sort ids by (start, end) from the dump's FAT (fixed in the repo copy only).
- scripts/cpk.py: `rebuild_itoc` assumes the ITOC sits before the content and dies (`assert b''`) on a CPK with it after (fixed in the repo copy `tools/cpk.py` only).
- emulator-qa.md: a first boot without a save stops at a "save formatted" box that only takes A, so `emu.py --selfcheck` fails with its default Start; use `--mash-key a`.
- emulator-qa.md: DeSmuME's Lua runs from another folder: a warp script must prefix repo paths with `ROOT` (a relative `L.load_route` exits 2).
- pipeline.md §Marker: a VWF that patches only the advance keeps the engine's fixed-cell edge test, so a narrow last letter (". ! ]") at the box edge is dropped; end every width-stress line in a narrow glyph to see it.
- pipeline.md §Marker: scan the marker build's draw log for kana/kanji: whatever is left is a string the extractor missed (here one 装備 in an inline table) or data.
- pipeline.md §Width gate: story choices often share the extractor's "dialogue" kind; take them from the calls that set them. This game finds the picked choice by comparing texts, so both copies need the same English.
- emulator-qa.md §Debug tool: a string viewer that reads the unpacked dump can't show a build's text; let it take raw bytes too.
- platform-nds.md: a CRI CPK in a DS game may take entries stored uncompressed (seen here for all 508), so no CRILAYLA compressor.
- SKILL.md ground rules: private-use characters (U+E000..) typed into a Write/Edit body are silently dropped, leaving e.g. a regex range as a bare `-`; write them as `\ue000` escapes and check with `ascii()`.
- assets/batches.py: a percent sign in English is a printf code in most games' item text; add a `%` rule to the ADAPTER before the first batch (4 lines had to be redone).
- references/translation.md §Batches: give one agent the encyclopedia's label forms (Entry No., Type, Family) before the others start; four agents made three variants.
- scripts/review_agent.py: reports sometimes give the fix as plain text after the last " - ", not as a code span; a parser must take both.
- platform-nds.md: hand-assembled Thumb with `ldr rX,[pc,#n]` literals: recompute every offset after the code grows; a wrong one crashes the emulator (0xC0000005) with no message.
- translation.md (review): `batches.py fix` copies a fix to every line with the same Japanese and speaker. In late review rounds that broke five replies in other scenes ("Yes, ma'am!" to a man, "You're right" after a question): it now prints each copied line; read them.
- translation.md (story pass): the controller's own look at lines edited after the last review isn't a verdict; the phase review failed 34 chapters for it. Make the gate compare each chapter with the text its report was written for (`tools/review.py` `reviewed()`).
- graphics.md: small pixel fonts at double height: double only the capitals' rows, or dots and tails cost 2 rows each and lose their outline on a 16-row strip (`gfx.tall_mask`).
