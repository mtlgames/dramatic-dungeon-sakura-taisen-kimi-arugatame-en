# Story synopsis (ov14-ov34)

Source: `work/jp/ov14.txt` .. `ov34.txt`. "L123" = line 123 of that file. "(guess)" = not stated in the script, "(series)" = known from the series only. Fixed names: `glossary.md`. English marked "proposal" is not a ruling.

### Story order
- Overlay order = story order: Tokyo (ov14-17, Ogami leads), New York (ov18-20, Shinjiro), airship (ov21), Paris (ov22-23, Ogami), then either captain, chosen by the player (ov24-34).
- ov28, ov29, ov30 and ov31 are parallel: one run plays only one of them, by who is trapped with the captain. ov27 before them and ov32-34 after them are shared, with one variant per companion.
- ov01-ov13 (talks between missions): see `docs/synopsis_hub.md`. Chapter names here are ours; no episode titles appear in these scripts.

### Reading the extracted text
- **Shared strings.** Inside one overlay an identical row is stored once and used by every variant. The dump shows it only in the first variant, so later ones look cut off ("すみれくんを見捨てるなんて、" + shared "できるわけがないだろう！"). Give a shared row English that fits every speaker and name and still works in second place: "Abandon Sumire-kun?" + "There's no way I could do that!"
- **Wrong speaker labels.** In calls (ov15 L10-43, ov16 L35-64 and L77-101, ov18 L74-80) many lines labelled Ogami or Shinjiro belong to the caller (Kohran, Orihime, Kayama, Ratchet). ov25 L130-133 "Ogami" is La Hire. In ov33 L197-374 lines labelled Ogami or Shinjiro are mostly the companion's. Go by voice, not by label.
- **Unnamed variants ("-").** Companion lines come in a fixed order: Sakura, Sumire, Maria, Kanna, Iris, Kohran, Orihime, Reni, Erica, Glycine, Coquelicot, Lobelia, Hanabi, Gemini, Sagitta, Rika, Diana, Subaru; in ov33 then Ratchet, Kayama, Kaede, Kasumi, Yuri, Tsubaki, Mell, Ci, Plum, Anri. Lines shared with an earlier speaker are missing.
- **Two routes.** Other "-" lines often pair up: Ogami (俺, blunt), then Shinjiro (ぼく, polite).
- **Other labels.** Thug = Inspector Salt (called 警部). RichMan = the mayor of New York (Mayor Graham, guess). Oh = Dr. Wong. c132 = a voice before its owner is shown. c133 = Noko the ferret. c85 = the bomb demon. c88 = the BM Gang. c56 = the mimic mage. c40/c41 = Rose Division Robots.
- Choices are often listed far from the replies they lead to.

### Who is who
**Captains**
- Ichiro Ogami (m): commander of the Imperial Combat Revue, captain of the Flower Division, stage director. Has led the Paris Flower Division too. Also the theater's ticket taker (モギリ), a running joke.
- Shinjiro Taiga (m): Ogami's nephew, captain of the New York Star Division. Polite, easily flustered. Says 一郎叔父 "Uncle Ichiro".

**Tokyo Flower Division (all women)**
- Sakura: swordswoman from Sendai, plays Jeanne on stage. Sumire: ex-star, director of Kanzaki Heavy Industries, afraid of spiders. Maria: gunner with a past in Russia. Kanna: Okinawan fighter, big eater, afraid of snakes; bickers with Sumire.
- Iris: 15 now and insists she is grown up; healer; teddy bear Jean-Paul. Kohran: inventor whose gadgets explode. Orihime: Italian, "the Red Noble", mangles Japanese. Reni: once in the European Star Division with Subaru; terse.

**Paris Flower Division (all women)**
- Erica: clumsy novice nun (series), loves pudding. Glycine: Norman noble with an axe. Coquelicot: circus girl and magician. Lobelia: convict, the "Devil of Paris", alias Saphir. Hanabi: shy archer, blushes "ぽっ".

**New York Star Division**
- Gemini (f, says ボク): cowgirl who loves samurai, daydreams aloud. Sagitta (f): lawyer, hot temper. Rikaritta "Rika" (f): child gunslinger, pet ferret Noko = her "emergency food". Diana (f): trainee doctor, vegetarian, faints.
- Subaru: sex never told. Never write he/she/his/her, also in other people's lines. Often narrates in the third person.

