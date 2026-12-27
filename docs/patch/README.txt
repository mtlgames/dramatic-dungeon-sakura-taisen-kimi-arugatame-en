Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS, Sega, 2008)
English translation, version {VERSION}. Unofficial fan translation.

WHAT IS IN THE PATCH
English story, menus, items, system messages, pictures with lettering and staff credits. Voices and the Japanese
game logo stay as they were.

WHAT YOU NEED
Your own dump of the Japanese game (no game data is included):
{BASE}

HOW TO PATCH
With xdelta3 (or a front end such as Delta Patcher or xdelta UI):

    xdelta3 -d -s "your dump.nds" SakuraTaisenKimiArugatame_EN_v{VERSION}.xdelta "patched.nds"

The patched ROM must be:
{PATCHED}

It is 128 MiB (the original is 64 MiB) because the English pictures are stored uncompressed. It was tested in the
DeSmuME emulator only, not on a flashcart or console.

Start a new game, or continue an in-game save. Do not load savestates made on the Japanese ROM.

Do not share patched ROMs. Sakura Taisen is (c) Sega; this project is not affiliated with Sega.

Bug reports: https://github.com/mtlgames/dramatic-dungeon-sakura-taisen-kimi-arugatame-en/issues
