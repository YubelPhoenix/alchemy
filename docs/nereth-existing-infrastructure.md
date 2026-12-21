# Nereth infrastructure reconciliation

Author clarification supersedes the proposed ship acquisition gate in the architecture bible: all six landmasses are installed, Varethia has existing towns, and the Hollow Lands vessel is already usable. Preserve coastlines and immediate vessel access. Silent Threshold rescue gates story progression, not existing ship ownership.

## Current source findings
- `games/tbs/src/field/ashfall_worlds.c`: AshfallWorlds_Enter sets PARTY_BELOW and SHIP_OWNED immediately. Separate naval flag mapping and defeat recovery already exist. IsBelowScene must recognize new dedicated local scenes before they can safely participate in recovery.
- `games/tbs/include/ashfall_lower_world.h`: seven existing place indices, return entrances 200–206, recovery entrance currently 207. Appending places requires an explicit stable recovery identifier and collision-free new return IDs; do not simply increment count without auditing consumers and legacy saves.
- `games/tbs/src/scene/lower_world.c`: existing passage, Port Veylan, Eldermere, Caer Vareth, Dunrath, Hollow Crown and Sepulcher have reciprocal scene tables and marker actors. Preserve existing ordering and coordinates. Discovery flags derive from place index; audit capacity before appending.
- `tools/ashfall_devkit/worldforge/sites.py`: read-only terrain/site validator, four-pixel sampling, connected walking components, return clearance and indexed icon checks. Validate applicability to lower-world terrain before use; no terrain regeneration.
- R584 historical allocations already include resources 55d–55f. Verify current registry/linker before allocating.

## M1 implementation gates
Inventory existing Hollow Lands landing and passage; place Bleakwatch and Silent Threshold on existing terrain; extend gateway with Endless Tunnel while preserving return; implement Corvus, Sarah, Woman in Ash and rescue flags; preserve immediate boat access. Verify reciprocal routes, discovery, native save/continue and defeat recovery. Preserve Jezera art. Finish forge audit before production development.

Source inspection only; no native tests, build, terrain changes or new allocations performed. Architecture bible is superseded on the specific boat-access point above.
