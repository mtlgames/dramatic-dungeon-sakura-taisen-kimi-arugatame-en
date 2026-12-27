# Containers and graphics formats

`tools/unpack_cpk.py` then `tools/gfx_sheets.py` render everything below to `work/gfx/sheets/`.

| Format | Layout | State |
|---|---|---|
| `cpk/faCpkData.cpk` | CRI CPK, ITOC only, ITOC after the content (1616 ids; `tools/cpk.py`); 1042 are ADX audio | verified (`tests/test_identity.py`: repack is byte-identical, a resized entry reads back with the parser; in game: all 508 compressed entries stored plain, ROM 74 MB, title, story, dungeon and menu look the same) |
| CPK compressed entries (508) | CRILAYLA with the 8-byte magic zeroed (`tools/crilayla.py`) | verified (output sizes, images render). Edits go back uncompressed: no compressor needed |
| `CLUT`/`CHAR`/`END ` blocks (`.bin`, CPK) | BGR555 palette from +8 to `CHAR`; u32 after `CHAR` = tiles<<4 \| 2; 8bpp tiles, 4bpp with a 16-colour palette | verified by rendering; map width is not stored there (sheets guess 32 tiles, so wide art looks sheared) |
| CPK containers (`00 00 NN 00` header) | pack of `CLUT` blocks and `RECN`/`RGCN`/`RLCN` sprite sets | header not reversed; members found by magic |
| CPK raw pairs | 512-byte palette, next id 8bpp 256-wide bitmap | verified by rendering |
| `NCGR`/`NCLR`/`NCER`/`NANR` | standard Nitro 2D | verified by rendering |
| `.ntft` + `.ntfp` | DS textures, format by palette size | verified by rendering |
| `.nca` `.nci` `.nch` `.arc` | character / effect animation | not rendered; no text expected (guess) |
| CPK `NFI\0` (ids 1564-1581), `CMAP` (1189, 1191, 1196), `fs/Japanese/*.bin` | unknown | not reversed |
| `dwc/utility.bin` | Nintendo's Wi-Fi setup: text (`msg/*.bmg`) and pictures (`jb*`, `eb*`...) in seven languages, code in overlay 37 | language getter 0x2253F00 patched to English (`engine.OVL_PATCHES`) |
| `scr/*.bin` (18) | dungeon parameters (no kana found) | guess |

## ROM rebuild

- `tools/build.py` repacks the CPK and the ROM (`tools/ndsrom.py`); with no edits the output equals the dump
  (verified, `tests/test_identity.py`).
- ARM9 and the overlays are stored uncompressed: patch them in place, no BLZ step (verified: `ndspy`
  decompress returns the same bytes).
- `Japanese/phn.bin` (file 2502) is empty and shares its offset with `str.bin`; plain ndspy moves it to the ROM end.
