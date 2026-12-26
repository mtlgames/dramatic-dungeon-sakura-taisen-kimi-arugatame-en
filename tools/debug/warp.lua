-- Debug warp: cold boot, New Game, and swap the first story script's index for the scene's (docs/re/scripts.md).
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='s050'" --frames 4000 --sheet
--   SCENE = 's<scenario index 1..137>' or a menu name (MENUS; tools/debug/scenes.tsv). Without it: flag check only.
--   --var "THEN='6 x;100 -'" presses keys once a warped scene is up (SETTLE frames after the warp, default 900).
-- scene_states.py passes SCENE_FLAG/SCENE_VAL; SCENE_OK/SCENE_FAIL is logged each time the check flips.
-- shortcut: scripts start from new-game flags; add RAM writes per scene if one needs story state.

local NEW_GAME_IDX = 50            -- the script New Game starts (ov14)
local RUN = { 0x20e8874, 0x20e8890 }  -- run_scenario(r0 = index): hooked before r0 is copied

-- Menu scenes: { scenario index (nil: stay on the title menu), presses once the scene is up }
local function down(n) return string.rep("6 down;40 -;", n) end
local X, A = "6 x;100 -;", "6 a;150 -;"
local OTHER = X .. down(2) .. A                 -- dungeon menu > その他
local BOOK = OTHER .. down(2) .. A              -- > 図鑑を見る
local MENUS = {
  m_menu = { 38, X }, m_item = { 38, X .. A }, m_floor = { 38, X .. down(1) .. A }, m_other = { 38, OTHER },
  m_status = { 38, OTHER .. A .. A }, m_profile = { 38, OTHER .. down(1) .. A },
  m_book_item = { 38, BOOK .. A .. A }, m_book_equip = { 38, BOOK .. down(1) .. A .. A },
  m_book_monster = { 38, BOOK .. down(2) .. A .. A }, m_hint = { 38, OTHER .. down(3) .. A },
  m_option = { 38, OTHER .. down(4) .. A },
  shop20 = { 20, "6 a;120 -;6 a;120 -;6 a;120 -" }, shop21 = { 21, "6 a;120 -;6 a;120 -;6 a;120 -" },
  t_multi = { nil, down(1) .. "6 a;500 -" }, t_wifi = { nil, down(2) .. "6 a;500 -" },
  t_friend = { nil, down(3) .. "6 a;500 -" }, t_option = { nil, down(4) .. "6 a;500 -" },
  t_saveinit = { nil, down(4) .. A .. down(3) .. "6 a;300 -" },
}
for n = 0, 9 do MENUS["boss" .. n] = { 10, down(n) .. "6 a;600 -" } end  -- the game's own leftover boss select

local function press(route)
  for n, key in route:gmatch("(%d+) ([^;]+)") do L.press(key, tonumber(n)) end
end

-- 'step<n>': the story from step n (0-96) of the game's own progress switch (0x20E4642), with what the game itself does
-- there: dungeon runs, base visits, end roll (step95), what follows the ending (step96)
local step = SCENE and tonumber(SCENE:match("^step(%d+)$"))
if step then
  L.load_route(ROOT .. "tools/routes/boot.txt")
  L.press("a", 6)
  L.on_exec(0x20e4642, function()
    if not step then return end
    memory.setregister("arm9.r0", step)
    L.log("WARP " .. SCENE .. " frame " .. L.frame)
    step = nil
    if THEN then L.press("-", SETTLE or 900); press(THEN) end
  end)
end

local menu = MENUS[SCENE]
local want = menu and menu[1] or SCENE and tonumber(SCENE:match("^s(%d+)$"))
if SCENE and SCENE ~= "" and not (want or menu or step) then error("warp.lua: no scene " .. tostring(SCENE)) end
if menu then THEN = menu[2] end
local warped = not want

if menu and not want then
  L.load_route(ROOT .. "tools/routes/boot.txt")
  press(THEN)
end

if want then
  L.load_route(ROOT .. "tools/routes/boot.txt")
  L.press("a", 6)  -- title menu: 最初から始める
  for _, addr in ipairs(RUN) do
    L.on_exec(addr, function()
      if not warped and memory.getregister("arm9.r0") == NEW_GAME_IDX then
        memory.setregister("arm9.r0", want)
        warped = true
        if THEN then
          L.press("-", SETTLE or 900)
          press(THEN)
        end
        L.log("WARP " .. SCENE .. " frame " .. L.frame)
      end
    end)
  end
end

-- String viewer: --var "VIEW='ov14:2280160,citr:12,camp:3,arm9:217e198'" shows those ids, in order and looping, in
-- place of the dialogue lines of the warped scene (use with SCENE=s050 and --mash 40). id = ovNN:/arm9:<RAM address,
-- hex> or citr:/camp:<table index>, read from work/unpacked (tools/unpack.py): the Japanese, whatever the build says.
-- hex:<bytes> shows any text: python tools/debug/view.py "English line" ... prints them encoded (textfmt.encode).
local SHOW_LINE = 0x20e5ac4        -- show_line(r0 = SJIS string): one dialogue box line
local BUF, SLOTS = 0x23C0000, 16   -- scratch RAM above the game's heap use; ring so a drawing line isn't overwritten
local function u32(s, i)
  local a, b, c, d = s:byte(i, i + 3)
  return a + b * 256 + c * 65536 + d * 16777216
end
local function read_id(id)
  local src, num = id:match("^(%w+):(%x+)$")
  if not src then error("warp.lua: bad string id " .. id) end
  if src == "hex" then return (num:gsub("%x%x", function(h) return string.char(tonumber(h, 16)) end)) end
  local file = ({ citr = "fs/text/CITR.DAT", camp = "fs/text/CAMPDATA.DAT" })[src] or (src .. ".bin")
  local f = assert(io.open(ROOT .. "work/unpacked/" .. file, "rb"))
  local data = f:read("*a"); f:close()
  local at
  if src == "citr" or src == "camp" then at = u32(data, tonumber(num) * 4 + 1)
  else at = tonumber(num, 16) - (src == "arm9" and 0x2000000 or 0x227C3C0) end
  return data:sub(at + 1, data:find("\0", at + 1, true) - 1)
end
if VIEW then
  local strings = {}
  for id in VIEW:gmatch("[^,%s]+") do strings[#strings + 1] = { id, read_id(id) } end
  local k = 0
  L.on_exec(SHOW_LINE, function()
    if not warped then return end
    local s = strings[k % #strings + 1]
    local at = BUF + (k % SLOTS) * 0x100
    local text = s[2]:sub(1, 0xFF)
    for i = 1, #text do memory.writebyte(at + i - 1, text:byte(i)) end
    memory.writebyte(at + #text, 0)
    memory.setregister("arm9.r0", at)
    k = k + 1
    L.log("VIEW " .. s[1] .. " frame " .. L.frame)
  end)
end

-- The three books list everything as known: --var BOOK=1 (monster / item "seen" checks return 3)
local BOOK_CHECKS = { 0x208b4f8, 0x208b4a8, 0x208b664 }

local last
L.on_frame(function(n)
  if BOOK and n == 2000 then
    for _, a in ipairs(BOOK_CHECKS) do memory.writeword(a, 0x2003); memory.writeword(a + 2, 0x4770) end
  end
  if n == FRAMES then L.log("IDX " .. memory.readbyte(0x220D186)) end  -- the value a new scenes.tsv row needs
  if SCENE_FLAG then
    local ok = warped and memory.readbyte(SCENE_FLAG) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
