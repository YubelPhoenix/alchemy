# What the story must not slip on

The author, 29 December 2026: "Ok we need to make sure we don't slip up", about what Golden Sun got wrong as a story. Read before writing any line; every new scene is held to these before the author sees it.

1. **Isaac wants something.** In every scene he is in, he decides, asks or refuses. Never only listens.
2. **A loss stays lost.** Nobody who died comes back, and no loss is explained away later. (Who is lost: the author's word first.)
3. **Doubt starts early.** In every land, before Namaris, the player hears one honest reason to take the kind woman's offer, and sees one thing it cost. She is not named and not seen.
4. **Somebody is always a step ahead, but the party changes something every time.** No land ends as "they had already left".
5. **Nobody goes quiet.** Garet, Ivan and Mia each have about the same share, and each land gives one of them something of their own at stake.
6. **Say it once.** No line repeats what the player has just seen or heard. If a line can go and the scene still makes sense, it goes. Leave the strongest thing unsaid.
7. **Somebody to hate, early.** At least one of them has no excuse, and is on screen long before the end.
8. **Every person met has a before and an after.** Whoever is helped, failed or left is seen again.

Before a land is called finished, go through it with this list and write down, for each rule, the scene that keeps it, or what is missing.

**The tools come first, every time** (the author, 30 December 2026: "the tools are mandaotry at all times going forward"; the same night the scene watcher found a room that locked the party in after a scene that had been played by hand and passed as fine). No scene is called done until `scenewatch.py` has played it and found nothing: its entry in `tools/ashfall_devkit/watch/scenes.json` is written together with the scene, for before and after a fight (`"result": 1`) and for each way it can go. No place is called done without `approve.py`, `offmap.py` and `leaveearly.py`. Before a build is asked for, `checkall.py`.

**Plain voice, every time** (the author, again 29 December 2026: "Remember plain voice"). Before he sees a line, say it out loud as a tired person would. If it sounds like a saying, a riddle or the end of a trailer, write what the person means instead. Out: "She was a door. Now it's shut." In: "She had orders."

**No place is done until something lives in it** (the author, 30 December 2026: "You need to make sure your adding enemies to dungeons and world map areas before you complete them"; the same day: "I have to stress they need movesets", and "golden does different setup with enemies too"). A dungeon or a stretch of open ground is finished only with its own encounters: at least one kind found nowhere else, made from the game's own art, with moves of its own and not only an attack; six to eight mixed groups, as the original's areas have, so that no two fights in a row are the same; and a lower rate where there is a puzzle. A fight never undoes a puzzle or puts a hunter on top of the party. A place that is meant to be quiet says why, in one sentence, in `watch/encounters.json`; `watch/encounters.py` fails on any that has neither.
