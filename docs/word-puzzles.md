# Word puzzles (LIPS): English answers and how the lines around them must read

The player taps letter tiles to build a word; the script compares it with fixed strings and answers each one. Tiles and
answers: `gfx/lips.tsv` (tile graphics and the build read it; a test checks that every answer can be built).
**An answer string in the script (box `choice` or `dialogue`, ends in ！ or ？) must be exactly the English below,
capitals and all.** The lines around it must make that word the natural answer. `%s` in these scenes = the built word,
in capitals with its ! or ? ("RED AND!"), often nonsense. No answer in time: Ogami blurts out his side job "Ticket taker!" (モギリ),
Shinjiro his own name "Shinjiro!" (しんじろう).

| Script | Question | Answers |
|---|---|---|
| ov14 | Iris explains the tiles; finish "Victory..." with "POSE" | ポーズ！ POSE! The spoken line: "Victory pose... Strike it!"; wrong: "Victory ticket taker!", "Victory %s" |
| ov15 | Which wire does Ogami cut, red or blue? | 青と赤！ BLUE AND RED! / 赤と青！ RED AND BLUE! / 赤！ RED! / 青！ BLUE! |
| ov16 | Orihime mangles "missing" (はぐれた) into **"hissing"** (グレた): "Reni... Reni is hissing!" "We went to Ginza together, and next thing I know, she is hissing." Ogami guesses the word she means | はぐれた？ MISSING? (right) / ぐれた？ HISSING? (he believes it: "Hissing...? Good grief, Reni..."; Sakura: "Don't you mean 'missing'?") / ほぐれた？ DISMISSING? (Orihime: "Yes, that's it! Reni is dismissing!" Kohran: "Now it makes even less sense!") / ほれた？ KISSING? (Orihime: "Yes, that's it! Reni is kissing!" Sakura: "I'd love to know who Reni is kissing, but... don't you mean 'missing'?") |
| ov18 | Gemini at the door, samurai password: "The password is...? 'Yama'!" (山 = mountain; make the meaning clear in Shinjiro's thought: "The reply to 'yama', the mountain...") | 川！ KAWA! (right: "The answer to 'yama', the mountain, is 'kawa', the river!") / 加山！ KAYAMA! (Kayama walks in) / 風林火山！ FURINKAZAN! (she takes him for Lord Shingen) / 山！ YAMA! ("'Yama' and... 'yama'? That's the same word!") |
| ov19 | Sagitta: "Shinjiro, you're fine with that, right?" | いいですよ！ YES MA'AM! / いいです！ YES YES MA'AM! / よいです！ YES YES YES! (polite: "%s Let's go, Sagitta-san.") / いいよ！ YES WAY! (cocky) / いやですよ！ NO MA'AM! / いやです！ NO NO MA'AM! (refuses) / いやよ！ NO WAY! (in a girl's voice: "No way! Never, ever!") / いいや！ YES NO! (Sagitta: "Yes, no... Is that a refusal? Or a 'yeah, sure'?") / いでよ！ COME! ("COME! O Sagitta, my faithful servant...!") / やすいよ！ DEAL! ("DEAL! Everything must go!!"; Sagitta: "What are you, a store clerk?!") / いい！ YES! ("Yes! That's a good one, Sagitta-san.", cocky) / いや！ NO! (refuses) |
| ov24 | Rika says "ambulance" for **ambiance** (フインキ for 雰囲気): "Fun, fun! I love a fun ambulance!" Sagitta: "It's 'ambiance', Rika." Rika shows Shinjiro the word: how do you say it? | ふんいき？ AMBIANCE? (right) / ふいんき？ AMBULANCE? (wrong; Sagitta: "Are you on Rika's level?") / むーど？ MOOD? (Sagitta: another word for it, not bad) |
| ov24 | Lobelia: "I'm not a **massage machine**" (肩たたき機). Shinjiro didn't catch it; Ogami tries to repeat it | かたたたきき？ MASSAGE MACHINE? (Shinjiro: "Ah... I see. 'Not a massage machine'!"). Wrong words are "SAUSAGE MACHINE?", "MESSAGE...?" and so on: "%s" |
| ov06, ov07, ov10 | Peeping at the baths: "M... M..." and then | 体が勝手に！ MY BODY WON'T OBEY ME! The next line: "N-No... My body... won't... obey me...!!" |
