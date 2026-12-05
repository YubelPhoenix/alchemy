# Campaign narrative continuity review — Pass 369

This is an ongoing source-based review, not certification of the entire story. The master tracker lists each campaign segment and every original character. New content must be checked against existing reachable scenes, not just historical design notes.

## Findings this pass
- Northern Waystation: `Northroad_TalkWoodkeeper` previously required an unrelated winter allocation flag despite the wood-delivery premise. The prerequisite is removed; extracted C tests cover helping before allocation or after either decision, declining, full inventory, repeat delivery and one reward. Native diagnostic acceptance before allocation passed in `northroad-wood-before-allocation.json`: 0xab6 set, 0xa82/0xa83/0xab7/0xab8 clear. Continuous delivery, reward and save/reload remain pending.
- Kegare: `Lalivero_TalkToKegare` and `Lalivero_SetupKegare` in `lalivero.c` establish the active optional fight and aftermath in Lalivero; `vault_revisit.c` no longer hosts it. Corrected stale current-canon documentation. No Kegare dialogue, battle or character history changed.
- Heart/???: current-canon document now explicitly records the coercive relationship and Matthew resemblance. No protected dialogue changed.

## Required review sequence
For each mandatory scene, review the actual trigger table, event functions, party composition, message catalog, portrait and voice, conditional flags, alternate branches and downstream references. Record source paths and symbols, mismatch, exact correction, and evidence class in the next checkpoint. Review original Golden Sun cast agency and emotional variety; do not make all speakers philosophical. Preserve protected content and retired-story exclusions. Test natural sequence and optional route permutations separately. A static contract is not an emulator playthrough.

Start with Vale, Sol Sanctum and Mia/Mercury, then Bilibin/Tret, Mogall/Altin/Lamakan, Kalay/Tolbi/Altmiller, Gondowan/Suhalla/Lalivero, Venus and ending. Character arcs must be cross-checked across the whole route, not independently rewritten. No completion claimed for these broad reviews yet.

## Pass 370 findings
- Babi Lighthouse: `BabiLighthouse_FaranAsksPartyToOpenDoor` presents the eyewitness before the party opens the Truth Door. The earlier witness line 09992 now foreshadows the flash by the wall from `MsgWeyardTruthDoorWitness`. The eyewitness reports seeing the people beyond the door rather than claiming to have observed the whole passage. Message ID and control token unchanged. Build and static guards passed; natural opening scene and puzzle route untested this pass.
- Forgotten Gaol / Blackmere: `ArchiveRegister` records the burial location and missing release entries. `DepotArchiveReport` now permits an anonymous report to the clerk after archive discovery and prior depot comparison. Accepting sets 0xaf1; declining preserves access via the existing escort, and repeat conversation after acceptance offers the escort. No personal names are disclosed or unproven authority identified. Native diagnostic acceptance and repeat escort passed; decline and flag combinations host tested. Mind Read and natural archive-to-depot route remain open. No protected Heart/??? dialogue changed.

## Pass 371 findings
- Sol Sanctum: `sol_sanctum_elemental_star_room.c` and the English catalog confirm that the negotiation promises the friends will live, not that Jenna will be released. Garet now recalls the actual promise. Felix remains grounded; no retired watcher or Alex appearance restored. Natural scene regression remains outstanding.
- Aqueduct: a diagnostic prototype was rejected by the user for unfinished composition and static water. Native Set43 animation and architecture corrections do not constitute user visual acceptance. No new public access enabled.
- End-of-Pass-371 user review: Aqueduct layout and objective are not accepted. The waterfall must have a believable hydraulic role and independently verified animation. Corrected gallery sequence reached both basin changes and inspection but the continuous route timed out at a pilaster approach. A separate detour/regulator diagnostic passed. Native water-only pixel captures confirm animation in all five states; this is not waterfall-specific evidence or natural acceptance. Retain the prototype and design hold without public access.
