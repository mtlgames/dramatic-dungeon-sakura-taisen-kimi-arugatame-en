-- Story page viewer (tools/debug/pages.py runs it, after warp.lua and drawlog.lua): once the warped scene shows its first
-- line, its script returns into a small loop that makes the calls listed in the file PAGES instead, so every page of
-- the overlay is shown in the game's own box, whatever branch it is on. One shot per finished page (pNNNN.png) and per
-- choice (cNNNN.png).
--   PAGES = file of "<function> <r0> <r1> [ids [text hex]]" lines (hex); IDX = scenario index of the scene
local SHOW_LINE, WAIT_KEY, CHOOSE, ALLOC, win = 0x20e5ac4, 0x208a920, 0x20e641c, 0x2073338, nil  -- ALLOC: a free window
local SLOT_TEXT, LONGEST = 0x21eebfc, "Coquelicot"  -- pointer the %s buffers hang off (function 0x20733E0)
local RING, CODE, SLOT, BUF = 0x23C0000, 0x23C0800, 0x23C0840, 0x23C0900
local SET_CHOICE, ring = 0x20e639c, 0
local GIVE, CAPTAIN = 0x2088bd4, 0x220d568  -- item(id, owner, 1): put it in the captain's bag (object at *CAPTAIN)
local LOOP = { 0x4C04, 0x6820, 0x6861, 0x68E2, 0x68A3, 0x4798, 0xE7F8, 0x46C0 }
-- loop: ldr r4,[pc,#16] =SLOT; ldr r0,[r4]; ldr r1,[r4,#4]; ldr r2,[r4,#12]; ldr r3,[r4,#8]; blx r3; b loop
local ops, k, running, page, shot_at, last, names = {}, 0, false, 0, nil, 0, {}
for l in io.lines(ROOT .. PAGES) do
  local f, a, b, id, text = l:match("^(%x+) (%x+) (%x+) ?(%S*) ?(%x*)")
  ops[#ops + 1] = { tonumber(f, 16), tonumber(a, 16), tonumber(b, 16), id, text }
end
L.skip_render(not ROLL)            -- ROLL=1: one long call (credits), shot by --shot-every

L.on_exec(SHOW_LINE, function()
  local lr = memory.getregister("arm9.r14")
  if running or memory.readbyte(0x220D186) ~= IDX or lr < 0x227C3C0 or lr >= 0x2288760 then return end
  running, last, MASH = true, L.frame, 0
  for i, h in ipairs(LOOP) do memory.writeword(CODE + 2 * i - 2, h) end
  memory.writedword(CODE + 0x14, SLOT)
  memory.setregister("arm9.r14", CODE + 1)
end)

local function shoot(delay, kind)
  if not running or shot_at then return end
  page = page + 1
  shot_at = { L.frame + delay, string.format("%s%04d", kind, page) }
  L.skip_render(false)
end

L.on_exec(CODE, function()
  if ops[k] and ops[k][1] == ALLOC then win = memory.getregister("arm9.r0") end  -- what the last call returned
  k = k + 1
  local op = ops[k]
  if not op then
    if not L.stopped then L.log("PAGES done " .. page) end
    L.stop()
    return
  end
  last = L.frame
  if op[1] == CHOOSE then shoot(45, "c") end
  local d = op[4]:match("^@(%d+)")          -- "@<frames>:<name>": a picture, shot that long after its call
  if d then shoot(tonumber(d), "g") end
  local at = memory.readdword(SLOT_TEXT) + 0x368D  -- 64 bytes per %s of a line: the longest name in each
  for n = 0, 5 do
    for i = 1, #LONGEST + 1 do memory.writebyte(at + 64 * n + i - 1, LONGEST:byte(i) or 0) end
  end
  memory.writedword(SLOT, op[2]); memory.writedword(SLOT + 4, op[3]); memory.writedword(SLOT + 8, op[1] + 1)
  memory.writedword(SLOT + 12, 1)
  if op[1] == GIVE then memory.writedword(SLOT + 4, memory.readdword(CAPTAIN)) end
  if op[4] ~= "" then names[#names + 1] = op[4] end
  if op[5] ~= "" then  -- its text: copied to scratch RAM, r0 (show_line) or r1 (choice, box) points there
    local line, choice = op[1] == SHOW_LINE, op[1] == SET_CHOICE
    local at = BUF
    if line or choice then at, ring = RING + 0x80 * (ring % 16), ring + 1 end
    memory.writedword(SLOT + (line and 0 or 4), at)
    for h in op[5]:gmatch("%x%x") do memory.writebyte(at, tonumber(h, 16)); at = at + 1 end
    memory.writebyte(at, 0)
    if not (line or choice) then
      memory.writedword(SLOT, win)
      shoot(24, "t")
    end
  end
end)

L.on_exec(WAIT_KEY, function() shoot(20, "p") end)

L.on_frame(function(n)
  if running then memory.writeword(0x21D0BE0 + 0x54 + 0x38, 0) end  -- no typing delay
  if shot_at and n >= shot_at[1] then
    L.shot(shot_at[2])
    L.log("PAGE " .. shot_at[2] .. " frame " .. n .. " " .. table.concat(names, ","))
    names, shot_at = {}, nil
    L.skip_render(not ROLL)
    L.press("a", 4)
    L.press("-", 2)
  elseif running and n - last > (ROLL and 9000 or 1500) then
    L.log("STUCK at op " .. k); L.stop()
  elseif running and not ROLL and n - last > 90 and (n - last) % 40 == 0 then
    L.press("a", 4)
    L.press("-", 2)
  end
end)
