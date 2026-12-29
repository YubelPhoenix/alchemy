# Where we stopped: Friday 25 December 2026. Next: Tuesday 29 December

The author stopped all building until the audit is finished.

1. **Rest of the audit**
   - The original towns and dungeons Ashfall added to: `watchall.py <place> --at early|late` on each, and look at the sheets. By hand: Vault, both Lamakan pieces, the ground floor of Venus Lighthouse.
   - Lines nobody has heard: `watchall.py unheard DIR DIR`. Those scenes need their own flags set, then watching.
   - Walk through real doors between places and listen for the song.
   - The text boxes flagged at the Waystation (talk 12), Port Veylan (talk 10) and Alderwatch (talk 8): only from some sides.
   - `watch/checkall.py` once, with `watchall.py` and `offmap.py` added to it.
2. **Then** the Undertow Cisterns, the rest of the Drowned Reach, Namaris and the Obsidian Expanse, balance (the Wraith's battle in the Rift looked too hard), and a full playthrough.
   - Done 29 December 2026 (she matches the party: level 8 at most, beside Vault): **Jezera at Nythera was too strong for an early party** (the author, 29 December 2026). Measure her at the level players really arrive with, bring her down, keep all her moves, tell him the numbers before and after.
   - In the Crucible since 29 December 2026 (`battle/added_effects.c`, branch boss-arena; seen in fights, both sides); still to bring to the campaign, with the abilities' numbers checked: **four new battle effects, both sides can have them** (from tSword_ on Reddit, 27 December 2026; the author: "Yes", 29 December), in the Crucible first, then the campaign: **Wither** (healing on you halved, 3 turns, Restore cures it), **Brittle** (after a Mercury hit freezes somebody the next weapon blow does more), **Kindled** (burning that grows each turn until Mercury puts it out), **Bond** (two party members share damage for some turns). No "healing does nothing" for ordinary enemies; one boss may, for a turn, with a warning. They are to work with Djinn and classes, and no more than these four.
   - Aja's Swift Strike took 708 from Ivan and 677 of Isaac's 696 in one blow in the Crucible (29 December 2026): mended there (Blow_Lucky, added_effects.c), to come with the effects. Aja's sprite is finished: touch it only when the author asks.
   - **Nereth first again** (the author, 29 December 2026, 11:18: "I'll play the game. Nereth needs completing"). The Sealed Infirmary, Linna, Melinoe, Alecto and the coast (worldforge/reach_shore.py) are done (29 December). High-Roost is built too. Order from here: Reedhaven, the Cascade Grotto, Maelis's battle; then Namaris. Battle work between.
   - **No more four against one** (the author, 29 December 2026; full authority). 22 of our 51 formations are a single enemy. Company: the Cistern Beast, the Gaol Captain, Saltmaw, the Lamp Moth, the Royal Sentinel, the Reefback, the Wyvern. Duels stay duels but act more: Heart, Veyra, Aja, Ash Jenna, Kegare, Jezera, the four of Namaris at their first meetings. Rules and numbers: `docs/battle-rules.md`.
   - After Jezera: **hold every built land against `docs/story-rules.md`** (Hollow Lands, Varethia, Zealandia, the Drowned Reach) and give the author a list of what is missing.

Tools: `ASHFALL_MGBA_HOST` must be built from today's `runner/headless/mgba_host.c` (it has a `light` command).

Also open (25 December, evening):
- The scan of the original's towns (`watchall.py`, early) covered 67 of about 185 places before its time ran out; the late pass never ran (`--out` must be a new folder's name). Run the rest in smaller lots.
- The Wraith is tuned (25 December). Heart in the Suhalla Desert is fair at the level players have there. Aja and Ash Jenna's first fights grow with the party. A player who opens with four summons was tried on those two; still to be tried on the later bosses. Another session's branch claude/r665-bankroom (room in the map bank) started from an older main: bring main into it before it is merged.
- The ending in `nereth-places-and-story.md` waits for the author's yes on the stronger version and on the last scene's lines.
- No demo (the author, 25 December).

Ayre's review (given by the author, 25 December, evening; main d4fce244). Its claims checked in the code:
- Done the same evening: the facility in Nythera waits for the talk with Jezera, and the Cale choice is dropped. Cale is gone from Lalivero once the party is back from Venus Lighthouse, and the healer says so: missable on purpose.
- The Lower Quays, once drained: the boy still speaks of the flood and Mrs. Hale says nothing (`sLowerRoomActors` and `sLowerRoomTriggers` serve both states). Nothing sets FLAG_REACH_DRAINED yet; do it with the dry version.
- Elin and Sarah: the orders asked about are handled in the code read (Sarah comes only after the tower and Cale; Elin's talk differs if Sarah was not met). Still to be played in odd orders.
- `STATUS.md`'s checkpoint is of 21 December: bring the tracker up to date.
Its long lists are a reference, not a second schedule.

**After the boss arena (the author, 26 December): GPT's report on the checking tools.** All of it is about the tools, none of it a proven fault in the game. To do: read its fixes on main and prove each by making the tool fail on purpose.
- Fixed by it, to be proved: a scene with nothing tried passed; faults met through a second door were lost; a timer left running; 70 of 71 things tried passed; a person who vanished counted as spoken to; talks and looks cut short, unreachable exits and floor triggers passed; an empty save folder passed; a walking person taken for Isaac; a town's name taken for speech; half a battle estimate passed (3fa6128d, c8c710b6, 88ceb2f2).
- Last four, fixed in 0a8fb2cf by its title, to be proved: a neighbouring square's event passing for the right one; a door to the wrong place passing; scripted walking taken for control given back; a talk frozen in both runs passing.
- Not looked at yet: 622 collision differences on record, and warnings waived with no reason written down.
- Then run the whole audit again with the mended tools: what passed before may have passed wrongly.

**From the author's play of the boss arena, 26 December 2026 (to do):**
- Done: every woman among the bosses falls with a woman's voice (Nemesis had a man's).
- Weyard's bosses still need eight moves each at their own levels in the campaign; the arena has them already (Nereth's are done).
- Done: a blow that kills outright does nothing to a boss.
- ??? and Heart together act once a round each until one falls; play them again at level 36.
- "Woman in Ash" or "Ash Jenna" in the campaign's battles: the author to say.

