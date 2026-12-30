# Review of the areas built before R664

Read by eye on 22 December 2026, every map with its walkable edge drawn over the art. Static evidence; nothing here was judged in the running game.
Every area needs `approve.py` whatever its verdict. Blackmere is done.

## Rebuild
- **The Gaol**: Flat walls, big empty rooms, almost no real cells.
- **Dunrath Citadel**: Same pieces as the Gaol. Empty, and missing 117 wall pieces. Rebuilt in R664 in the original palace's stone (dunrath_castle.py).
- **Observatory Hall**: 31 false floor squares. One flat color, little about stars. Rebuilt in R664 in lighthouse stone with gold star instruments (observatory_hall.py).
- **Hollow Crown**: Tangled wall scraps, the same broken pillar everywhere. Rebuilt in R664 as a royal burial hall in the palace's stone (hollow_crown.py).
- **Sepulcher**: A tomb with no tombs. Same scraps as Hollow Crown. Rebuilt in R664 as the hall of the later kings over the crypt of the first ones (sepulcher.py).
- **Nythera facility**: Four wide, empty rooms. Moved here by the author; rebuilt in R664 from Mercury Lighthouse (nythera_lighthouse.py).
- **Caer Vareth**: Square patches, cut-off stalls, straw-hut interiors in a stone city. Rebuilt in R664 from Tolbi's whole buildings and ground.

## Everywhere
- **People** (the author, 23 December 2026): in our places they all stand still, look south and share two faces. Done in Caer Vareth, Port Veylan, Eldermere, the Waystation, the Parish, Harbour Mercy, Veilrest, Blackmere and Alderwatch (Mournhollow is empty on purpose). The rule for every new place: a look of their own, a direction, and `MOVEMENT_TYPE_WANDER` for whoever has no reason to stand.

## Improve
- **Mournhollow**: Good mood. Square path patches, four near-identical plain rooms.
- **Port Veylan**: Clashing house styles, cluttered pier, storehouse is a cottage.
- **Forsaken Parish**: Too bright and tidy for a forsaken place.
- **Veilrest**: Chopped cliff pieces at the edges, plants set out in rows.
- **Hollow Roots**: Good cave shapes but empty. Cut-off water, stray wall scraps.
- **Forbidden Sanctum**: Rebuilt 23 December 2026: mirrored floors of Weyard and Nereth, twin statues (`map_factory/sanctum.py`). Before: clear design, but flat and bare.
- **Rift: Nexus, Crossbone**: Tiny pasted buildings look like mistakes.
- **Kalay: first cavern**: A flat box, unlike the good caves after it.
- **Observatory summit**: Harsh yellow, seam in the sky, tiny walkable ledge. Rebuilt in R664 as a starry night, with the stairs and the approach (observatory_night.py).

## Repair
- **Alderwatch**: Looks right. Collision only.
- **Eldermere**: Looks right. Collision, and some repeated interiors.
- **Waystation**: Looks right. Collision, one cut cliff corner.
- **Nythera village**: Looks right. A last collision check.
- **Ossuary**: Rebuilt 24 December 2026: three floors of graves and the vault (`map_factory/ossuary.py`). Before: two rooms, wall gaps.
- **Sunken Aqueduct**: Rebuilt 24 December 2026: a cave under two falls with stone channels, two wheels, and the cistern (`map_factory/aqueduct.py`). Before: square rooms, striped floor seams.
- **Observatory outside**: Good building. Unmarked exit, sand patches.
- **Observatory ascent**: Good. Floor blocked before the door.
- **Kalay: other caverns**: Good. Wall gaps, square shadows.
- **Rift: other rooms**: Good. Collision needs a height-aware check.
- **Harmel Chapel**: Good. Four small wall gaps.

## Interiors
- One stock cottage serves as Eldermere 01 and 06, the Veilrest family home, the Veylan lodging and the Veylan storehouse.
- Nine plain log rooms: the Waystation refuge, storehouse and home, four in Mournhollow, the Veilrest infirmary and the Parish shelter.
- Alderwatch, Parish and the other cottages are sound.

## 30 December 2026
The Waystation's storehouse, Nythera's entrance hall and three Mournhollow houses drawn anew. The Kalay Survey Cavern's flat box (row 0xcc) is no longer reached. The Rift's Fountain, Memory and Beacon copy Weyard on purpose: the scenes say so.
