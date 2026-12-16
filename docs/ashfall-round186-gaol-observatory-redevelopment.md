# Pass 459 — Round 186: Gaol connected route and dungeon redevelopment brief

Source baseline: `51e3985658245bd3784e1e9f56105dd6baade362`. No ROM/runtime changes this round. Exact native ROM SHA256 `41be8c8706a5d90e7db47865af1785cfec576ad4040556b7a08df5c004980bf2`; ELF SHA256 `670abe6de78cf7a1d240d83786164a2b40a620e8de067b9e18e186dab72e90bd`.

## Native results
- 156-step world map -> Blackmere -> Gaol intake, ward, archive, earned investigation, two rewards, anonymous report; passed.
- 198-step extended route through return to Blackmere and ration-release consequence, with Save/Continue; passed.
- Prior Blackmere eligibility seeded in diagnostic world map start; Gaol evidence earned by controller input, not a natural campaign run. These are existing dungeon mechanics, not evidence of an expanded dungeon.
- Focused tests: 11 passed, 1 expected failure. No author approval changed.

## Author correction: both dungeons are too short
Gaol and Observatory need substantive new connected architecture and meaningful puzzles, not another small alcove or inscription. Use Dunforge and Map Factory for floor/door/collision architecture, Assetforge for curated native furniture, Quest Factory for progression/rewards, and Eventforge where actors, staging, gate releases or guardian reveal benefit. Retain the existing earned Gaol investigation, permanent ward release, Warded Vest/Vial, report choice, ration payoff, optional route and protected NPC sprite restrictions. Proposed extension roles: intake/search and service passages, isolation wing, mechanism/gate room, property/evidence rooms, archive and shortcut; no replacement generic keeper/key/warden quest. Existing Blackmere is accepted and not a redesign target.

## Observatory: earlier decisions recovered
- Desert freestanding tiered observatory inspired by TLA Tundaria Tower, with Ankohl sandstone/appropriate TLA architecture, broad foundations and recessed portal. It must not read as a reused house or a flat temple wall. Current Round147 source preview regenerated: upper tower cut off by north boundary, empty approach and detached low walls. Exterior remains visually unapproved. No replacement exterior installed.
- Keep custom 32x32 world icon and corrected independent traversable site `(5528,3260)`; west return `(5480,3288)`; never use inaccessible Suhalla Desert map terrain or town/water icon. Retain existing world access after Heart and bypass; native entry/return/current location verification outstanding.
- Preserve approved ascent/ladder behavior, summit panorama (desert, not ocean), guardian and Astral Circlet. Keep three saved lens flags and gate restoration; the approved objective was three distinct lens-array rooms opening the dome. Proposed layout: separate Move counterweight chamber, Force mechanism chamber, Reveal calibration chamber, connected service/optics passages, upper dome/ascent. No extra required battle or reward assumed. Include animation/elevation where justified and verify whole continuous route.
- Initial two-floor Dunforge geometry studies for each dungeon produced four reachable rooms on each floor, but are still generic and sparse; do not install them or their demo scene/quest plans. No authored new puzzle or integration claimed. Keep source proposals separate from the active branch until curated. The current exterior image is a source render, not native evidence. Claude-owned locations and mandatory playthroughs remain untouched. Boss aura polish deferred.
