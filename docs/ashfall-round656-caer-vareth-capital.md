# R656: Caer Vareth as a capital

- Author request, 18 December 2026: the capital must look like one, and needs a visible entrance.
- `tools/ashfall_devkit/map_factory/capital_royal.py` rewrites `map.txt`, `metatiles.tsv` and `tiles_a.png` from the R655 map. Pictures come from the matching Tolbi map (map_119); 76 new ground tiles are mixed from the capital's own colours.
- White ramparts, dressed terraces, the dragon fountain, a golden dome on the royal court, a second stall, trees, worn lawns and paving. Three leftover scraps of masonry and rock removed.
- South gate on the avenue. Entrance 1 moves from (88, 584) to (400, 576), and the lower-world exit from an unmarked corner to the gate. One resident moves from x 424 to 456 to clear it. All nine doors, stairs, dialogue and quests are unchanged.
- Native, seeded fixtures: gate to the lower world and back; R649 named and sealed court routes (72 steps each). `test_caer_visible_threshold.py` passes.
- Open: the upper-world approach, natural arrival, author approval. The exit works only when the town is entered from the lower world.
