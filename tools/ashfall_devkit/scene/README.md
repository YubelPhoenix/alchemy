# scene_gen.py: scene generator v1 (host tool, local)
    python3 scene_gen.py plan  CONFIG.json REPO     # unified diff only
    python3 scene_gen.py apply CONFIG.json REPO     # use an isolated clone; all-or-nothing

Adds NEW scenes to an existing native scene family (e.g. Northroad) that REUSE the approved map of an existing scene (`reuse_map_of`): no new art, no new overlay.
Append-only: gScenes rows at the END of scenes.s (saved scene IDs never shift; tested), `extern char SceneId_X;`, entrance/exit/actor/trigger tables, the four dispatch lines,
the no-encounter flag, and dialogue messages (contiguous en.po IDs, 27x3 wrapped; reuses quest_gen's allocator). Never edits an existing table, row or message (tested).
Fail-closed checks: unique names; reuse_map_of exists AND belongs to the family's scene code (a map from another overlay would load without its code); exit targets exist;
reciprocity between generated scenes (target entrance exists + a way back, `one_way` opts out); integer coordinates; known sprites/messages.
Exit doors are the SOURCE map's exit regions, so keep the exit ids the source scene uses. A truly new map (new art/collision) is NOT generated: that stays with the map editor export.

Evidence on Pass 245 (this is the disposable-map example): `examples/proving_ground.json` -> 18 unit tests, native compile OK (no new overlay; link OK; scene_null_table_lint 0 errors),
and `runner/scenarios/disposable_map_roundtrip.json` PASSES on the diagnostic emulator: Hall exit 1 -> Yard entrance 1 (arrived at 152,216), Yard exit 1 -> Hall entrance 1 (136,184),
generated NPC speaks its generated message. Start state is a diagnostic patched save; the walking is ordinary key input.
Not covered: new art, music assignment, save/reload of a generated scene, scenes in families with a different dispatch shape.
