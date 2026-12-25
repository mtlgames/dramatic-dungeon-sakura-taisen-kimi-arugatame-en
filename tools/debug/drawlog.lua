-- Log every string the game draws with its window: DRAW <caller> <layer> <x>,<y> <width>x<height px> frame <n> <text hex>.
-- Use with warp.lua (--script tools/debug/warp.lua --script tools/debug/drawlog.lua); tools/boxlog.py reads the logs.
local LAYERS = 0x21D0BE0            -- 7 text layers of 0x54 bytes (docs/re/text.md)
local seen = {}
L.on_exec(0x201DBE4, function()     -- draw_string(r0 = layer, r1 = string)
  local layer, s = memory.getregister("arm9.r0"), memory.getregister("arm9.r1")
  if layer > 6 or s < 0x2000000 or s >= 0x2400000 then return end
  local hex = {}
  for i = 0, 511 do
    local b = memory.readbyte(s + i)
    if b == 0 then break end
    hex[#hex + 1] = string.format("%02x", b)
  end
  local o = LAYERS + layer * 0x54
  local line = string.format("DRAW %x %d %d,%d %dx%d", memory.getregister("arm9.r14") - 5, layer,
    memory.readwordsigned(o + 0x20), memory.readwordsigned(o + 0x22),
    memory.readwordsigned(o + 0x1C) * 8, memory.readwordsigned(o + 0x1E) * 8)
  hex = table.concat(hex)
  if not seen[line .. hex] then
    seen[line .. hex] = true
    L.log(line .. " frame " .. L.frame .. " " .. hex)
  end
end)
