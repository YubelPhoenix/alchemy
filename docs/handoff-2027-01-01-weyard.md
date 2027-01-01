# Handoff, 1 January 2027: Weyard, until Tuesday 5 January

The author played from Vale to Mercury Lighthouse and stopped. His list has 41 defects (`docs/weyard-prerelease-emergency-audit.md`).
His point: the checking tools were used on Nereth and not on Weyard. That was true. Of 65 watched scenes, 64 were in Nereth.

**Read `docs/author-notes-vale-to-mia.md` first.** It is the author's own notes, in his words, and it decides over the audit's short titles. Check every item there against the source now, and write next to each one which part is done and which part is missing.

The full checklist for every area is `docs/tuesday-5-january.md`. Fill in **open**, **changed** or **seen** there as you go.

Feature freeze. No new scenes, places, enemies or story. Only repairs.

## What was done today
- **The scene watcher can now play Weyard's own scenes.** A loaded game keeps the party where it was saved (`FLAG_KEEP_PARTY_POSITION`), and Weyard's scenes skip themselves when that flag is on. A spec with `"fresh": true` comes in by the entrance, as in play. The first person in `party` is now the leader.
- Ten Weyard scenes were added to `tools/ashfall_devkit/watch/scenes.json` (names start with `weyard-`).
- Nythera's pool and river: the square corners are round now (`map_factory/nythera_shore.py`). Walking is unchanged.
- Mercury Lighthouse roof: Garet and Saturos no longer stand on the same spot when Mia stops the fight.
- `watch/mappicture.py NAME` draws a whole map.

## Watched in the game today
"Clean" means the tool found nothing. Not every scene was also read by eye.
- Clean: Mia's road scenes (WorldMap 81 to 86), Ash Jenna in Bilibin Cave (1 and 4), Tret after the fight (19).
- Ran, but the event itself probably did not play, so these are **not** verified: Ash Jenna in Vale (18), Barricade (3), Fuchin (5), Hammet's caravan (WorldMap 64).
- Not used by the story any more, so do not spend time on them: Imil entrances 20 to 22, Aerie entrances 20 to 22.
- Nobody has played the whole route from Vale to Mercury since the repairs. Nothing on the list is accepted until the author says so.

## The work queue, until Tuesday 5 January
There is no daily limit. Work down the blocks in order and go straight on to the next. Push after each finished block, with a short report. The feature freeze still holds: more time means deeper checking, not more content.

**Several threads at once.** Give each thread one lane and its own branch from `claude/r664`. Merge one lane at a time and run every check after each merge. Only one thread at a time may change `messages`, `effective_catalogue.json` or the event table.
- Lane A, maps: blocks 1 and 6
- Lane B, lines: blocks 2, 3 and 7
- Lane C, events: blocks 3, 4 and 8
- Lane D, game data: blocks 5 and 9

**First, for every thread: try to get the game running.** Build it, build the emulator host from the devkit, and play one scene from `scenes.json`. If that works, do jobs 6 to 10 too, and check every change in the game. If it does not, write down the exact error in `docs/weyard-run-the-game.md`, with what was tried.

**Block 1: Nythera and the Waystation.** Jobs 1 to 4 below. Before and after pictures of every map that changes.

**Block 2: every line from Vale to Mercury Lighthouse.** Job 5, then the same reading for the other places on that road: Vale, Sol Sanctum, Vault, Alderwatch, Nythera, Goma, Bilibin, the Barricade, Kolima, Tret, Bilibin Cave, Imil and the lighthouse.
- Look for: more than three lines on a page, sayings and riddles, chopped two-word sentences, odd gaps, a name used before the person is met, and someone knowing what they could not know.
- Change wording only. Write the old and new line side by side in `docs/weyard-lines-vale-to-mercury.md` so the author can read them.

**Block 3: every line and event from Mercury Lighthouse to Venus Lighthouse.** Places are in job 9.
- Read the lines the same way, in `docs/weyard-lines-mercury-to-venus.md`.
- For each event added for Ashfall, write one row in `docs/weyard-event-table.md`: place, what starts it, the flags it needs, the flags it sets, who is on screen, where each one stands, and who speaks.
- From that table, look for these faults, which are what the author kept finding:
  - a speaker who is not on screen, or is parked at (8, 8)
  - two people placed on the same spot or closer than 16 pixels
  - a speaker or listener facing the wrong way
  - someone walking through another person, a wall or a well
  - an event that can start twice, too early, or after its reason is gone
  - an event that never gives control back, or that leaves a person behind afterwards
  - a fight with no place set for losing
  - night colours inside a cave, house or lighthouse, or daylight in a night scene
- Fix what is certain from the source. List what needs a look in the game.

**Block 4: get the next round of playing ready.**
- Write a scene spec for every event in the table, in the style of `tools/ashfall_devkit/watch/scenes.json`, with `"fresh": true` and the right entrance, party and flags. Put them in `tools/ashfall_devkit/watch/scenes_weyard_todo.json`, not in `scenes.json`, until each one has been seen to play. This saves the most time on Tuesday.
- List all source that the story no longer uses, such as Imil entrances 20 to 22 and Aerie entrances 20 to 22. Do not delete it.
- Update the status list in `docs/weyard-prerelease-emergency-audit.md` with three words only: **seen in the game**, **changed, not seen**, **open**.

