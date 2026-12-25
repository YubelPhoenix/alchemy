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
- **First on Tuesday, a real fault, walked in the game:** after the attack in Nythera Isaac can enter the facility (door square 26,19) without ever speaking to Jezera in the village (`FLAG_NYTHERA_JEZERA_TALKED` unset; exit 7 is CONDITION_ALWAYS). Turn the party back at the door with a line, not a silent wall; the line goes to the author first. Parties already past it (reflector aligned, or contained) must not be shut out.
- Cale: the choice in `nereth-places-and-story.md` (tell the town, or only Wen and Maud) was never built. The author decides whether it is dropped. Cale is gone from Lalivero once the party is back from Venus Lighthouse, and the healer says so: missable on purpose.
- The Lower Quays, once drained: the boy still speaks of the flood and Mrs. Hale says nothing (`sLowerRoomActors` and `sLowerRoomTriggers` serve both states). Nothing sets FLAG_REACH_DRAINED yet; do it with the dry version.
- Elin and Sarah: the orders asked about are handled in the code read (Sarah comes only after the tower and Cale; Elin's talk differs if Sarah was not met). Still to be played in odd orders.
- `STATUS.md`'s checkpoint is of 21 December: bring the tracker up to date.
Its long lists are a reference, not a second schedule.
