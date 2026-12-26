-- Full bag: puts items in the captain's bag just before a menu scene of warp.lua opens its first window, then walks the
-- list. Runs after warp.lua, with emu.py --debugger:
--   --var "SCENE='m_item'" --var "ITEMS='189,187,131'"      item numbers 1-302, listed in this order
local ALLOC, GIVE, CAPTAIN = 0x2073338, 0x2088bd4, 0x220d568  -- window(); item(id, owner, 1); *CAPTAIN = the captain
local CODE, SLOT, BACK = 0x23C0800, 0x23C0840, 0x23C0860
local LOOP = { 0x4C04, 0x6820, 0x6861, 0x68E2, 0x68A3, 0x4798, 0xE7F8, 0x46C0 }  -- as in pages.lua
local RETURN = { 0x4C01, 0x4802, 0x4B02, 0x4718 }  -- ldr r4,[pc,#4]; ldr r0,[pc,#8]; ldr r3,[pc,#8]; bx r3
local ids, k, r4, lr = {}, nil, nil, nil
for n in ITEMS:gmatch("%d+") do ids[#ids + 1] = tonumber(n) end

L.on_exec(ALLOC, function()
  if k or memory.readbyte(0x220D186) ~= 38 or memory.readdword(CAPTAIN) == 0 then return end
  k, r4, lr = 0, memory.getregister("arm9.r4"), memory.getregister("arm9.r14")
  for i, h in ipairs(LOOP) do memory.writeword(CODE + 2 * i - 2, h) end
  for i, h in ipairs(RETURN) do memory.writeword(BACK + 2 * i - 2, h) end
  memory.writedword(CODE + 0x14, SLOT)
  memory.setregister("arm9.r14", CODE + 1)
end)

L.on_exec(CODE, function()
  if k == 0 then  -- back from the window call: keep what it returned for its caller
    memory.writedword(BACK + 8, r4)
    memory.writedword(BACK + 12, memory.getregister("arm9.r0"))
    memory.writedword(BACK + 16, lr)
  else
    L.log(string.format("GIVE %d -> %x", ids[k], memory.getregister("arm9.r0")))
  end
  k = k + 1
  memory.writedword(SLOT, ids[k] or 0)
  memory.writedword(SLOT + 4, memory.readdword(CAPTAIN))
  memory.writedword(SLOT + 8, (ids[k] and GIVE or BACK) + 1)
  memory.writedword(SLOT + 12, 1)
  if not ids[k] then
    L.press("-", 400)
    for _ = 1, math.ceil(#ids / 10) do L.press("right", 6); L.press("-", 54) end  -- a page of ten
    L.press("a", 6); L.press("-", 114)
  end
end)
