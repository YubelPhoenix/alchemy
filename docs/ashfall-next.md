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