**Staff**
- Tokyo: Yoneda (m, retired commander), Kaede (f, vice commander), Kayama (m, Moon Division captain, Ogami's old friend, plays guitar), Wind Division: Kasumi, Yuri (f, office; Yuri is the gossip), Tsubaki (f, shop).
- Paris: Grand Mere (f, commander), Sakomizu (m, head of the Arc de Triomphe branch), Mell (f, prim), Ci (f, bubbly), Jean (m, mechanic).
- New York: Sunnyside (m, commander, showman), Ratchet (f, vice commander, feels guilty about her past with the Flower Division), Dr. Wong (m, mechanic), Plum (f, bar, flirts), Anri (f, shop, prickly with Shinjiro). Plum + Anri = ワンペア.

**Enemies**
- Jeanne d'Arc (f): calm, polite, wants to replace a "dead" God. Not wicked; betrayed and deceived.
- Dunois (m): commander at Orleans. First guards her, then turns against the plan to save her. Loves her (guess, ov26 L71-73, L282-284).
- La Hire (m): loud, bull-like brawler, loyal to Jeanne.
- Gilles de Rais (m): old alchemist who revived Jeanne.

**Late reveals (never hint earlier than the Japanese does)**
- ov20: Dunois' immortality ran out after 500 years; Jeanne and La Hire drank the new elixir.
- ov24: the Emerald Tablet that Ogami smashed in ov23 was a replica, meant to buy Gilles time.
- ov25/26: La Hire's elixir never worked; Gilles is suspected.
- ov32: Gilles only ever used Jeanne as a puppet god. ov33: she still takes him with her to God.

### Things that must match across files
- **The title line.** Dunois, ov26 L284: 君あるがため……俺は戦うことができたんだ. In ov33 every companion quotes it back to the captain. Same words in both files, fitting any speaker. Proposal: "Because of you" (works in past and present).
- **The treasures.** Elixir of Life (Tokyo) + Ouroboros Ring (New York) + method on the Emerald Tablet (Paris) = Philosopher's Stone, made at the South Pole.
- **Word-guess scenes (LIPS).** The player taps letters to form a word; %s holds the word. The letters are graphics (G10 in `docs/re/graphics.md`), so the controller decides the final words. Scenes: ov14, ov15, ov16, ov18, ov19 (two), ov24 (two). Nonsense answers are モギリ (Ogami) and しんじろう (Shinjiro): one English word for each, everywhere.
- **Set phrases (proposals).** 勝利のポーズ…… / 決めっ！ "Victory pose..." / "Strike it!"; 帝国華撃団、参上！ "The Imperial Combat Revue is here!"; ……、出撃せよ！ "..., move out!"; イッツ・ショータイム "It's showtime!".

## 14 Episode 1 - Prologue and Ueno Park (Tokyo)
scripts: ov14.json
- Prologue: Gilles wakes Jeanne. God is dead, so you are God.
- Taisho 18, Imperial Theater, first night of "The Maid of Orleans". Sakura plays Jeanne, Orihime a decoy king, Maria the real Charles VII, Kanna the enemy general. After an earthquake the real Jeanne appears on stage; the audience thinks it is part of the show.
- The stage lines L29-30 and L39-48 return in ov34 (L54-67) with changes. Keep the wording parallel.
- Choices L54-75: lower the curtain / keep going / pretend not to see. All end with the show going on.
- Tokyo has become a maze, spirit crystals fail, no Koubu. Kohran hands out the Portable Kinematron Kai (two screens and a touch screen: a DS joke). The Wind Division returns; "who are you again?" is a joke choice.
- Order choice L173, "Prepare for flower viewing!", is an old joke; the cast is delighted (L174-177).
- Mission: Ueno with Sakura and Iris, tutorial (buttons, turns, SP); Maria joins. Jeanne wants the Elixir from a boy. Boss: Jeanne.
- LIPS L313-333: finish "Victory ..." with ポーズ. Wrong: 勝利のモギリ.

## 15 Episode 2 - Fukagawa Manor (Tokyo)
scripts: ov15.json
- Yoneda and Kaede know of the Elixir of Life. Kohran calls: Kanna went into the manor alone. Yoneda explains the daily patrol (L44-55).
- Joke chain: Kohran saw a "giant purple butterfly monster". It is Sumire. Kohran begs Ogami to keep it secret; Kanna says it aloud (L135).
- Kohran's gadget いろいろ発射くん introduces status effects; Ogami expects it to explode.
- Sumire panics at spiders, Kanna at snakes; each mocks the other. Choices L108-114 and L140-149: whom did you come for?
- Boss: the bomb demon (c85). He ends sentences in バク: 爆 (bomb) and 獏 (baku, the dream-eating beast).
- LIPS L177-235: which wire? Red = more spiders, blue = more snakes. Both = right. Only one = just smoke. No answer = the clock was never connected; Kohran wants to repair the bomb.

## 16 Episode 3 - Ginza Underpass (Tokyo)
scripts: ov16.json
- Kanna turns Sumire's title 取締役 (director) into 戸じまり役 (door-locker). ov17 L3 has Orihime's version, 取り締まられ役 (the one being disciplined). Proposal: "bored director" here, "the one who gets directed" there.
- Kayama enters with music and a line about friends. News: Gilles de Rais, 15th century alchemist, fought beside Jeanne; the elixir may be needed for the Philosopher's Stone.
- LIPS L35-68: Orihime says Reni ぐれた (went bad) and means はぐれた (got separated). Other words: ほぐれた (came undone), ほれた (fell in love), モギリ. Proposal: "gone bad" for "gone missing"; also "gone loose", "gone gaga".
- Kayama calls about unidentified items, with a proverb. Orihime can identify one item per floor.
- Reni was not lost at all: Orihime was (L127). Reni never steps in traps.
- Boss: the BM Gang, who quote the ghost story おいてけ堀. Orihime mangles folk tales: おいてけボーリング (bowling), 着たきりスルメ (dried squid) for 舌切りスズメ (Tongue-Cut Sparrow). Reni corrects her each time.
- Choice: small or large basket. The gang drops a Black Market Membership Card and returns in ov18.

## 17 Episode 4 - Great Shibuya Cavern (Tokyo)
scripts: ov17.json
- Kayama: the elixir slows ageing for about 500 years or turns people into monsters. The Stone stops ageing for good.
- The boy from ov14 has the elixir; his mother and sister wait outside. "God died, I became immortal, so I must take His place" (Jeanne).
- Boss: Dunois, polite and full of doubt. Choices L99-125 change his answers. After "Guess we'll go home" (L103) Ogami scolds himself.
- Jeanne holds the boy hostage. Whatever Ogami chooses, he shields the boy and is cut down. Jeanne takes the elixir: "One down..."
- Ends on the companions screaming his name (L176-180: Sakura, Captain, Iris, Kohran, Orihime). Shinjiro hears of it in ov19.

## 18 Episode 5 - Under Greenwich Village (New York)
scripts: ov18.json
- Shinjiro's flat, morning. LIPS L7-38: Gemini at the door wants the reply to 山 (mountain). 川 (river) = right, the samurai classic. 加山 makes Kayama walk in (the name contains "mountain"). 風林火山: she takes him for Shingen Takeda. 山 only repeats her word. しんじろう or silence: she attacks the door.
- Steak for breakfast, then a quake. The city is a maze and their two flats are now next door to each other.
- Ratchet calls: come to the theater underground. Gemini daydreams a farewell scene, playing both parts (L85-88), "なんちて".
- An unknown machine blows up and leaves items behind (L95-98).
- Rika brings food and can be asked to look for more; she calls everyone 子分 (underling). Her law: bad guys get shot. Diana joins and identifies an old man's medicine.
- Boss: the BM Gang again. "おいてけ" is mistaken for Gemini's stomach (L184-187). Each companion advises differently on mercy.

## 19 Episode 6 - Central Park (New York)
scripts: ov19.json
- Briefing: Ogami was badly hurt by Jeanne. Commander Sunnyside is missing. Joke choice: Gemini is the swordswoman ("Gemini Chop!").
- LIPS L57-81: Shinjiro answers Sagitta with words made of similar letters: yes, no, "No way!" in a girl's voice, いいや (no? or fine?), "Come forth, my servant!", "It's cheap!". Each has its own retort.
- Subaru joins, striking in a straight line through friend and foe. Subaru and Sagitta bicker; choices L141-153. Boss: a steam crab.
- LIPS L180-194: ぎっくり腰 (strained back) / どっきり腰 (invented: startled back) / へっぴり腰 (weak-kneed). Subaru: also called 魔女の一撃, "the witch's blow". Sunnyside: fitting, a woman did it (Jeanne). ov20 L3 calls back to the "witch".
- Jeanne and La Hire wanted a ring and threw his back. Choice: diamond (Sagitta), old one (Subaru), both. Ends with nobody carrying Sunnyside; ov20 opens with Shinjiro doing it.

## 20 Episode 7 - Skyscraper Tower (New York)
scripts: ov20.json
- Sunnyside half remembers "ウロオボエ" (hazy memory) for Ouroboros. Ratchet and Subaru explain alchemy.
- Gemini recalls that the mayor bought the Ouroboros Ring. Mission: save him. Joke order: "clean all the windows!"
- Inspector Salt (label Thug) sends the "boy" home without knowing who he is; "those guys" (アイツら) = the Combat Revue.
- La Hire asks Shinjiro's name. **Choice with long effects:** true name, "no name for you", or "Michael Sunnyside". With the last one La Hire says "Sunnyside" in ov20 L108, ov21 L9 and ov25 L133.
- Dunois sends La Hire away and asks Shinjiro to work with Ogami and save Jeanne from herself.
- Boss: La Hire. He comes back to life and strikes Dunois down. Jeanne gets the ring. Cliffhanger: a sound overhead (the Ahab, ov21).

## 21 Episode 8 - Aboard the Ahab
scripts: ov21.json
- Rescue by the Ahab. "Sunnyside" variant: "How does he know my name?" Ogami is alive; Shinjiro's joke answers: a ghost? sightseeing?
- The Emerald Tablet is in the Louvre. Course: Paris.
- Introductions, Tokyo and New York; the player picks who. Each pair is a small joke: Sumire vs the silent Subaru, Maria and Sagitta (drinks), Iris and Noko (もしものゴハン = emergency food), Kanna and Rika (how to grow), Reni and Subaru (old comrades), Diana and rafute (vegetarian), Ratchet and her past. ov24 repeats the scene with Paris; keep the same terms.
- L223-231: a quarrel over whose captain is better. Then Kouma attack in the air.
- Choices L246-256 change nothing. The Ahab crashes near Paris.

## 22 Episode 9 - Waterways of Paris
scripts: ov22.json
- Gilles has already found the Emerald Tablet and does something "first" (the replica, revealed in ov24). Keep L5-6 vague.
- Ogami wakes with his head on Erica's lap. Choices: "Good morning" / "Who are you?" / "Let me stay like this". Erica says 頭が悪かった (bad head) for 頭の打ち所 (hit his head badly).
- Erica is lost. Coquelicot joins; she jumps over water, boxes and foes.
- Order choice: 帝国華撃団 earns a protest, because here they are the Paris Combat Revue. 勝利のポーズ is given too early.
- Boss: a mimic mage (c56) who talks in "...です!?" and copies Erica. "This is a nightmare" -> "What's that supposed to mean?"

## 23 Episode 10 - The Louvre
scripts: ov23.json
- The mage escapes by offering pudding, Erica's weakness.
- Chattes Noires: Mell and Ci, then Grand Mere's briefing: find the tablet and destroy it. Ogami goes alone.
- Glycine and Hanabi (hits a whole room) join. Lobelia, choice L139-149: サフィール makes her play sweet, then "バカだからか？".
- Lobelia has robbed a shop; Rose Division Robots give chase. Statues turn into golems; who pays for the art? (L180-198)
- Gilles appears. Choice: smash the tablet or hesitate. He leaves suspiciously quickly (L224). Everyone from the airship arrives.

## 24 Episode 11 - Welcome party and Notre-Dame
scripts: ov24.json
- Introductions, Paris and New York. Sagitta is appalled by Lobelia. パリナデシコ plays on ヤマトナデシコ. Erica asks Subaru about a topknot. Sakomizu: "Haven't you forgotten someone?"
- LIPS L72-89: Rika says フインキ for 雰囲気 (atmosphere). ふんいき = right, ふいんき = wrong, ムード = English, Sagitta is impressed. Proposal: Rika says "ambulance"; AMBIANCE right, AMBULANCE wrong, MOOD.
- LIPS L95-113: Lobelia lost a shooting match to Maria and must massage her shoulders. Ogami repeats her word 肩たたき機 to Shinjiro (written かたたたきき, a tongue twister); モギリ is the nonsense answer.
- Alarm under Notre-Dame. From here the player picks Ogami or Shinjiro and three companions from everyone.
- Gilles: the smashed tablet was a replica. In the Shinjiro route the two meet for the first time and "that man" = Ogami.
- Boss: Jeanne. Gilles rescues her. New signal: the South Pole.

## 25 Episode 12 - Frozen Hell (South Pole)
scripts: ov25.json
- Briefing with optional questions, choice of captain, words from Yoneda and Grand Mere to either.
- One line per companion at the ice (L66-83) and at the entrance (L93-112). Grand Mere coins the name 氷獄 (L86).
- Boss: La Hire. To Ogami he introduces himself (L122-129). To Shinjiro he speaks of a rematch (L130-133), in three versions: true name, no name, "Sunnyside" (the ov20 choice). Dying, he suspects Gilles.
- Boss: Dunois, no longer himself: loyalty to Jeanne has taken over his mind (L177). He asks to have her freed from "God's chains". Choices: promise, or "no guarantees" (Lobelia and Subaru approve).

## 26 Episode 13 - Final battle with Jeanne
scripts: ov26.json
- Jeanne: would you become a monster to destroy the Stone? Three answers; all lead to a fight.
- The Stone is finished and she takes it. From L78 she speaks in fragments: keep the pauses.
- "I won't give up!" or "Is it over...?" Then the Ahab arrives. One line of support per character, often one for each captain (L106-137, L166-190).
- Ring of spirit crystal; everyone's power together. Order choice: Imperial, Paris or New York Combat Revue.
- After the fight: today you are the hero of France. A voice from God. Jeanne: "Thank you". Ogami says 君, Shinjiro あなた.
- Dunois and La Hire say goodbye. **Title line L284.** Where is Gilles? The ice begins to collapse.

## 27 Episode 14 - Trapped under the ice
scripts: ov27.json
- Captain and one companion alone. One set per person: Ogami with Tokyo, Paris and their staff; Shinjiro with New York; Kayama has both.
- L1-34 are short reactions ("Where are we?"), then a block per person ending in "Let's go, X!" and a reply. Several blocks share rows.

## 28 Episode 14a - Rescue: Tokyo Flower Division
scripts: ov28.json
- Parallel with ov29-31. The companion pushes the captain aside and gets a foot caught in the ice. "Leave me."
- Choices for all: "I can't do that!" / "All right..." (then he cannot do it) / "We die together. But not now." / silence. All end in the rescue and "We'll go home alive, together". Most rows are shared.
- Orihime says she hates him (L75-77) and takes it back (L184). Reni's "waste of forces" (L82-83) = Subaru's words in ov30 L54-55, "as I said before". Same English in both.

## 29 Episode 14b - Rescue: Paris Flower Division
scripts: ov29.json
- As ov28. Coquelicot lies that she is free ("like a rope escape"). Lobelia jokes about history books, newspapers and "a lovers' suicide".
- Lobelia: "バカだからか？" (L21) and "バカは死ななきゃ直らない" (L73).

## 30 Episode 14c - Rescue: New York Star Division
scripts: ov30.json
- As ov28, Shinjiro's voice. Plain speech to Gemini and Rika, です/ます to Sagitta, Diana and Subaru, so the choices come in two versions.
- Gemini lies that she is free. Sagitta argues with numbers (which is less, 1 or 2?). Subaru: see ov28.
- "We are one in body and soul. Without everyone it isn't the Star Division" (L61); same row in ov31 L149.

## 31 Episode 14d - Rescue: staff
scripts: ov31.json
- As ov28, for Kayama, Kaede, Kasumi, Yuri, Tsubaki, Mell, Ci (Ogami) and Ratchet, Kayama, Plum, Anri (Shinjiro).
- Kayama gets anger instead of romance: "I misjudged you!" (L200-203, L217-220).
- Mell wishes for Ci's jokes, Ci for Mell's fine words (L181-185): keep them as a pair.

## 32 Episode 15 - Gilles de Rais
scripts: ov32.json
- Gilles blocks the way out and wants revenge for the Stone. The companion pleads: Jeanne understood us, why can't you? (one version each, L8-39)
- He calls Jeanne a useless tool. The companions are outraged (L46-61). Final boss (guess: the fight follows L63).

## 33 Episode 15 - Jeanne's farewell
scripts: ov33.json
- Jeanne comes for the beaten Gilles. Choice: take him / no / can you forgive him? After "no" the companion asks for mercy; Lobelia instead offers to burn him to ash, and Ogami gives in.
- Jeanne and Gilles leave: "Back to the days when we all believed in each other."
- Walk to the exit: was Jeanne a "heretic"? Will the Flower or Star Division be called that one day? The companion: no, because we have you. **Every companion quotes 君あるがため.** Then "Smile, smile!" (Glycine borrows it from Erica, L257).

## 34 Ending
scripts: ov34.json
- The Ahab returns; versions for Ogami (L3-28) and Shinjiro (L29-46). Party plans, Sumire's cooking, last victory pose (L47; L48-53 are the replies when the player stays silent, guess).
- Epilogue at the Imperial Theater: "The Maid of Orleans" again, with a new last line by Sakura: "living among the people, guiding them to a future of light!" It answers ov14 L47-48 (光もたらすもの). Echo the wording.
