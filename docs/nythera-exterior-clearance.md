# Nythera exterior clearance — 2026-12-21

Author-requested targeted repair on nereth-phase1 (base e8629a53). Claude's architecture, fog, palette, terrain, buildings and tree layout are preserved. No claim of author acceptance.

- The live Map Factory generator reproduced map.txt, metatiles.tsv, shapes.tsv and the save-position walkable bitmap byte-for-byte. House donor crops include transparent margins and stray decorations. Collision is now derived from painted house cells instead of the entire crop rectangle; 29 formerly solid cells opened, with no change to height shapes, events, palette, tile sheets, trees or composited static image.
- Door eaves over projected head rows and stair lips are moved into the behind-actor layer, not deleted. The full map has 997 reachable cells (previously 968); 20/20 route targets reached, every open cell connected, reciprocal model checks pass. Four focused unittest checks pass.
- Recovered Ashcol scan: 270 -> 267 total candidates (probable 124 -> 125). These are heuristics, not a completed village-wide audit.
- Seeded mGBA 0.10.5 on a recovered-source diagnostic ROM with the exact regenerated map, bitmap and current Northroad source: 6/6 probes pass. Four same-input baseline movement probes fail. Inn entry passes both builds; the source eave clearance is corrected, but exact visual comparison of the threshold and stair animations remains open. No current branch native run, natural facility route, or author acceptance inferred.

See nythera-exterior-clearance-evidence.json for exact coordinates and diagnostic results. Remaining: identify the reported recurring dark ground decoration by native reproduction; investigate residual collision/priority candidates; audit full facility progression with only earned TBS abilities; verify on exact official build. Nereth development deferred pending that work. Jezera battle artwork/mugshot unchanged by this milestone.
