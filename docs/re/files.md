# Containers and graphics formats

`tools/unpack_cpk.py` then `tools/gfx_sheets.py` render everything below to `work/gfx/sheets/`.

| Format | Layout | State |
|---|---|---|
| `cpk/faCpkData.cpk` | CRI CPK, ITOC only (1616 ids; skill `cpk.py`); 1042 are ADX audio | verified |
| CPK compressed entries (508) | CRILAYLA with the 8-byte magic zeroed (`tools/crilayla.py`) | verified (output sizes, images render). A compressor is needed to put edits back |
| `CLUT`/`CHAR`/`END ` blocks (`.bin`, CPK) | BGR555 palette from +8 to `CHAR`; u32 after `CHAR` = tiles<<4 \| 2; 8bpp tiles, 4bpp with a 16-colour palette | verified by rendering; map width is not stored there (sheets guess 32 tiles, so wide art looks sheared) |
| CPK containers (`00 00 NN 00` header) | pack of `CLUT` blocks and `RECN`/`RGCN`/`RLCN` sprite sets | header not reversed; members found by magic |
| CPK raw pairs | 512-byte palette, next id 8bpp 256-wide bitmap | verified by rendering |
| `NCGR`/`NCLR`/`NCER`/`NANR` | standard Nitro 2D | verified by rendering |
| `.ntft` + `.ntfp` | DS textures, format by palette size | verified by rendering |
| `.nca` `.nci` `.nch` `.arc` | character / effect animation | not rendered; no text expected (guess) |
| CPK `NFI\0` (ids 1564-1581), `CMAP` (1189, 1191, 1196), `fs/Japanese/*.bin`, `dwc/utility.bin` | unknown; `dwc` is Nintendo's Wi-Fi setup library | not reversed |
| `scr/*.bin` (18) | dungeon parameters (no kana found) | guess |
