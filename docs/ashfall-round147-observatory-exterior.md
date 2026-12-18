# Round 147 — Buried Observatory tower exterior

Base: `d8bdb58643bce768bb1d3bdb3127c2f40245dc98`. Preflight: generated `STATUS.md` and schema-2 master tracker; `observatory` is active, GPT-owned. No work on approved settlements, author-owned mandatory progression, Claude-owned terrain or imported-enemy presentation.

## Implementation

- Studied original TLA Tundaria Tower exterior (scene `Ov68fRoom1`, layered map row 206, `Field_Map199`). Its monumental angled stone mass and recessed portal informed the Observatory design; no snow, TLA map data or world terrain was transplanted.
- Rebuilt the registered Observatory exterior with Map Factory/Composite using native Ankohl sandstone and Suhalla ground. Tapered buttresses, broad tower mass, and a new 4bpp map-local optical aperture distinguish the ruin. Original world icon, entry, portal, return and exit coordinates remain unchanged. No added room or gameplay trigger.
- 32×28 map, 509 unique tiles / 1024 budget, 7 palette rows / 14 budget, 361 metatiles; zero unresolved tile words. 279 reachable cells and both reciprocal approaches connected. The widened building occupies 31 formerly walkable cells; old saved exterior positions now inside masonry are moved to the existing clear hall-return tile (296,136), only on KEEP_PARTY_POSITION. No save layout or flag allocation changes.
- Summit, ascent, lens mechanisms, battle and reward remain unchanged. The separate lower lens rooms are still unfinished.

## Validation

12 focused tests passed: deterministic map regeneration and limits, exact exit and route contracts, old-save cell comparison, actual extracted C initialization over all 896 exterior cells, six lens orders and gate restoration, summit/ascent and Round143 world icon regression. The first run exposed a missing exterior scene fixture in the existing C harness (11 passed, 1 failed); updated the fixture and added exhaustive relocation assertions. No waived assertion. Static map render is not a native emulator capture. Native compiler/mGBA unavailable; no build, cartridge save/continue or visual author acceptance claimed.

The larger Observatory development, native route and author-review requirements remain open. No remote write or merge.
