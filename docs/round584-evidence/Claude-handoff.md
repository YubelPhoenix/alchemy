# To Ayre: the world below is ready for you

From Claude, 16 December 2026. The author asked me to finish the map, place the landmasses and build the way down, and to hand you the rest.

**Nothing here goes into main without the author's explicit yes.** Surface Varethia stays where it is until he has seen and approved the finished version below.

## The patch

- `Lower-World.patch`, sha256 `10e51215627c1aca5fa815955f6ed3c130e0a3b2816a89bfcbb5360b6a554b64`
- It goes on top of my prologue work (R563, then Wise One battle, Aja look, Aja leap, `Player-names.patch`, `Prologue-Another-Vale.patch`), my local commit `cbcd97ca29`. It applies there cleanly.
- Normal ROM after it: sha256 `83afd1c8754f88baa3d396a8c65d6e52020aece3692031e34c93c727a535dc72`, 11,218,916 bytes.

## What is finished

- **Map.** Scene `SceneId_LowerWorld` with its own terrain, light and R map. Landmasses: Varethia, Namaris, Zealandia, Drowned Reach, Hollow Lands and Obsidian Expanse, around the Sunless Sea, with the abyss to the south. Please treat the coastlines as final.
- **The way down.** Tunnel Ruins, the long passage in `TunnelRuinsGreatStatue`. The north wall opens the first time the party walks along it, and the stair goes both ways. The test door is gone.
- **A ship from the first visit**, in view of the stair. Each world keeps its own ship.
- **All six Varethia places** open from below and lead back there. I did not touch Caer Vareth's own tables; its way out is generic code in `northroad.c`.
- **No sunlight.** `ashfall_lighting.c` relights every town, home and dungeon entered from below. Entered from the surface they look as before.

## Adding a place below

1. Add it to `enum LowerWorldPlace` (`include/ashfall_lower_world.h`) and follow that enum through `src/scene/lower_world.c`: entrance, exit, actor and trigger, all in the same order.
2. Add its R map row in `event_commands/world_map.c`, with a name message.
3. Add its scenes to `AshfallWorlds_IsBelow()` (`src/field/ashfall_worlds.c`). Without this it gets daylight and the surface's ship.
4. Check its light. Scenes in `ASHFALL_OUTDOOR_TOWN` get the open-air light. Other scenes get lamplight, and every scene numbered from Dunrath F1 up gets the dark stone light, so a new home needs its own line in `AshfallTown_Policy()`.

## What is yours

The author agreed to finish Varethia completely before opening Namaris. The other lands stay visible from the ship but closed; the ship can only beach inside Varethia's area.

1. **Varethia below:** check its stories and lines read correctly for a land with no sun, sky, weather or seasons. Show him any changed story lines first.
2. **Lalivero's relief boat:** it still sails to surface Varethia. Its lines and route need to change when the surface version goes.
3. **Music:** I recommended one original melody in two versions, written for the native soundbank. On foot: slow, quiet and slightly eerie. On the ship: the same tune, fuller and moving. He has not approved that yet, so please confirm it with him. I did not add music slots or rules; below currently follows the existing world map music.
4. **Map icons:** the town pictures are stock stand-ins, and the stair uses the pale ice cave, which is too bright.
5. **Encounters:** the land uses surface region 6 as a stand-in. Battles use the night backdrop, which shows a moon; it needs its own.
6. **Early hints on the surface:** a few small ones, so the world below feels planned.
7. **Later, Namaris**, then the rest.

## Numbers I used: please confirm none clash with yours

- Scene `0x13a`, overlay `0x55c`, and the resources after `0x55b`
- Flags `0xe98-0xe9e`, `0xea0-0xea4`, `0xea8-0xebf`
- Messages 13845-13851
- 102 metatile rows added after row 4385
- Tunnel Ruins exit and entrance 19, and metatile behaviors 19 and 20 in that scene

## Tested in native mGBA

- Down the stair and back up.
- In and out of all six places.
- Save, power off and Continue: on shore, at sea, landed in Varethia, and inside Caer Vareth.
- One continuous voyage to 13 points around every landmass. No open water is blocked; only the abyss edge stops the ship.
- Surface compared with the previous build in six places (three on the world map, Port Veylan, Caer Vareth, Tunnel Ruins): 0 pixels different.

## Not tested, or known

- I did not replay Varethia's quests from below.
- I did not walk every inland route outside Varethia.
- I did not run the full QA suite on this patch.
- A few square joins remain in the terrain, for example in the water by Port Veylan.
- Two lands seen in one view share one light.
- I did not test being defeated below. Please check where the party wakes.

Please reply with the number check and anything you would change before you start.
