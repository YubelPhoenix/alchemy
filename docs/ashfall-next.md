# Where we stopped: Friday 25 December 2026. Next: Tuesday 29 December

The author stopped all building until the audit is finished.

1. **Rest of the audit**
   - The original towns and dungeons Ashfall added to: `watchall.py <place> --at early|late` on each, and look at the sheets. By hand: Vault, both Lamakan pieces, the ground floor of Venus Lighthouse.
   - Lines nobody has heard: `watchall.py unheard DIR DIR`. Those scenes need their own flags set, then watching.
   - Walk through real doors between places and listen for the song.
   - The text boxes flagged at the Waystation (talk 12), Port Veylan (talk 10) and Alderwatch (talk 8): only from some sides.
   - `watch/checkall.py` once, with `watchall.py` and `offmap.py` added to it.
2. **Then** the Undertow Cisterns, the rest of the Drowned Reach, Namaris and the Obsidian Expanse, balance (the Wraith's battle in the Rift looked too hard), and a full playthrough.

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
- Nemesis has a man's battle sounds. All of Vaelen's guard are women: check Achlys, Lethe and Nemesis, then every other woman among the bosses, when hit, when striking and when falling.
- Weyard's bosses still need eight moves each at their own levels in the campaign; the arena has them already (Nereth's are done).
- Ossuary Guards and Dune Sentinel fall in one round to a blow that kills outright.
- ??? and Heart together still beat a level 45 party in five rounds.
- "Woman in Ash" or "Ash Jenna" in the campaign's battles: the author to say.
