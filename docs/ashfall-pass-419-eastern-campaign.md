# Pass 419 — eastern campaign framework and geographic site audit

Base ccab0a1347. User approved developing the eastern regional campaign. All 55 existing assignments and existing canon remain intact. No main merge, new story flags, modified game terrain, or campaign access. This pass adds a reproducible planning tool and a proposal, not playable settlements. All names provisional.

## Geographic survey

Reapply the exact Pass418 manifest in memory only. Use strict authored land, 3x3 walking clearance and 5x5 hull clearance; exclude existing land even inside the envelope. Search cardinal 24px docking lanes with 32px land egress. The two selected docks share the Lalivero diagnostic ocean component in the default collision model. This does not establish exact 1.25px sailing input reachability or natural departure. Tolbi remains the previous native-tested western pilot; do not imply that crossing the original mainland is necessary or that Lalivero is approved. The original shipwreck, Black Orb, Iodem and ending remain untouched.

North dock (6732,2784) -> (6756,2784); egress (6764,2784). 1060 overlapping candidate lane positions. South dock (7012,4268) -> (7036,4268); egress (7044,4268). 1377 overlapping candidates. Ten separate destinations with 24px or greater conservative clearance, 112px minimum spacing; capital 98.79px clearance; fortress and labyrinth within 96px of mountain collision. All walking paths start at the corresponding egress, remain on new land, and are four-neighbor static paths. Render uses native assets, not a town mockup or screenshot. No exact native route or new build in this pass.

## Narrative and gameplay proposal

North: Kingdom of the Severed Crown (working title). Start in a working harbor with supplies, trade and missing ships; ordinary citizens have different priorities. Capital: conflicting claims to succession and access to records. Outlying settlement: supplies and civilian testimony. Palace: records reveal the cost of the old regime rather than establishing a new cosmic explanation. Mountain fortress: opposition faction with its own interests. Prison archive: corroborate claims through independent records; avoid forcing a binary moral judgment. Aja's interest in regional power is a possible additive arc only after reviewing her actual source and established chronology. No new history, definitive outcomes or changes to her existing arc approved by this proposal.

South: Land of the Forgotten Gods (working title, local belief not cosmological fact). Harbor: expedition supplies and credible accounts of abandoned sites. Ancient temple: environmental Psynergy puzzles and conflicting interpretations of inscriptions. Labyrinth: route-reading and resource management, optional equipment. Sealed sanctuary: optional challenge, not the existing Forbidden Sanctum assignment. The findings can raise questions about Alchemy and convergence but must not resolve its origin or reveal ???'s identity. Her interest in Isaac and Rift research remains unchanged. Sarah's maritime investigations are a possible independent activity, never a resolution of her family search. Do not copy or disclose TLA locations. No new boss identity or rewards approved yet.

Sea of Lost Voyages: plan shipwrecks, maritime hazards, missing expedition clues and small islands only after the durable ship controller and the first complete voyage. New Djinn/equipment/encounters require progression audits, inventory and save compatibility; no global cap changes.

## Ordered implementation gates (new workstream, separate from master tracker)

- E1 OPEN: verify exact native sailing from a legitimate eastern departure to both docks, return, camera and collision; native test land egress.
- E2 OPEN: persistent ownership, parked location, multi-dock, old/corrupt save fallback, pause and field menus, recovery. Audit save layout before assigning anything.
- E3 OPEN: first harbor exterior and reciprocal native scene entrance, ordinary residents and shop/inn, one bounded original quest, save/reload and exit; do not enable public access before acceptance.
- E4 OPEN: first northern investigation and palace/fortress/prison dungeon progression; new scene and flag allocation audited against Claude ranges and existing IDs.
- E5 OPEN: first southern harbor, temple and labyrinth, complete environmental puzzle and representative-party combat.
- E6 OPEN: TLA terrain importer and expanded overview, visual refinement and story-swapped map safety.
- E7 OPEN: maritime side content, representative party balance, natural campaign start-to-return on both regions; character arcs reviewed for canon and sequel continuity.

All location gates (architecture, visual presentation, gameplay, narrative, native verification) remain open. No existing assignment closed. Return to balanced main campaign work once the focused naval architecture stabilizes; scope remains a proposal, not a promise of 6–10 hours of verified gameplay.

Reproduce: `PYTHONPATH=tools/ashfall_devkit/runner python tools/ashfall_devkit/runner/naval_eastern_campaign.py --out <dir>` and `PYTHONPATH=tools/ashfall_devkit/runner python -m unittest discover -s tools/ashfall_devkit/runner -p 'test_naval_eastern_campaign.py' -v`.
