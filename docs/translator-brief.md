# Translator brief - Dramatic Dungeon: Sakura Taisen - Kimi Arugatame (Nintendo DS, 2008)

You translate part of the Japanese script into English for a fan patch. A turn-based dungeon crawler (Mystery Dungeon
style) in the steampunk 1920s of Sakura Wars: the Combat Revues of Tokyo, Paris and New York (theater troupes by day,
demon fighters in steam armour by night) hunt the revived Jeanne d'Arc. Warm, comic, theatrical. Heroes: Ichiro Ogami
and his nephew Shinjiro Taiga.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Never edit tools/, script/ or glossary.md.
Read files over ~4 KB in parts (Read with offset/limit, about 40 lines of a batch at a time, several calls per message);
a whole read of a big file comes back cut. Skip nothing.

## Read first
1. `docs/style-reference.md` - character voices and example pairs (dialogue and voice batches; skip for name batches).
2. `build/terms_<batch>.txt` - names and terms for this batch: use them exactly (full rules: `glossary.md`).
3. `docs/synopsis.md` (story, ov14-ov34) or `docs/synopsis_hub.md` (ov01-ov13) - only the sections of the overlays your
   ids belong to, plus "Who is who". Don't give a reveal away early.

4. `docs/word-puzzles.md` if a batch has ids of ov14, ov15, ov16, ov18, ov19 or ov24: the answer words are fixed.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`.
- speaker: who says it; empty = narration, a menu, or the speaker of the lines around it. `cNN` = a minor character.
- box: dialogue | choice | voice (a short cry or remark in a dungeon) | msg (dungeon log) | book (encyclopedia) |
  item_desc | item_name | msg_name (monsters, characters, card hands) | wNN (menu, NN pixels wide) | verb ...
- limit: `2x39ch` = 2 lines of about 39 letters. Pixels count, not letters: `check` measures them. `NNbytes` = hard cap.
- ` / ` in the Japanese separates the lines of ONE box: translate the box as one text. The tool wraps it; write no line
  breaks except where a list needs one (`[n]`).
- box `dialogue, line 1, beside: ...`: the game stores a repeated line once, so this line is also drawn in other boxes, next
  to other lines. Translate only this line, as one line that reads well before or after the line shown and also with a
  different name or speaker in its place ("Abandon Sumire-kun?" + "There's no way I could do that!").
- Lines are in story order. Two similar runs in a row are usually the Ogami and the Shinjiro version of one scene.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`. No Japanese, no accents.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.
Dry run: `python -X utf8 tools/batches.py fit "text" --id <id>`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt wordplay
  so the joke still lands (no translator notes).
- Keep the speaker audible: turn register markers into the English devices of the style reference. A line any speaker
  could have said is a mistake.
- Never abbreviate to fit. Rephrase; if a line can't fit without losing meaning, keep the meaning as well as you can and
  report `LONG: id - what was dropped`.
- Honorifics stay when spoken (Ogami-san, Ogami-kun, Ogami-han); given name first. 隊長 = "Captain".
- Control codes `[c:05]`, `[13] 0,4;`, `[r]` and conversions `%s %d %3d`: copy every one, same order for `%`. A colour code pair
  wraps the same words as in the Japanese. No a/an right before `%s`, no "'s" problems ("%s's" is fine), no "%dth".
- `[n]` inside a JP string: keep line lists as lists; for running text let the tool wrap (leave it out). A trailing `[n]`
  is added by the tool.
- choice: short and in the hero's own voice; the same Japanese choice must get the same English everywhere, and no
  choice may begin with the complete text of another choice of its question.
- msg: one plain present or past sentence like a roguelike log ("%s took %d damage!"). Fragments (`%sを`) are the start
  of a sentence continued by the next string: make the English pieces read in the drawn order.
- Kana-only stretched words, onomatopoeia: natural English cries.

## Names (item_name, msg_name, wNN, verb)
- Title Case, no article, full words. Same Japanese element = same English element in every name:
  封紙 Seal, 指輪 Ring, 盾 Shield, 弾 Bullet, 袋 Bag, 霊水 Spirit Water, 薬 Medicine, ワナ Trap, 銃 Gun, 刀 Katana,
  剣 Sword, 槍 Spear, 斧 Axe, 発明品 Invention, 降魔 Kouma, 脇侍 Wakiji, 蒸気 Steam, 大/ハイ Great/High,
  二式/三式/四式/二型 Type 2/3/4, 耐X Anti-X (耐毒 Anti-Poison), X特効 Slayer (霊体特効 Ghost Slayer), X見切り X Ward.
- Kind words: 霊体 ghost, 植物 plant, 人形 doll, 魔人 fiend, 機械 machine, 降魔 Kouma, 脇侍 Wakiji.
- Real loanwords go back to their source (ラ・イール La Hire, ティフォーン Typhon, クラーケン Kraken, フランベルジュ Flamberge).
- Puns get an English pun of the same kind (ホットケー木 "Hotcaketree", 斧彦ロボ "Onohiko Robo").
- `にせ%s` = "Fake %s". Unidentified items: adjective + kind ("Purple Medicine", "Libra Seal", "Wool Bag").
- Skill and special-attack names: skills in English, special attacks in romaji (Roko Mekkyaku: Kaito Ranma). A bracketed
  or spaced kana reading under a special attack becomes its English meaning in the same brackets.

## Books, help, descriptions, dungeon log (book, profile, help_*, item_desc, top_desc, msg, voice)
- `【X】` = `<X>` (`<Normal Attack>`, `<Special Attack>`), `『X』` = `"X"`, a leading `・` = `- `, `■` before a coloured title: leave
  it out. Never write `[` or `]` except for the codes. No full-width blanks: drop padding inside coloured titles.
- `1903年 1月 3日 生まれ` = `Born January 3, 1903`; `身長 176cm 体重 65kg` = `Height 176 cm   Weight 65 kg`; `血液型 Ａ型 星座 山羊座` =
  `Blood type A   Capricorn`; `出身地 日本・栃木` = `From Tochigi, Japan`.
- Descriptions are running text in plain, slightly playful prose: join the Japanese lines and let the tool wrap; keep a
  list as a list with `[n]`. Descriptions that share a sentence pattern in Japanese share it in English
  (`このワナにかかると、` = "Step on this trap and ..."; `この指輪をはめると、` = "Wear this ring and ..."; `読むと、` = "Read it and ...").
- Names of items, monsters, skills, menus and commands are already translated: look each up and copy it
  (`grep -h -A1 '"jp": "合体攻撃' script/arm9.json`; the English is the `en` below it).
- msg: the pieces of one sentence are neighbours in the file and in the log (`%sを ` + `%s に 使った！`). Read the whole run, then
  write pieces that join in that order ("%s is " + "used on %s!"). Past tense, no article before `%s`.
- `ポイント` = "points", `金 %d` = "%d gold", `レベル%d` = "level %d", `ターン` = "turn", `フロア` = "floor", `部屋` = "room", `マス` = "space",
  `仲間` = "ally", `魔物` = "monster", `快心の一撃` = "critical hit", `混乱` = "confused", `眠り` = "asleep", `暗闇` = "blinded".
- voice: at most 2 short lines, in character (style reference). A special attack shouted in kana with a line break and
  blanks is `Roko Mekkyaku:[n]    Kaito Ranma!`: romaji, same spelling as the glossary or the skill name in `script/arm9.json`.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