**Block 5: game data.**
- Check every shop, inn, chest and door from Vale to Lalivero against the original game: right goods, right prices, right exit, nothing that cannot be reached.
- Compare Garet and Ivan's damage with the original's numbers from level 1 to 15 (#33 and #34) and write the table down.
- Every fight added in Weyard: enemy level, HP, damage and reward next to the original fights around it. List the ones that stand out. Do not change numbers without a reason written beside them.
- Every boss added in Weyard: does it use all its moves, and can one person be left alone against four?
- Djinn, summons and key items: nothing can be missed for good because of an Ashfall event, and nothing can be taken twice.

**Block 6: every Weyard map that Ashfall changed or added.**
- Draw each one with `tools/ashfall_devkit/watch/mappicture.py` and put it next to the original map.
- Look for: square shores and roads, cut treetops, seams, water under walls, doors that lead nowhere, floor that cannot be walked, walls that can, and things drawn above people that should be below.
- Keep the pictures and findings in `docs/weyard-map-review.md`. Fix only what is clearly wrong.

**Block 7: who knows what, in story order.**
- One list from Vale to the Nereth gate: when each person is met, when each secret comes out, and who was there.
- Check every line against it. Jezera, Kegare, Heart, Aja, Ash Jenna, Sarah and Alex matter most.
- Check that townspeople's lines change after the big events, and that nobody speaks of something that has not happened.
- Garet, Ivan and Mia should have about equal lines. Count them. Report a gap, do not fill it with new scenes.

**Block 8: break the order.**
- For each Ashfall event, work out what happens if the player leaves halfway, comes back later, loses the fight, saves and loads in the middle, or does the next place first.
- Look for a flag that is set but never read, read but never set, or used for two different things.
- Check that a save from before today still works: no flag, item or map number may have moved.

**Block 9: tests, so that this does not happen again.**
- Write a test for every fault type in block 3 that can be found from the source, and run it on all of Weyard and Nereth.
- Each test must be shown to fail on a real old fault before it counts.
- Go through the old failing tests. Sort them into real faults, out-of-date tests and tests nobody needs. Fix the real faults. Do not delete a test to make the list shorter.

**Block 10: read the lines in Nereth** the same way as Weyard. Wording only, and nothing for Heart, ??? or the Wraith without asking the author.

**When the queue is done, start at block 2 again as a second reader** and look for what the first reading missed. Do not invent new work.

**Do not:** add scenes, places, enemies, items or music, redraw maps that are not on the list, rebalance Nereth, make a release, or call anything finished that was not seen in the game.

## To do, in this order
1. **Nythera facility, #20.** The side pools in the Spillway run straight into the outer wall with no rim. Draw a stone rim. Do not touch the puzzle, heights or walking.
2. **Nythera, #14 and #18.** Find what is drawn above Isaac and the trees in the wrong layer. Walk every tree with the game running.
3. **Nythera meeting house, #16.** The carpet runs under benches and out through the front. It needs a carpet that stops, walls with a top, and a door that reads as a door.
4. **Northern Waystation, #39.** Loose fence pieces outside. The inn is too small outside for its inside.
5. **Kolima, #30.** Read every line and box. Plain words, three lines a page at most. Read `docs/story-rules.md` first.
6. **Vault house, LogRoomsA entrance 17.** With the fight won (`"result": 1`) the watcher saw two pairs of people on the same spot (9 and 14, 16 and 18), boxes over the speakers, and no control back after 240 seconds. The author fought them and played on normally, so it is not a hang. Check the positions and boxes, and the lines.
7. **Aerie entrances 23 to 27.** Persons 3 and 24 end on the same spot. Check whether this shows on screen.
8. **Play the repaired items, Vale to Mercury, in story order.** Items 1 to 13, 15, 17, 19, 21, 23 to 29 and 31 to 38, 40 and 41. For each one write what was seen, with a picture. "Changed in the source" is not "checked".
9. **Then the rest of Weyard with the same method:** Fuchin, Mogall, Xian, Altin, Lamakan, Kalay and docks, the ship, Tolbi, Altmiller, Lunpa, Suhalla and the gate, Lalivero, Babi Lighthouse, Venus Lighthouse. Add every scene that works to `scenes.json`.
10. Only then run the Nereth checks again, to see that nothing broke.

If the game cannot be run where you work, do 1 to 5, mark them "needs a look in the game", and leave 6 to 10. Do not mark them done.

## How to run the checks
1. Build the game. Set `ASHFALL_ELF` to the build's `symbols.elf`, and `ASHFALL_MGBA_HOST` to the emulator host built from the devkit.
2. One scene: `python3 tools/ashfall_devkit/watch/scenewatch.py run NAME --out DIR`. Look at the sheet it writes. A scene that never started also reports "nothing wrong", so always look.
3. Everything: `python3 tools/ashfall_devkit/watch/checkall.py`.
4. Before every push:
   - `python3 tools/dark_story/verify_effective_catalogue.py`
   - `python3 tools/dark_story/check_story_contract.py`
   - `python3 tools/qa/test_weyard_live_routes.py`
   - `python3 tools/qa/test_alderwatch_emergency_collision.py`
   - `python3 tools/qa/test_northern_waystation_collision.py`
   - `python3 tools/qa/test_nythera_emergency_collision.py`
5. A changed map needs `python3 tools/qa/collision/approve.py SCENE --review "reason"`.
6. Push to `claude/r664`, run `build-ashfall.yml`, and move `main` only when it passes.

## Rules that are easy to break
- Never commit a ROM, save or game file.
- Wording may be cleaned up. Established scenes may not be rewritten.
- Changed lines must be recorded in `tools/dark_story/effective_catalogue.json`.
- Art that a script draws must be changed in the script, or the official build undoes it.
- Only real game art in places. Never the inn with the hole in its roof, and never Jenna's ruined home.
- Nobody stands outside walls, off screen, or with their back to the one speaking.
- Nereth has one great pale moon, purple water, and no sunlight except on the sun side.
- Heart's portrait is black on purpose.
- Tell the author at every push to `main`: a short list, real pictures, and what was not checked.
