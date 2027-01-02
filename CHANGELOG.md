# MoT2AG Changelog

Side project: bringing **Death to Spies: Moment of Truth** content into **Alekhine's Gun**, with the official
level editor.
Newest first. Still an experiment: nothing to download yet.

All code and analysis are done by Claude (Anthropic's AI assistant). Hiei- had the idea and does all the testing
in the editor and in the game. Advice on the editor and on missions: Liz Shaw.

![Mission accomplished: Project Y played to the end in Alekhine's Gun](docs/mot2ag/mission-score.jpg)

## 2027-01-02: mission accomplished

**Project Y can be played from the first corridor to the score screen.** Hiei- finished it in 15 minutes 26, with the invisible and silent cheats: no crash, no alarm, rank "Professional".

- **Logs on the Steam version (tested):** the DLL now keeps one folder per game session in `MissionsBonus\Logs`: duration, memory, the log of the game, and after a crash its exact address. The Windows user name is removed from it. Nothing else to start, so a player who has a crash only has to send that folder.
- **Burnt lights after loading a saved game (fixed, tested):** Hiei- started the game again, loaded his game, and found the lamps far too bright. Project Y turns off the glow that Alekhine's Gun adds around the lamps, but only did it at the beginning of the mission, not when a saved game is loaded. The opposite was wrong too: after Project Y, the glow stayed off in the official missions. Both are fixed.

  ![The same saved game, loaded before and after the fix](docs/mot2ag/save-burnt-light.jpg)

- **Not everybody may enter the laboratory (tested):** dressed as a soldier, the player is stopped at the door before the decontamination room ("You are not allowed in here"). Dressed as a scientist, he goes in. That is the rule of the original. And the guard means it: Hiei- went in anyway, and was shot in the decontamination room.

  ![Stopped at the door, going in anyway, and the result](docs/mot2ag/guard-soldier.jpg)

- **Saved games of Project Y (tested):** a game saved in the colonel's office, then loaded from the main menu, comes back exactly as it was: the stolen uniform, the man on the floor, the bullet already fired.

  ![Saving, the list of saved games, and back in the office](docs/mot2ag/bonus-save.jpg)

- **The original game too (tested):** the missions no longer need our own copy of the game. A small `dinput8.dll` and a `MissionsBonus` folder are added next to the game: fixes are applied in memory, our scripts are read instead of the originals, and no file of the game is replaced. Removing the DLL brings the normal game back. Our changes (outfits, guards, photos, ladders...) are only there inside a bonus mission: the game switches when it loads a level, and the menu and the official missions stay exactly as they were. Checked by going back and forth ten times between the menu and Project Y. Tested by Hiei- on the Steam version: menu, A Mole Among Us, menu, Project Y, menu, each with the right files. That session also showed a crash at the very end, after the window was closed: our second set of characters was never given back to the game. Fixed. The 60 FPS limit and the map cursor are left to AG_CrashFix. First try on the Steam version: everything worked, from the menu to the first corridor.

  ![Weapons and orders: the briefing of Alekhine's Gun with Project Y](docs/mot2ag/bonus-briefing.jpg)

- **Mission names in 7 languages (tested):** the list shows "DtS1 Level 7 - Project Y", "DtS1 Niveau 7 - Projet Y", "DtS1 Уровень 7 - Проект Y"... depending on the language of the game. Hiei- went through all seven in the game: accents and Cyrillic letters are right, and the longest name still fits.

  ![The menu line and the mission name in the languages of the game](docs/mot2ag/bonus-languages.jpg)

- **A "BONUS MISSIONS" line in the main menu (tested):** until now the launcher went straight into Project Y. Hiei- asked for a real entry in the menu of the game, between "Load game" and "Game statistics". It opens a list of our missions in the same page, with the same font and the same controls; only Project Y is in it for now. Choosing a mission goes on like in the game: difficulty, film, briefing with the weapons, mission. The 11 missions of Alekhine's Gun and the way they are unlocked are not touched. Going back from the list works, and the other lines of the menu still open the right page. The name is temporary, and written for the 7 languages.

  ![The new line, the list, the difficulty, the film](docs/mot2ag/bonus-menu.jpg)

- **Where Project Y comes from:** it is a mission of the first Death to Spies. Our files come from a Moment of Truth folder in which the older missions were added, hence the mistake in the README, now corrected.
- **One press for a photo (tested):** the four photos worked, but the picture never looked blurred while focusing, so LB / RB seemed to do nothing and only a red circle changed. The camera now opens with the focus already right: aim at the drawing, press A, done. A first try without the viewfinder worked too, but seeing the drawing is nicer, as in Moment of Truth.

  ![Taking a photo: the action, the drawing in the viewfinder, the message](docs/mot2ag/photo-one-press.jpg)

- **The loading picture of the original (tested):** Alekhine's Gun still looks for pictures while loading, although none of its own missions has any. It wants three, and with only one it showed nothing. So we gave it the picture of Moment of Truth three times, hoping for a small film... and got three cyclotrons side by side. Second try, the good one: a short film on the whole screen just before the mission, with a fade at both ends, like the cutscenes of Alekhine's Gun.

  ![Project Y, on the whole screen before the mission](docs/mot2ag/loading-fullscreen.jpg)

  The first try:

  ![Three cyclotrons for the price of one](docs/mot2ag/loading-three.jpg)

- **A pitch-black corner in the colonel's office (fixed, tested):** next to the safe, the walls were completely black, while the original game only has a light shadow there. Our light maps leave out the light of the ceiling lamp, because the game adds it itself; but behind the furniture that light never arrives, so nothing was left. The shadows of this room now keep some light of their own. A first export removed the black but left a dark slanted trace on the pillar; a second pass took care of it.

  ![The corner next to the safe: Moment of Truth, our level before the fix, our level now](docs/mot2ag/office-black-corner.jpg)

- **No key, no safe (tested):** in front of a safe without its key, the message of the original game shows up, for the colonel's safe and for the one of the laboratory.

  ![You have no key to unlock the safe: the colonel's office and the laboratory](docs/mot2ag/mission-no-key.jpg)

- **A scientist checks on a sleeping colonel (seen in game):** he found the body, leaned over it, and went back to work without raising the alarm. This behaviour comes from Alekhine's Gun.

- **The four photos, the two keys and the two safes (tested):** the colonel and the professor are put to sleep with chloroform, their keys open the safes, and the documents are inside.

  ![Behind the colonel, who has the key of his safe](docs/mot2ag/mission-colonel.jpg)

  ![The documents of the colonel](docs/mot2ag/mission-docs.jpg)

- **The smoke diversion, the exit, the score screen and the return to the menu (tested).**

## 2027-01-01, evening: the whole mission

![The alarm has been raised: three minutes before the exits are locked](docs/mot2ag/alarm-countdown.jpg)

**Where we are:** everything planned for Project Y is now in the level, from the briefing to the exit. This is a candidate version. Guards, disguises, alarm, map and subtitles have been seen in game. The photos, the safes and the exit were played the next day.

- **The scientist who bumped into the officer (fix to be tested):** he brushed past the officer talking at the foot of the stairs, stopped two metres away from the electrical panel and turned knobs in thin air. He now walks along the wall, twice as far from the officer, and works right in front of the panel.

- **Laughs no longer wipe a subtitle (to be tested):** when someone laughed during a colleague's story, "(laugh)" replaced the sentence halfway through. Laughs and short answers now wait until the current sentence is over. The console also stops writing two messages on top of each other.

- **Subtitles in five more languages (tested):** Hiei- played the level in Russian, German, Portuguese, Spanish and Italian, and the subtitles show up in all of them. One small flaw in Russian: the game's font has no "ё", which left a hole in some words. It is now written "е", as in the official missions.

  ![Subtitles in Russian, German, Portuguese, Spanish and Italian](docs/mot2ag/subtitles-languages.jpg)

- **Picking a lock in front of a guard (fix to be tested):** in our level the guard waited behind the player until the lock was open, then fired. Hiei- checked in an official mission, the hotel in Bern: there the guard walks up and cuts the lock-picking short. Our guards got stuck on a gesture the game could not find; they now interrupt first and make a gesture afterwards.

- **More guards tested in game:** two more guards do their job. One sends scientists away from the showers, another protects the laboratory: he stops the player at the door, then he and a colleague open fire when the player stays inside. Picking a lock in front of a patrol ends badly too.

  ![The guard of the laboratory stops the player](docs/mot2ag/guard-lab.jpg)

- **Clean hands at last (tested):** the scientist of the showers now really washes his hands.

  ![The scientist washing his hands](docs/mot2ag/wash-hands.jpg)

- **Reactions work from start to end (tested):** the guard of the office no longer gives up and shoots the player about 14 seconds after his warning. An officer saw through the disguise in about 9 seconds and fired. The professor recognised the player, cowered, and the alarm followed ten seconds later: siren, 29 guards on high alert and the three-minute countdown. Loading a saved game works too.
  Everything is slower than in Moment of Truth (8, 2.5 and 2 seconds for the same scenes). Hiei- finds these times reasonable, so they stay.

  ![The professor hides after recognising the player](docs/mot2ag/professor-hides.jpg)

- **Guards with their back to the door (tested on three guards out of seven):** the guard of the cyclotron room still let a scientist walk past. He stands with his back to the room he protects, so he never saw anyone enter it. Seven guards now also watch a small area in front of their door.

- **A guard who gives up (fixed, tested):** Hiei- ignored the guard and walked into the office reserved for officers. The guard followed him, waved his arms, then went back to his post and left him there. In Moment of Truth, the same walk ends with the player being shot after about 8 seconds.
  The forbidden zone only covered the entrance of the room. For the eight guards, it now covers the room behind them, so staying inside should have consequences.

  ![The same office: Moment of Truth on the left, Alekhine's Gun on the right](docs/mot2ag/guard-office.jpg)

- **Some people are quicker than others (tested):** Alekhine's Gun has a speed setting for each type of character, and its own targets use it. The more outfits somebody sees through, the faster he now recognises the player: about 6.5, 5 or 4 seconds according to the code, instead of 10 for everybody.
  This is hard on purpose: it will be lowered after the first tests if needed.

- **Disguises are worth something again (tested):** we had misread a setting of Moment of Truth. We took the "disguise level" of each character for how suspicious he is. It actually says which outfits he can see through: nobody, scientists only, scientists and soldiers, or everybody.
  Until now, anyone suspicious saw through all three outfits. Out of 72 characters, 17 still recognise the player as a scientist, but only 8 as a soldier and 5 as an officer (42, 30 and 10 during the alarm).

- **Not copied on purpose:** in Moment of Truth, people see through the disguise so fast that Hiei- finds the level unplayable. The level uses the speeds of Alekhine's Gun.

- **First short test without cheats (6 minutes, no crash):** the first guard does his job. When the player opens a door reserved for officers, he raises his hand, the message appears, and the player has to step back.

  ![A guard stops the player in front of a room for officers only](docs/mot2ag/guard-stop.jpg)

  The scientist outfit held for the whole walk, with no alarm. The French subtitles fit on two lines. Saving during the mission went through; loading that save has not been tried yet.
  Still to be tested: two of the diversions and the end of the alarm countdown.

- **The map opens on the whole floor (tested):** the four floors now fit in the frame.

  ![The whole basement as soon as the map opens](docs/mot2ag/map-whole-floor.jpg)

- **The scientist who never washed his hands (fixed, tested):** our earlier fix did not work. The name we had picked is only the name of the sound, not of an animation, so he did nothing in front of the basin.
  He now uses the real animation of Alekhine's Gun, and stands in front of a tap at the same distance as in the official levels.

- **Doors confirmed:** Hiei- no longer gets stuck in the doors of Project Y since the player has the width of Moment of Truth.


- **The whole mission in the seven languages of the game (tested, translations to be proofread):** briefing, objectives, map, messages and conversations now exist in English, French, German, Italian, Spanish, Portuguese and Russian. The German, Italian, Spanish, Portuguese and Russian texts are first versions: they still have to be checked by people who speak the languages.

- **Guards react to your outfit (tested, a few guards still to check):** as in Moment of Truth, eight guards now block a passage and tell you who is allowed: officers only, no scientists, or no soldiers. Some people can also see through your disguise: a few of them all the time, many more once the alarm is raised.
  Moment of Truth has four levels of suspicion, Alekhine's Gun only one, so they all recognise you at the same speed. Picking a lock in front of somebody is now noticed too.

- **Last behaviours of the characters (to be tested):** the officer upstairs does his round again and has a word with each of his three guards. In a fight, the guards can use the 164 firing positions of the original level (behind corners and boxes).

- **French texts and subtitles (tested):** objectives, map, messages and the 77 different lines of conversation now exist in French. The level follows the language of the game.
  Alekhine's Gun already has a language setting, but it is well hidden: last line of the video options, and only from the main menu.

- **Subtitles on two balanced lines (tested):** the game fills the first line and often leaves one or two words alone below. The long lines are now cut near the middle, after a full stop or a comma when possible. This needed a small change in our copy of the game, which ignored our line breaks.

- **The full alarm (tested up to the start of the countdown):** until now, pressing an alarm button only started the siren. As in Moment of Truth, all the guards and officers now go on high alert, the scientists near the button panic, and a countdown starts: after 3 minutes the exits are locked and the mission is lost.
  Alekhine's Gun still has the countdown function of the old game, but nothing in the engine reads it any more, so the level counts by itself. It survives saving and loading.
  Not carried over: the guards searching sector by sector, because that function no longer exists.

- **Scientists were counted as soldiers:** in Alekhine's Gun, the scientist class belongs to the soldiers. Killing one counted towards the limit of 8 soldiers, instead of the limit of 6 scientists. Fixed in our copy of the scripts.

- **The map opens on the whole floor (tested):** it used to open very close to the player, and even the widest zoom could not show a floor entirely. The widest zoom now fits each floor in the frame, and our copy of the game opens the map that way.

- **Slow map cursor (tested, "much better"):** with a controller, the cursor of the map crawls. This comes from the game: it moves the cursor by a fixed step per frame instead of per second, so it gets slower with our 60 FPS limit. Our copy of the game now moves it three times faster.
  It has since been rewritten to count in seconds (same speed at 60 FPS), and it is an option of [version 0.3 of the crash fix](https://github.com/davhuit/Alekhine-s-Gun-Random-Crashes-Fix).

- **Two funny poses fixed (washbasin tested, cabinet to be tested):** Hiei- caught a scientist peeing in a washbasin. The original game does it too: it reuses that animation in front of the basin of the showers. Alekhine's Gun has a real "wash hands" animation, so he now uses that one.
  In the control room, a scientist had his whole hand inside a cabinet. He and his colleague at the same kind of cabinet now stand 22 cm further back.

- **Conversations are done (tested in game):** people now answer each other properly all over the level, without having to look for them. The whole fishing conversation was heard from start to end.

- **First test of the photos and of the fake failure:** the camera opens right in front of the drawing, but the photo was not accepted. Alekhine's Gun has a small focus game there, and nothing explains it on screen: the red circle has to fade first.

  ![Photographing a drawing of Project Y with the camera of Alekhine's Gun](docs/mot2ag/mission-photo.jpg)

  The fake failure did nothing visible: no smoke, no sound, no reaction. Both actions were also too hard to reach, the zones of the original being very small.
  Changed since (tested): much larger zones, a hint for the focus, and smoke that is now part of the level.

- **Objectives and map show up in game (tested):** the three objectives, the original radio message and the marks on the map are there on the first try.
  The photos, the safes and the end of the mission were tested later.

  ![The objectives of Project Y in the menu of Alekhine's Gun](docs/mot2ag/mission-objectives.jpg)

- **Four floors on the map (tested):** Hiei- asked for the floor button to work. The original game shows the whole building on one plan; the map now has a basement, a ground floor and two upper floors,
  and the stairs can be clicked to change floor. The game finds the floor of the player from the zones of the level, so they were numbered too.

- **Map and titles fixed, same weapons as the original (tested):** some rooms were empty or had a zigzag outline, because Alekhine's Gun only draws shapes turned one way. Long titles also ran into each other.
  The player now starts with the equipment recommended by the original: silenced pistol, knife and chloroform.

  ![The map in game, first version](docs/mot2ag/mission-map-first.jpg)

  *First version, in game.*

  ![The map after the fix, split into four floors](docs/mot2ag/mission-map-floors.png)

  *After the fix, drawn by our own tool.*

- **The mission itself is in (first version):** until now Project Y was only a place to walk around in. It now has the objectives of the original:
  photograph four drawings, open two safes (in the laboratory and in the colonel's office), then leave the building.
  - The professor and the colonel carry the keys of the safes. Killing either of them fails the mission.
  - The three diversions are back: fake a failure in the laboratory, set off the alarm signal in the basement, call the officer away from his post.
  - Photos use the camera of Alekhine's Gun, in front of the four drawing boards.
  - Killing too many people raises the alarm, with a warning before.
  - The original map of the level is converted: both games use almost the same map format.
  - Left for later, with the reactions of the guards: guards who stop you depending on your outfit, and the exits closing three minutes after the alarm.
  - Only checked so far by running the script on its own, outside the game.

## 2027-01-01: tour of the outfits, ladders and glass

- **People answered each other with nonsense (fixed, tested):** Hiei- noticed that the conversations made no sense, like "Family's got a new hitman in town" followed by "I think they said it was gonna rain Saturday".
  The game finds the answer by its position in a second list, without looking at its name, and our two lists were not in the same order. They are now.
  In our simulation, the fishing conversation now goes through all of its seven lines. The original lists of Alekhine's Gun do not follow that order either, so the same thing may happen in the normal game.

- **Longer test, 12 minutes, no crash:** the officer and the scientist, back at their original place, talk again (14 lines), and three soldiers were heard talking for the first time.
- **The crash fix has its own project:** [Alekhine's Gun - Random Crashes Fix](https://github.com/davhuit/Alekhine-s-Gun-Random-Crashes-Fix). First public version released (v0.2).

- **Crash fix considered good:** 26 test sessions since the fix, about 1 h 40 of play, and not a single crash. Only tested in Project Y so far, not in the normal missions.

- **Real English subtitles on screen (tested in game):** with nobody bumping into them, the officer and the scientist talk again, now with Hiei-'s transcribed sentences.

  ![Officer and scientist with a real subtitle](docs/mot2ag/real-subtitle.jpg)

- **Back to their original place (tested):** moved against the wall, the pair looked out of place. They return to where MoT puts them,
  and the people who take the stairs now walk around them instead.

- **The officer and the scientist kept being bumped (confirmed, see above):** another scientist walks back and forth to the stairs, and the pair stood exactly on that path.
  Each bump sent them back to their places instead of letting them talk. They now stand 2.5 m further, along the wall, and a small push no longer interrupts them.
  The real English sentences do show up in the game's log.

- **Real English subtitles (work, see above):** Hiei- wrote down all 91 sentences, in English and in French. The English ones now replace the placeholders.
  Short answers are no longer a problem either: each sentence has its own sound name, so the text always matches the voice.
  The text also showed which lines mean the same thing for men and women, so they can now answer each other properly in every mixed conversation.

- **Conversations work (tested in game):** officer and scientist, and a scientist with a woman in the classroom, now talk with voices and subtitles.
  Making voices travel in a straight line did bring the sound back.

  ![Scientist and woman in the classroom](docs/mot2ag/classroom-talk.jpg)

- **The officer and the scientist talk to each other (seen in the game's console), but without sound or subtitles:** each one starts a subject and gets an answer from the other.
  The missing subtitles were our mistake: a small distance counter added for testing stopped the script at the first line. Fixed and tested.
  The missing sound is probably linked to the way the game carries voices from room to room, through the doors, instead of in a straight line. MoT's voices now use
  the straight line, like most scripted dialogues in Alekhine's Gun. Tested since.

  ![Officer and scientist in conversation, with the log](docs/mot2ag/officer-talks.jpg)

- **Officers, scientists and women should now talk together (works for the officer, see above):** found why the officer and the scientist stay silent. Alekhine's Gun only lets two people talk
  if they use the same list of lines. Officers, scientists and women each have their own list, in MoT as in our port, but MoT has no such rule.
  Our copy of the game no longer applies it. The engine also passes a line to the other person by its number in the list, so the three lists now share the same numbering.
  Voices should also carry 20 m instead of 10.

- **Voices, gestures and subtitles together (tested in game):** the two scientists on the walkway talk, move their hands and get their placeholder subtitles.

  ![Two scientists talking, with the log of each line](docs/mot2ag/talk-gesture-subtitle.jpg)

- **Characters answer each other (seen in the game's console):** the two scientists near the cyclotron now follow each other: a line, its answer, then both of them laugh.
  The officer and the scientist at the foot of the stairs, who do talk in MoT, still stay silent here. Voices also carry only 10 m, against more than 30 m in MoT: that explains part of the silence.

- **Nobody talked at all in the next test, our mistake (fixed, see above):** the engine accepts 30 phrases at most in one list, and adding MoT's made it 35. We had also missed that
  Alekhine's Gun already has a few phrases of its own in there, mixed with the coughs. MoT's phrases now replace them instead of being added on top.

- **People talking to themselves (first version, see above):** in MoT, staff who are alone also say a few words now and then ("perfect weather"). Alekhine's Gun has the same feature,
  and it was already on for most of our characters, but its list only holds coughs, sighs and whistles. MoT's 18 American phrases were added to our copy, and they get placeholder subtitles too.
  Every voice we add is now caught at one single place in the game, whether it is part of a conversation or not.

- **Characters should now answer each other (tested):** found why a line was never followed by its answer. MoT calls the links between two lines "Dest",
  Alekhine's Gun only reads links called "Transition". We had kept MoT's name, so all 157 links were silently ignored and every line started a new subject.

- **Subtitles shown in game, doors fixed (tested in game):** the first placeholder subtitle appeared on screen at the first attempt, while two scientists were talking.
  With MoT's player width, Hiei- did not get stuck in a single door.
  The new log also shows a problem we could not see before: a character says a line, but the other one never gives the matching answer. Solved since.
  The other groups in the level have not been checked yet.

  ![Placeholder subtitle during a conversation](docs/mot2ag/subtitle-test.jpg)

- **Subtitles for conversations, first try (works, see above):** each line spoken near the player should now show a placeholder such as "subtitle test 29", until the
  real sentences are written down. The engine picks the lines by itself, so our copy of the game hands each one to the level script, which checks the
  distance and displays the text. Known limit: short answers ("yeah", laughs) are picked at random from a few recordings, so the game cannot tell which one it plays.

- **Getting stuck in open doors (fixed, see above):** Hiei- kept getting stuck in doorways and said the character felt too big for them. He was right: the player
  is 10% wider in Alekhine's Gun than in Moment of Truth, and wider than the guards, who walk through without trouble. Our copy of the settings
  puts MoT's width back.
- **Who says what (tested):** our copy of the game now writes every line of a MoT conversation in its log, with the name of the speaker.
  It will show whether everybody talks, and it is the first step towards subtitles. MoT has none for these lines: 74 sentences to write down by ear.
- **First real conversation heard in game:** two scientists facing each other near the cyclotron, with complete sentences this time.

  ![Two scientists talking near the cyclotron](docs/mot2ag/scientists-talking.jpg)

- **Why nobody really talks (tested):** in game we only hear short bits like "alright", never a whole conversation. In Alekhine's Gun soldiers are only
  allowed to talk with other soldiers; in MoT they also talk with the staff. Two of this level's five talking groups are an officer and a scientist, so they were
  probably kept silent. Our copy of the AI settings now allows both, as in MoT.
- **Locked door picked in game**, phones heard at their new level, and the background music lowered by another 25%.

- **Caught while lockpicking:** a guard saw Hiei- at the locked door and attacked. We had not added anything for this: Alekhine's Gun reports
  a picked lock as a suspicious act by itself, to anyone close enough. So lockpicking already has to be done without a witness, as in MoT.

- **Sound mix, first pass (tested):** with every volume slider at 100%, the loudspeakers in the corridors covered the voices, and the background
  music was a little loud too. The loudspeaker track and the ringing phones are now at half their level and the background music too (0.5 to 0.25, then 0.19). Voices are unchanged.

- **Conversations heard in game:** Hiei- caught bits of MoT's dialogue while walking through the level. Less than in MoT, where guards also
  comment on what the player does: that belongs to the outfit and zone rules, kept for the end. Seven minutes of play, no crash.

- **Locked doors: we had it wrong, and they were already done.** The number we took for a lock on five doors is the noise the door makes for
  the AI when it opens. The test showed it at once: the first of the five, at the top of the starting stairs, simply opened. Reading the game's own loading code
  gave the real lock setting, and MoT only uses it three times in this mission: one door in the brown corridor and the two safes. All three
  have been locked in our level since the doors were first added, which also explains an old mystery: a door Hiei- had to lockpick when we thought none was locked.
  The five noisy doors stay, since MoT has them too.

- **Alarm buttons working (tested in game):** after a shot, the guard who was on alert waits a few seconds, walks to the button on the wall, presses it, and the siren starts.
  He even shouts "Alert! We have intruders!": that line was never heard in our tests before.
  As far as Liz Shaw and we know, nobody ever sounds an alarm in Alekhine's Gun. The code inherited from Moment of Truth turns out to be still there and
  still working: it only needed something to start it. Our level script now does.
  MoT's background music also starts in the level, on top of the loudspeaker music that was already there.

  ![A guard at the alarm button; the siren has just started](docs/mot2ag/alarm-button.jpg)

- **Alarm buttons, second test: still nothing, our mistake (fixed, see above):** the new code sat in a script function that Alekhine's Gun never calls by itself.
  The official levels call it from their own start and load functions; ours did not. MoT's music was set up in that same function: in every game log we kept,
  it never starts in the level either. Both should now work.

- **Alarm buttons, first test: nobody presses them (not enough, see above):** a guard finds the body of his colleague, says "He's dead", stares at it for
  20 seconds and walks back to his post. Our rule waited for him to kneel and examine the body, and he never did. The level script now uses the game's own "has seen a body" and
  "is on alert" events to send one witness to the nearest button. No crash, and the new voices and lines load without error, but the test stayed in
  a corridor where nobody talks.

  ![The guard looks at the body, then simply goes back to his post](docs/mot2ag/body-no-alarm.jpg)

- **Conversations (tested):** both games turn out to share the same conversation system, down to the names of the settings, so MoT's dialogue for
  this mission could be converted as a whole instead of being rebuilt by hand.
  - Three sets of lines: soldiers and officers, scientists, women. 131 dialogue steps in all, with MoT's order kept: a line, its answer, jokes and
    laughs, pauses, and different reactions in a small or a large group.
  - 12 characters can talk, with their original settings, and 230 of MoT's voice files were added. The sound list of the game itself is not changed: our copy
    of the game reads a second list.
  - Two more soldiers get back their original role: walking around their spot and smoking.
  - Alekhine's Gun has no laughing animation, so the characters nod on those lines for now.
- **Alarm buttons (tested):** MoT's 10 alarm buttons are back. Alekhine's Gun still has everything needed (the button, the siren, the script event), but
  no rule in its AI files ever sends anyone to press one, and none of the six official levels we can open has such a button. We added the rules to our copy: a guard goes
  to the nearest button after checking a body, or after losing sight of an enemy he was fighting; so does a panicking civilian once things are calm.
  The siren then sounds for 3 minutes, as in MoT.
  What makes the guards suspicious is not changed, and for now the siren does not change how they behave. That part will come last.
- **Two guards follow their officer (to be tested)**, as in MoT.

- **The missing broom (fixed, tested in game):** the woman who sweeps the classroom had nothing in her hand. Alekhine's Gun does have a small hand broom for
  this exact animation, as in MoT, but its developers had switched it off in their files. Switched back on in our separate copy of the scripts, it
  did appear in game, but floating in front of her hand and the wrong way round: the original model is built along the wrong axis. We measured its position on ten frames of the test video, then made our own turned copy of the model. The
  handle is now in her hand and the bristles brush the floor. The original game files are not changed.
  If she is killed while sweeping, the broom falls and lies flat on the floor next to her.
  According to Liz Shaw, sweeping was made early in development for the missions Omerta and Check and Mate, like weight lifting, playing the
  saxophone and the drums, and then dropped: this is cut content from Alekhine's Gun, now back in use.

  ![The classroom is swept for real now](docs/mot2ag/broom.jpg)

  ![First try: the broom floats in front of the hand, bristles towards her feet](docs/mot2ag/broom-first-try.jpg)

- **Routines working (tested in game):** the characters stand on the floor, sit on their chairs, and go from console to console, blackboard, cupboard or even the toilets.
  No crash in this 9-minute game.

  ![In game: working at the machines and consoles, sitting in the classroom, writing on the blackboard](docs/mot2ag/routines-ingame.jpg)


- **Half-buried characters (fixed, tested in game):** the first routines work: the characters now go from one work spot to the next. But many
  of them walk around with their legs under the floor, and some sit next to their chair. Two mistakes in our conversion:
  - In the official levels, a work spot floats about 3.9 units above the floor and the game lowers the character onto it. Ours were on the floor,
    so everyone ended up about 4 units too low as soon as they used one. This probably also explains the two characters stuck inside each other.
  - A work spot points the opposite way from the character who uses it. We had not taken this into account when moving the body to match MoT's pose, so the shift went in the
    wrong direction. Every seated character now lands within 2 units of a real chair, instead of 8 to 12 units away for most of them.

  ![Before the fix: a scientist and an officer with their legs under the floor](docs/mot2ag/sunk-legs.jpg)

- **Mirror that would not break (fixed, tested in game):** in the basement toilets, the first mirror took several bullets without breaking. The glass
  is only a few hundredths of a unit in front of the solid box of its frame, so the bullet could hit the frame first. That box is now set further back on
  both mirror models.
- **60 Hz, second try (tested in game: a steady 60):** the game did switch to 60 Hz according to its own log, yet it still ran at 120. Most likely Windows keeps the screen at its
  own refresh rate. Our copy of the game now also spaces its frames itself.

- **60 Hz in full screen (not enough, see above):** Alekhine's Gun always picks the highest refresh rate of the screen, so it ran at 120 frames per second here.
  Our copy of the game now asks for 60. It is a single number at the top of the launcher script; 0 brings the original behaviour back.
- **Wavy glass (tested in game):** the airlock windows now distort what is behind them, as in MoT, and they still shatter when shot.

  ![Airlock window: wavy glass, the shot, then a clear view once it is broken](docs/mot2ag/wavy-glass.jpg)

- **Short ladders (fixed, tested in game):** near the top, the player still dropped back a little, as if he missed a few rungs. Frame by frame, the
  whole body snaps down in a single frame. Alekhine's Gun starts every climb with an animation that already lifts the player by several units. On a
  ladder this short he is past the arrival point before that animation ends, so the game pulls him back down to play the last one. The tall ladder
  leaves enough room, which is why it looks fine.
  In our copy of the game, that first animation now stops early on short ladders, at the moment where the body best matches the start of the last one, and
  the two are blended over 0.4 seconds. Tall ladders are not changed. `$EchelleCourte = 0` at the top of the launcher script brings the old behaviour back.
  - Going down: the game slides at 60 units per second, so the end of a short ladder went by in 0.06 seconds; our copy now slides at 18 (tested in game).
  - We also measured that nearly all of the official ladders checked have a rung every 3.7 units, while MoT's are 4.85 apart, so the hands do not
    land exactly on them. Not changed for now.

- **Work spots fixed (tested):** the first export of the routines only kept 1 work spot out of 88. Each spot ends with a small text we had
  missed: the spare waypoint to use when the spot cannot be reached on foot, such as a chair. MoT has the same data, so it is now copied as well.
- **Patrols and routines (tested):** MoT's own data for this mission is now read and converted.
  - 5 soldiers walk their original patrols, including the round on the walkway around the cyclotron.
  - 33 characters go from one work spot to the next: machines, radios, desks, railings, sweeping, smoking... with MoT's order and durations
    (88 spots).
  - MoT's 38 animations do not exist in Alekhine's Gun. Each one is replaced by the closest pose of the game, mostly chosen by measuring the position of
    the hands and the body in both games. When needed, the character is moved so that the body ends up in the same place.
  - Still missing: conversations, the alarm buttons, and the spots that belong to the mission itself. The other 34 characters keep their fixed pose or a short loop.

  ![The five patrols and the work spots, seen from above](docs/mot2ag/routines-map.jpg)

- **Random crashes: a cause found in the original game, and a fix (tested):** the launcher caught a new crash, 79 seconds into a game.
  The guards' AI runs on two threads at once: the main one, and a background one that computes what each guard can see and where he can go.
  Two things were missing in the original code:
  - Both threads use the same "AI pool" of memory **without any lock**. The game's general memory does have one; it was forgotten here.
  - The counters that say "this object is still in use" could be changed by both threads at the same instant. One change was lost, and the
    object was deleted while the other thread still needed it.

  The memory is then silently damaged and the game crashes a little later, anywhere, which fits crashes that are never in the same place.
  The more characters, the more likely it gets: this level has 72.
  We ran the game's own code in a simulation of two interleaved threads, far harsher than a real game: 198 runs out of 200 ended in damaged memory. With the
  fix: none out of 200. The counters alone went wrong in 238 runs out of 2000; with the fix, none.
  The fix is only applied to our separate copy of the game when it starts. We cannot prove yet that it covers every random crash.
- **Tested in game:** the airlock doors work, and the first two guards with the second face stand where they do in MoT.

- **Airlock doors and guards' faces and wavy glass (tested in game), after a look at MoT:**
  - The four glass doors of the decontamination airlocks stood open and could not be used. In MoT they are closed and can be opened; now ours are too.
  - MoT gives each character an appearance number that we did not copy. Eight soldiers get their second face back, and one scientist his own look.
  - The fixed windows around the airlocks and in the laboratories are wavy in MoT but were perfectly clear here. Both games use the same
    formula, but read its strength from a different setting. MoT's values are now copied for 13 windows.

  ![In Moment of Truth: closed airlock door with wavy windows, from both sides, and a guard with the second face](docs/mot2ag/mot-airlock-doors.jpg)

- **Arms dropping on the short ladders (fixed when climbing up, see above):** with the new heights, the tall ladder is fine both ways and the short ones are fine going
  down. Going up, both arms still dropped for 4 frames near the top. The animations themselves are clean: it happens while the game fades
  from one to the other. Since the two poses already match, our copy of the game now skips this 0.1 second fade.
- **Ladder animation cut short (tested in game, fixed except for the arms, see above):** going up, the player's arm fell back in the middle of a step. The game starts its last
  animation at a fixed distance from the top, so the height of a ladder decides where in a step this happens. Most official ladders we
  could check are sized so that it happens with both hands on a rung; ours were not. All three are now less than one unit taller. Going down, the
  game let go far above the ground. Our copy of the game now keeps climbing down until the feet are close to it.
- **Letting go of a ladder (tested in game):** on the two short ladders, the player seemed to teleport to the ground. Frame by frame, the game
  moves him 7 units back and throws him down, all within 5 frames. The launcher now softens this in our separate copy of the game:
  3 units back, and a normal fall. The original game file is not changed.

  ![Short ladder: hanging, then on the ground six frames later. Right: climbing the third ladder](docs/mot2ag/ladders-compare.jpg)

- **First step towards routines (tested in game, it works: characters now move when they hear a shot):** the game's log said that all 72 characters stood in an "unreachable place". Our level had
  no waypoints, the network of points that tells the AI where it can walk. MoT's own network for this mission is now fully read and
  converted: 1808 points and 7170 links, with nothing invented. The editor loads and exports them without any error. Only 6 of the 72 characters
  are still reported; most of them stand slightly outside the network in MoT too. There are no patrols yet; that comes next.

  ![MoT's waypoints (pink) and their links in the level editor](docs/mot2ag/waypoints-editor.jpg)

- **The mirror that did not break (fixed, tested in game):** the solid part of its frame sat slightly in front of the glass, so the bullet could
  hit the frame first. That invisible surface is now behind the glass.

- **Inner ladder, second try (tested in game, the player is no longer stuck):** the invisible wall below did not help. The real cause: when the player lets go of a ladder,
  Alekhine's Gun moves him 7 units backwards. Here the railing is only 8 units behind him, so he ended up inside it and could not move.
  The invisible shape of the railing now has a small recess in front of the ladder, and he hangs slightly closer to the rungs. The
  railing looks the same.

  ![On the ladder, stuck inside the railing after letting go, and a laboratory window shattering](docs/mot2ag/ladder-stuck.jpg)

- **Laboratory windows: tested in game, they break too.**

- **Tested in game: windows break.** The office window, the airlock window and the glass doors of the airlock all shatter when shot, and the
  guards nearby shoot back. Small flaw: one of the shower mirrors took two bullets without breaking, then broke after reloading the save.

  ![Glass shattering: office, airlock window, airlock door](docs/mot2ag/glass-breaking.jpg)

- **Random crash (a known problem of the original game):** the game closed without any message in the big hall, after reloading a save four
  times. Alekhine's Gun itself is known for random crashes: PCGamingWiki lists them as unresolved, with the checkpoint system and the
  sound engine (XAudio2) as suspects. We will try to fix this along the way. First clues: Windows recorded four crashes, each in a
  different place (sound, display, interface). Memory does not seem to be to blame: it stays around 850 MB, even after several reloads,
  although our separate copy of the game may now use 4 GB instead of 2. The launcher now records the exact path to a crash. The
  original game file is not changed.

![Soldier outfit, green walls and platform, climbing the ladder, stuck behind the railing](docs/mot2ag/ladder-tour.jpg)

- **Tested in game, and it works:** the player starts as a scientist, a soldier's uniform now shows MoT's clothes, and the upper walls of the
  big hall are pale green like in MoT. The two ladders of the cyclotron platform can be climbed up and down.
- **White screen when changing clothes (fixed, tested in game):** in the brown corridor, the camera rose just above the top of the VisArea,
  which stopped 1.2 units below the real ceiling. Outside every area the game only draws the background colour, which was almost white.
  The area now goes above the ceiling, and the background colour is black.
- **Stuck at the bottom of the inner ladder (first try, did not work):** the player landed on the wrong side of the railing (last picture).
  An invisible wall now stands behind the railing there.
- Known limit: Alekhine's Gun makes the player let go of a ladder near the bottom, and its own ladders are all at least 28.7 units high.
  These two are only 23.2 high, so the player lets go right after stepping down from the platform and drops the last part.
- The control room window does not break when shot: that is normal, it cannot be broken in MoT either.
- The third ladder works too, both ways.

## 2026-12-31: lightmaps

- The 13 extra doors and the open airlock doors are tested and work.
- MoT's lightmap list is now fully read: the 105 entries are 54 lightmaps and 51 small companion textures.
- The converter works out, point by point, how much light MoT puts on a wall, takes away what our lamps already give there, and stores
  the rest as the grey map Alekhine's Gun expects. The room models carried over from MoT already have the second set of texture
  coordinates this needs.
- First try on a single place, the brown upper corridor around the stairs. On paper, the average difference with MoT's light there drops from
  0.13 to 0.03 for the first half and from 0.13 to 0.05 for the second (0 is identical, 1 is black against white).
- First file: the editor froze while loading it. Every object with a lightmap needs one more number after the lightmap's name, and ours
  did not have it. Fixed in a second file, which loads and exports normally.
- **Tested in game, and it works:** the shadow of the stair railing falls on the wall, door frames have their soft shadow and the corners
  get dark away from the lamps, like in MoT.
- Known limit: a grey map can only darken. Rooms where MoT is brighter than our ambient light (grey corridors, stairs) will need
  a brighter ambient as well.
- All 49 room pieces of the level are now converted. MoT's map says exactly which lightmap belongs to which room, so nothing is guessed.
- First tour with all of them: wrong shadows everywhere. Every room was showing the brown corridor's lightmap, because the editor keeps
  its old packed images unless a lightmap is marked as "not packed yet". Ours are now always marked that way.
- **Second tour: the soft shadows are in the right place in the whole level**, stairs, offices, laboratories and the big hall included.
- Still darker than MoT in several places (blue corridors, laboratories, some stairs). That is next.
- **Brighter version, tested and kept:** the ambient light of each area is raised (up to 1.6 times) and the lightmaps are recalculated to
  match. On paper the average difference with MoT goes from about 0.13 to 0.05. In game, the blue corridors, stairs and
  airlocks are now very close to MoT, and the character does not look too bright. The big hall is still a little darker: it was raised
  less on purpose, until the cyclotron gets its own lightmaps.
- The four parts of the cyclotron and one last object now have their lightmaps too: all 54 images from MoT are in use, and the big hall is
  raised to MoT's light like the other rooms. Tested since.
- **Sounds (tested):** MoT's 129 sounds are placed: machines, steam, dripping water, phones, loudspeaker music, and the room tone of
  each area. Both games use the same sound settings; only the distances had to be converted from game units to metres. Twelve
  laboratory areas also had the wrong room tone number and are fixed.
- **Music, tested in game:** the level now plays MoT's own three tracks for this mission (calm, suspicion, alert) at the same volume, instead
  of a track from Alekhine's Gun. Only the calm one can be heard for now: the other two need guards.
- **Characters, tested in game:** MoT's 72 characters are placed: 33 soldiers, 26 scientists, 8 women and 5 officers, each at the same spot,
  facing the same way and with the same internal name as in MoT. No routine yet, on purpose: they stand (or sit) in place. Both games
  describe characters almost the same way. The first file had no weapons ("EquipmentPack not found"): each level has
  to define its own weapon sets. Fixed; Alekhine's Gun has no Garand or M1 Carbine, so all soldiers carry a Thompson.

  ![MoT's characters in Alekhine's Gun](docs/mot2ag/characters-ingame.jpg)

- **MoT's own character models, tested in game, they work:** the two games use different skeletons, so a script lines up each MoT body with
  Alekhine's skeleton and passes the bone weights over, fingers included. Soldier, officer, scientist (5 variants) and woman are done.
  They are used through a separate launcher: the original game files are not changed.

  ![MoT's characters on Alekhine's Gun skeleton, preview drawn by the converter](docs/mot2ag/characters-mot.jpg)

- **Pale green light in the big hall (tested in game):** MoT's baked light is slightly green there, and Alekhine's Gun only reads grey shadow
  maps. Measured on both videos, our walls had about 8% too much red. The three wall and ceiling textures used only in that hall now
  carry the tint, so characters and objects keep their own colours.

- **The player's disguises (soldier tested in game):** when the player takes a uniform, he now wears MoT's clothes (soldier, officer, scientist)
  instead of the ones from Alekhine's Gun. His head, eyes and facial expressions are still those of Alekhine's Gun: only the clothes
  change.

  The player also starts the level dressed as a scientist, like in MoT (tested in game). Guards do not recognise this disguise yet: that
  comes with the zones and routines.

  ![Soldier, officer and scientist outfits for the player, preview drawn by the converter](docs/mot2ag/player-outfits.jpg)

- **Reflections, glass, mirrors and ladders (tested):**
  - First tour: the level exports and runs, but the mirrors were still grey and no reflection could be seen. MoT's reflection images are very
    dark, and the mirror's own grey picture covered them. Floors and mirrors now reflect much more, and mirrors have an almost black
    background. Breaking glass and climbing ladders have not been tried yet.
  - Second tour: **the mirrors now reflect the room** (the shower pipes can be seen), but too dark and too green. Their images are now
    brighter, less green and smoother (tested).

    ![Showers in game: first try, then with reflections](docs/mot2ag/mirrors.jpg)

  - There is no mission briefing yet, so the level now gives the player a pistol at the start, the same way the official levels do.
  - **Tested in game: the pistol is there and the mirrors break when shot.** Taking a soldier's uniform works too (with the
    uniform of Alekhine's Gun at that point). Laboratory windows and ladders were tested later.

    ![Two broken mirrors, one intact, and the player in a soldier's uniform](docs/mot2ag/mirrors-broken.jpg)
  - MoT's 25 room reflection images are placed and linked to the same 53 objects as in MoT. Alekhine's Gun computes reflections
    in a different way and MoT's default strength was not found, so the strength is a first guess that may need adjusting.
  - 60 panes of glass are marked as breakable, the way Alekhine's Gun marks its own.
  - The 9 mirrors and one-way windows were plain grey. Alekhine's Gun no longer has MoT's real mirrors, so they now show a fixed image
    of the room: characters will not be seen in them.
  - The 3 ladders of the cyclotron use Alekhine's Gun's own ladder object.
  - The 2 glasses and 2 plates are there as scenery only: they cannot be picked up and thrown like in MoT.
- **Necks (fixed, tested in game):** some necks were too long and twisted badly. Head and neck now keep MoT's own length, and the neck bends
  like the ones of Alekhine's Gun.

  ![Left: before, in game. Right: after, preview in the game's own poses](docs/mot2ag/necks.jpg)

- **Seated characters (fixed, tested in game):** one scientist sat inside the back of his armchair, because the two games do not draw the
  seated body at the same distance. The hips are now placed exactly where MoT has them, and two scientists who should read sitting down now do.

  ![In game: the scientist in his armchair, an officer and two soldiers](docs/mot2ag/necks-seat-ingame.jpg)

- **Table lamps (tested):** the bulb sits inside the lampshade and did not light its outer side. The level now uses its own copy of the
  lamp, whose shade lets the light through.
- Checked against MoT: all 214 models used by the level have exactly the same shape as in the original game.
- **Steam:** MoT's 15 steam jets are added, 11 of them in the two decontamination airlocks. Both games use the same smoke
  texture, but the editor refused MoT's effect files: their format is one version older. They are now converted.
  **Tested in game: the steam works.**
- **Falling through the floor:** on the metal walkway around the cyclotron, right after the stairs, the player falls through the grating
  every time. First repair, based on a real flaw in MoT's model (three corners of the invisible floor sit as low as its underside):
  not enough, still falling at the same spot. Looking at it from above, the stair landing and the walkway are two separate plates with
  a thin slit between them, and a 15 cm hole in the corner against the railing. The whole joint is now covered: still falling.
- **The real cause of the fall:** it was never a hole. The big hall is split into eight VisAreas, and the walkway crosses from one to the
  next. Objects that do this need a flag called "IntersectPortal"; without it, the game forgets the walkway under the player's feet as
  soon as he enters the next area. MoT stores the same flag, on the same bit, on 56 objects: the 34 doors, which already had it, and 22
  others, including the four parts of the cyclotron. All of them have it now.
  **Tested in game: a full lap of the walkway without falling.** The script copies this flag for every future level.

![In each pair, Moment of Truth on the left and Alekhine's Gun with its lightmaps on the right](docs/mot2ag/lightmaps-all-rooms.jpg)

![Left: Moment of Truth. Middle: first lightmaps. Right: brighter version](docs/mot2ag/lights-before-after.jpg)

![The first room with lightmaps: Moment of Truth on the left, Alekhine's Gun on the right](docs/mot2ag/lightmaps-corridor-ingame.jpg)

![A full lap of the cyclotron walkway](docs/mot2ag/walkway-ok.jpg)

![Steam in the decontamination airlock](docs/mot2ag/steam.jpg)

![Falling through the walkway](docs/mot2ag/walkway-fall.jpg)

![The brown corridor's lightmaps: Moment of Truth on the left, converted for Alekhine's Gun on the right](docs/mot2ag/lightmap-corridor.jpg)

## 2026-12-30: VisAreas, lights and doors

- Goal from here on: the complete level first. Walking around freely, opening and closing every door, with the right
  lights and tints. Guards and the mission itself come after.
- Halving the lights helped, but the first room is still wrong: MoT's walls are a warm cream, ours are grey with a white spot.
- Measured on the screenshots: far from the lamp, the tint of the MoT wall is exactly the ambient color of its VisArea
  (145, 138, 107). Without VisAreas, the whole level had the same neutral grey.
- MoT's 48 VisAreas and 62 portals are now written into the level file, with their ambient colors and their visibility lists.
  The writer was checked against the official levels: 131 areas and 159 portals come out byte for byte identical.
- First try: every area and portal shows up in the right place in the editor, but the export complained about "not planar" and
  degenerate faces. MoT's areas contain doubled and aligned points, which the editor refuses when it rebuilds them. They are now cleaned up;
  the cleaned version exports without any message.
- In game, the VisAreas work: with MoT's own ambient colour the walls are cream and green like the original, even far from the lamps,
  and the room behind the open door is drawn correctly.
- Still different: the lamps make a small white ball instead of a wide glow. Two reasons: light fades faster in Alekhine's Gun, and its
  HDR bloom adds a halo to everything brighter than white. First attempt: range x1.25, intensity x1.5. Much worse,
  the halo covers half the wall. Next attempt goes the other way: range x1.4, intensity x0.6, to stay just below the bloom threshold.
- That one works: no more white ball, the light spreads softly and the EXIT sign is readable again. The walls near the lamps stay less
  bright than in MoT, and the bulbs still look switched off (light flares are next).
- **Light flares:** the 120 flares of the mission are now converted (position, colour, transparency and size). The bulbs look switched on.
- **HDR:** the real obstacle was Alekhine's Gun's HDR bloom. Official levels change some display settings from their own script, so ours now
  turns HDR off the same way (`System:SetVar( "r_hdri", false )`). Light now stops at white like in MoT, and the lamps can be strong again.
  This is by far the closest result so far: same glow on the wall, readable EXIT sign, lit bulbs.
- The side walls were still a bit too white in that test (range x1.2, intensity x2.1). Measured on the screenshots, the best match is MoT's
  original range with intensity x1.8. Tested on the stairs and the EXIT door: the glow has the right size and the walls are no longer burnt. This setting is kept.
- Remaining difference there: the upper half of the stairs is neutral grey in MoT but still yellowish here.
- First full tour of the level on video: corridors, offices, laboratory, decontamination room, showers, checkered basement and boiler room
  each have their own tint, and the rooms seen through the doors are drawn correctly.
- Compared room by room with the same tour in MoT. The tints are right, but MoT is brighter away from the lamps (offices, small laboratory,
  decontamination and boiler rooms), its lampshades glow, and it has soft shadows on the walls (behind the shower heads, for example).
- Bug found on the video: some bulbs go dark for a moment when the camera moves, while the walls stay lit. It is the light flare: the game
  traces a ray from the flare to the camera and hides the flare when something is in the way, probably the bulb model itself.
  Each flare has a flag to skip that test. It is now set on all 120. Tested on a second full tour: the bulbs stay lit.
- **Doors:** the 34 real doors now open and close, each linked to its portal, with MoT's 90 degree angle and automatic closing and the door
  sounds of Alekhine's Gun. Tested on a full tour: they work, including looking through the keyhole and picking a lock, and rooms that were
  out of reach can be visited (toilets, changing room, tiled laboratories).
- 13 more doors were missing (toilet cubicles, a wooden door in the basement, safes, metal doors): they open inside a single area, without a
  portal, so the first version had skipped them. They now open too. The four glass doors of the two airlocks are placed open: in MoT a guard
  walks through them and they never close by themselves.
- **Lightmaps (started):** MoT's lightmaps can now be extracted. They hold the baked light and soft shadows of each room, in colour.
  Alekhine's Gun only reads grey shadows and multiplies them by the ambient colour of the area, so they need to be converted.
- Comparing with fresh MoT screenshots: its soft shadows (behind bookcases, under pipes, above the bulbs) come from 105 precomputed
  lightmaps stored in the map. Porting them is probably the real way to get the same look.
- Also added: a small launcher for testing, which starts the game straight in a given level.

![EXIT door: Moment of Truth, then Alekhine's Gun](docs/mot2ag/exit-now.jpg)

![VisAreas (orange) and portals (green and purple) from MoT in the editor](docs/mot2ag/visareas-editor.jpg)

![Left: Moment of Truth. Right: Alekhine's Gun with the VisAreas](docs/mot2ag/visareas-ingame.jpg)

![Working doors, lock picking and new rooms](docs/mot2ag/doors.jpg)

![The bulbs now stay lit while the camera moves](docs/mot2ag/bulbs-fixed.jpg)

![Room by room: Moment of Truth on the left, Alekhine's Gun on the right](docs/mot2ag/room-by-room.jpg)

![The tour in Alekhine's Gun](docs/mot2ag/tour-video.jpg)

![Some of the lightmaps extracted from Moment of Truth](docs/mot2ag/mot-lightmaps.jpg)

![Left: Moment of Truth. Right: Alekhine's Gun, final lamp setting](docs/mot2ag/lamps-final.jpg)

![Left: Moment of Truth. Right: Alekhine's Gun with HDR off, strong lamps and light flares](docs/mot2ag/lamps-hdr-off.jpg)

![Left: Moment of Truth. Right: Alekhine's Gun with wide, soft lamps](docs/mot2ag/lamps-soft.jpg)

![Failed attempt: stronger lamps, huge halo](docs/mot2ag/lamps-too-strong.jpg)

![The target: lighting in Moment of Truth](docs/mot2ag/mot-lighting-reference.jpg)

![The starting stairs](docs/mot2ag/stairs-now.jpg)

![The machine room, before and after halving the lights](docs/mot2ag/machine-room-now.jpg)

![The upper corridor and the office](docs/mot2ag/corridor-office-now.jpg)

## 2026-12-30: lights too bright

- The normal map fix works: walls are now lit evenly on both sides of each light, and the grain of the plaster shows up.
- White walls next to a light are still burnt out; the EXIT sign disappears in the glow.
- Cause, found by comparing the shaders of the two games: MoT caps the light a wall can receive, Alekhine's Gun does not.
  On top of that, 96 of the 101 lights had MoT's "Brightness2x" option on. It is now off, which halves those lights.
- The general ambient color is the same in both maps (0.6). MoT also has one per VisArea; those are not ported yet.

![EXIT door: MoT, wrong normal maps, normal maps fixed](docs/mot2ag/exit-lights.jpg)

![The machine room of Project Y in Alekhine's Gun](docs/mot2ag/machine-room.jpg)

![The office upstairs](docs/mot2ag/office-projecty.jpg)

![The upper corridor, normal maps fixed](docs/mot2ag/lights-corridor-fixed.jpg)

## 2026-12-30: half-lit walls, and MoT2AG 2.1

- The 101 lights work in the game, but near each light one half of the wall was burnt white and the other half grey.
- Cause: the two games store normal maps differently. MoT keeps X in the red channel of a plain BMP. Alekhine's Gun
  reads X from the alpha channel of a DXT5 texture, which a plain BMP does not have, so every surface leaned to one side.
- Checked on a suitcase texture that exists in both games: X in alpha, Y in green, same direction.
- **MoT2AG 2.1** converts normal maps along with the models. The 92 already copied for Project Y have been converted too.

![EXIT door: MoT, then Alekhine's Gun with the wrong normal maps](docs/mot2ag/lights-normal-maps-wrong.jpg)

![The upper corridor with its original lights, before the fix](docs/mot2ag/lights-corridor.jpg)

## 2026-12-30: Project Y, the 101 original lights

![Project Y with its original lights in the level editor](docs/mot2ag/projecty-lights-editor.jpg)

- Position, color, range and brightness of all 101 lights are read from the MoT map.
- Creating them with an editor script crashed the editor. One cause was found: `create("light")` builds an
  incomplete light. Fixing that in a copy of the editor was not enough.
- What works: writing the lights straight into the level file (`.slp`). The format was checked on 570 lights from
  the official level sources, which are read and written back identically.
- The level opens in the editor with every light in its place, and exports.
- Known limit: three large rooms are touched by more than 10 lights, the editor's maximum per object. VisAreas should help.

## 2026-12-30: Project Y, sunlight and doors

- White walls and ceilings: the sun was shining indoors, because the level has no VisAreas yet. Sunlight is now
  turned off on all 1260 objects. The result is flat and grey, as expected without lights.
- 18 decorative doors, such as EXIT, had been opened by mistake. They are closed again, as in MoT.
- The 34 real doors stay open for now. They are moved aside by 20 cm, because the player got stuck on them.

![The starting stairs: MoT, first try, sun off](docs/mot2ag/stairs-comparison.jpg)

![The EXIT door: MoT, first try, sun off](docs/mot2ag/exit-comparison.jpg)

![The upper corridor with the sun off](docs/mot2ag/projecty-corridor.jpg)

## 2026-12-30: Project Y, a whole mission map

- Project Y was picked as the first mission: all indoors, no terrain, no vehicles.
- 214 models converted, 1260 objects placed by a generated script at their original position and rotation.
- **The map can be walked through in Alekhine's Gun**, with solid floors and walls.

![The whole map in the editor](docs/mot2ag/projecty-editor.jpg)

![First visit in the game](docs/mot2ag/projecty-first-visit.jpg)

## 2026-12-30: MoT2AG, the converter

- **1.0 / 1.1**: command-line converter. Confusing when started with a double click: it closed at once.
- **2.0**: a real Windows program. Pick a source and a destination, click, read the log.
- **2.0.1**: interface in English, log display fixed.
- Converts models (`.smf` version 201 or 202 to 203), copies the textures they use, and can add a simple collision box to
  furniture that has none. Files already in the destination are kept by default.
- Conversion checked on all 3874 models of MoT and all 2403 of the first Death to Spies: no errors.

![MoT2AG 2.0 after converting 290 pieces of furniture](docs/mot2ag/mot2ag-window.jpg)

## 2026-12-30: first test, an office and a billiard table

- The editor opens MoT models as they are, but **the game refuses them**: it only accepts version 203.
- The two versions are almost identical: 203 adds an alignment field to two blocks of data.
- First room rebuilt and visited in the game: an office from a MoT cutscene, plus a billiard table.

![The office in the editor](docs/mot2ag/office-editor.jpg)

![The billiard table in Alekhine's Gun](docs/mot2ag/office-in-game.jpg)

## Still to do

- Play the mission without cheats.
- German, Italian, Spanish, Portuguese and Russian texts: proofreading, if volunteers come forward.
- A menu in the game to load the ported missions, and the briefing with the choice of weapons.
- The other missions of Moment of Truth.
- Drivable vehicles do not exist in Alekhine's Gun, so missions that need them would have to be reworked.