**Balance: what players of the boss arena said (26 and 27 December 2026). The author wants the main game balanced by it.**
- The standard is Menardi Atropos and Veyra. Players enjoyed those two most. Measure other bosses against them; leave Atropos as she is.
- Veyra hits right but fell too soon: more HP and Defense, no more Attack.
- ??? posed little threat; Vaelen felt the easiest. Both must be among the hardest.
- Ash Jenna used Annihilation almost every turn: rare, and never two rounds running.
- A Psynergy seal did nothing they could see: a sealed boss must keep to weapon moves.
- Heart: Outer Space is great, Dragon Driver was too tame.
- Corvus should call more Salt-Wardens of different kinds, like Star Magician of The Lost Age.
- Mia's Agility-lowering Psynergy was praised: keep bosses open to it.
- Bosses must use all eight of their moves, and never get stuck guarding.
- The arena's answers are on branch `boss-arena` (`boss_ai.c`, `enemy_ai.c`, `target_exec.c`, `party.c`). Carry over the ideas, not the numbers: the arena is set for levels 30 to 45 and the campaign meets each boss at its own level.

**Decided by the author (27 December 2026)**
- Her name is Ash Jenna, in battles too (not "Woman in Ash"). People may call her Jenna when they speak to her or about her.
- The ending's newer lines are approved (Vaelen's last offer, Garet's promise, the doubt outside the lighthouse, the sunrise scene), and may be reworded where the tension and drama need it.
- The boss arena stays as the testing hub: new bosses and balance are tried on `boss-arena` first.
- Order for the 10/10: main brought up to date with the arena's lessons; the story to its end; the audit; the weak spots; polish; a full playthrough.

## From the boss arena, 28 December 2026 (carry into the main game)
- Corvus calls new wardens on his own turn, up to six, each named for his trade (`boss-arena` 70afec216d: `BossAI_CorvusPlaces`, `Corvus_CallWardens`). Asked for by players and the author, after the Star Magician.
- Tess and Lethe are the same person in two lives. Lethe now has long hair on the map; decide whether Tess should match.
- GPT and Ayre are working through `Ashfall-local-work-order.md` on `local-ollama-work`; read their hand-back first.

**The author, 28 December 2026, evening: Nereth first.** "prioritize nereth. we havent been doing much. we still have alot ground to cover." Nereth's unbuilt places come before Weyard's polish, the audit and the tools.
- Every ordinary and dungeon enemy needs real moves: "they currently dont". Counted in `enemies.c`: Salt-Louse has none (7 plain Attacks); Lamp Jelly, Drill Keeper, Stray Wolf and Nythera's Sentinel have one; Wolf, Wyvern, Soul Army, Crown Armor, Raptor, Wrecker, Reefback, Salt-Warden, Soot Moth and King's Soldier two; Little Death and Headsman three. Bosses in Nereth already have eight.
- The author's PowerShell hung: the local work order falls to Claude, after Nereth.


## From the author's Crucible session, 29 December 2026

- Order agreed: the Crucible list first, then the five themes, then the 10/10 work, Nereth first (Undertow Cisterns, Lower Quays, Sealed Infirmary, Cascade Grotto, Namaris).
- Themes approved and in the game (`tools/music/compose_four.py`): the four of Namaris, Menardi Atropos, a new one for the Wraith, Achlys, Lethe. What he wants in a battle theme: drums that never stop, a bass on the wrong note, and a real drop in the middle (`dread`).
- Lethe must never come across as a joke: her lines keep her frightening and make sense by themselves. No blankets. Bring the same care to her Namaris scenes.
- Heart knows Isaac is Isaac from the start in the Crucible. The campaign's own Matthew scenes are unchanged.
- Changing a sprite: do only what he asks for. "You just need to increase the width a bit" means the pose, the idle and the drawing stay.
- Aja's backs are stored facing right on purpose: the game turns her toward the party.

**The Cascade Grotto, plan (29 December 2026, 15:40).** Look: the Lost Age's blue and violet cave (map 140) for rock and floor, the great falls (maps 202, 145) for water; not the green caves (Aqueduct) nor brick (Undertow). Idea: Ivan's Whirlwind blows one fall aside for about three seconds; behind it is a way to the next ledge; later two falls in a row, one gap to be reached before the first closes. No wheels, no Frost footholds. Rooms: the great falls (`???` and Heart across the water, silent), the ways behind, Hoar (Mercury) on a side ledge, the rope bridge with Keres (formation FORMATION_KERES, sprite 670). Lines: docs/namaris-story.md. Next free: message 16195, flag 0xd30, sprite 717, map row 0x14c, resource 1348, LOWER_WORLD place after LOWER_REEDHAVEN.
**The Heart talk** (the author's idea, 15:29): serious; from FLAG_DARK_HEART_MET until FLAG_NERETH_DOOR_SEEN; approved 15:31 and built.
