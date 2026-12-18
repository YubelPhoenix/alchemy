# Pass 459 / Round 246 — GS Map Editor v0.7.1 preflight

Base `a5fe2b45e613aa040ecefacd46fbbfe20a78575b`. User requested the newly released editor be evaluated before Veylan work resumes. Read current tracker, local map source, and release-tagged upstream source via GitHub. No production maps, shared tools, engine, Claude reservations or main changed.

## Exact upstream pins

- GS Map Editor v0.7.1: `3ef8a306a3a7c938c01a589176ce0d526a2b6cb2`, preview published 2026-12-12 13:29 UTC. https://github.com/TRosenvall/GS-Map-Editor/releases/tag/v0.7.1
- v0.7.0 release notes: https://github.com/TRosenvall/GS-Map-Editor/releases/tag/v0.7.0
- `gsmap/setup.py` names tested Alchemy pin `d2b512611d2aeab7a6ab097ba8372799513cb9f7` and compiler pin `f695ecc2b8e06139f59c2e4d76f576a7a2e9b2f4`. The Alchemy pin is not present in the recovered local Git object database. Do not update Ashfall or its compiler automatically.
- Reviewed exact `gsmap/project.py`, `tileanim.py`, `palettes.py`, `walk.py`, `checks.py`, `sprites.py`, `setup.py`; v0.7.0 sprite alpha routine compared. Full editor archive retrieval blocked (container GitHub DNS failure, web download unavailable). Only source review and targeted independent probes completed; full upstream checkout/install, end-to-end export/build/native play are not claimed.

## Local read-only preflight results

See `ashfall-round246-editor-v071-preflight.json` for paths, file hashes, headers and sprite sample readbacks. All 285 sampled TBS map-source folders have assembly-style headers, none the split header format. 157 `tileset_anims.tsv` files examined, none match the new header. Folder count is not the runtime map-row count.

1. Veylan legacy map: upstream `MapInfo.__init__` recognizes `_CELL_PICTURES`, `_SHAPES`, `_GRID`, `_ANIMATION`, `_BLEND`, but Veylan uses `_METATILES`. Its fallback `cell_pictures.tsv` is absent, actual `metatiles.tsv` exists. The raw lexical preflight resolves existing GRID, SHAPES and ANIMATION paths but not the metatile path. Full editor render not attempted. Add a narrowly scoped legacy adapter on an isolated editor branch or use a compatible export adapter; do not rename production files merely for editor compatibility.
2. Veylan animation file begins `channel\t0x0`; upstream `TileAnimations.read` requires `animation, command, value, count, destination, ticks` TSV header. The editor would reject editing that legacy table. Its new-table creation also requires a suitable contents.tsv, absent in Veylan. A lossless grammar converter and byte-identical no-op build must precede animation changes. Preserve channel order, jumps, timing, shared table ownership, sheet bounds, zero-tick grouping and scene-controlled behavior.
3. Veylan palette is indexed PNG, 16x14, 256 palette entries. Upstream palette path and ownership resolution require a full test; no blanket color conversion or global palette change. Existing shared sprite source is older `games/tbs/src/system/memory/basic.png`, not the upstream graphics/palettes path. Validate palette indices and actual ROM output, not RGB appearance alone.
4. Executed isolated `_shown` alpha algorithm from v0.7.1 and compared with old v0.7.0 behavior using installed Pillow 12.3.0 and first 10 nonempty indexed sprite strips. New method 10/10 exact expected mask (index 0 transparent, all nonzero indices opaque); old method 0/10. This verifies the narrowly scoped algorithm, not the editor UI or all assets.

## Proposed coordination with Claude (no shared changes made)

- Map Factory/Townforge: palette-row ownership and metatile source compatibility, local-only palette isolation, more natural donor transitions; no global recoloring to conceal incompatible texture stamps.
- Assetforge: pixel-index alpha masks and native palette ownership diagnostics.
- Map Factory/Assetforge: animation round-trip and pixel-matched transfer, only after old/new format byte parity; audit all destinations and timing.
- Ashcol: compare upstream five-probe/height-aware walk model with its native boundary results; protect sign/door behavior codes, check artwork against collision.
- Worldforge: pause-map markers coordinated with Claude; no unapproved geography changes.
- Campaignforge: disposable map no-op roundtrip, exact build and controller-only native smoke; then one controlled art change and native screenshots/replay. Do not claim diagnostic acceptance as natural progression.

## Gate

Obtain the exact full source archive (tag URL https://github.com/TRosenvall/GS-Map-Editor/archive/refs/tags/v0.7.1.zip), verify its file hashes against the pinned tree, install/test outside Ashfall. If necessary use isolated compatibility adapters, with stock and Ashfall no-op exports first. Only after parity and native smoke proceed to Veylan. User visual rejection remains open. Editor preflight is not completion of map-editor-r145-01. No forge implementation or actual upstream editor execution this engineering round; broad forge rotation resumes with content after the compatibility gate.
