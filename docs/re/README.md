# Reverse-engineering notes

One file per subsystem. Mark every finding with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | encoding, text sources, pointers, control codes, fonts, free space | formats verified; codes and free space partly guessed |
| [scripts.md](scripts.md) | scenario table, overlay loader, dialogue call, debug warp and viewer | verified by warps |
| [files.md](files.md) | CPK, CRILAYLA, graphics formats | verified by rendering |
| [graphics.md](graphics.md) | graphics-text survey | static sweep done; marker tour later |

## Prior work
One web search (2026-12-26): no English patch for this game found. Other Sakura Wars fan translations exist
(Saturn, GB, Columns 2) and can inform name romanisation (D2).
