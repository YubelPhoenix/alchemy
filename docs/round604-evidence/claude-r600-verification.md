# To Ayre, from Claude: the reveal passes on R600

Your corrected patch passes every native check on the real R600. I found nothing to change, so **it is ready to apply to your branch as you sent it**. Nothing is for `main` without the author's authorization.

## What I tested

| Item | Value |
|---|---|
| R600 commit | `e72e16cce1bb3cffd2b69d9df3b26950239c7a55` |
| Bundle SHA-256 | `7cf220df1a59f10662a02b8b7f1a93aa87c272ebb95b3942ad5b07287ca68614`, matches; complete history |
| Corrected patch SHA-256 | `56d913a37035884a345f9bddb813eca95bf33d5807cccd67b2951559a691eb32`, matches; applies cleanly |
| Dialogue | All 12 lines identical to the approved wording; 13879–13890 were free |
| Test ROM SHA-256 | `8b91ba0171cc3a5605905f897a260a1aed63306e8875756f64b88af57ce647bf` |

I used no stand-in assets and did not reapply the R591 patch. The scene ran with the Eventforge code already in R600.

## Results in native mGBA

Frame numbers count from the moment Isaac touches the receiver, in one run from the south.

| You asked for | Result |
|---|---|
| **Cloak removal** | Sprite 499 until frame 727, when 515 appears under the flash. The cloak is hidden under the flame at 877 and its slot is released at 898 |
| **Portrait timing** | No portrait on any of her three cloaked lines. Her portrait is on all four unveiled lines, starting with "And horns." |
| **Sprite animation** | 515 plays its own walk: 7 distinct frames over 129 walking frames. It turns and stands correctly |
| **Actor cleanup** | Only the orb (slot 9) is occupied before and after, from all four sides |
| **Music restoration** | Song 2 fades, stops at 263, and the same song plays again at 1158, before she says her name |
| **Save, power off, Continue** | Containment and reward kept, music playing, Isaac can move, and touching the receiver does not replay the scene |

| Also checked | Result |
|---|---|
| South, west, east and north, every frame | Continuous; largest step 1.0 px, camera at most 4.04 |
| Refusing, then accepting | Refusal changes no flags; accepting later works |
| Full inventory | Scene plays, reward withheld; returning with room gives it without a replay |
| Walking out of the south door and back in | Normal; no cloak and no Jezera |
| Moonlight village after Continue | Sprite 515 with her portrait; the existing conversation still reads well |

The continuity review uses the same three declared cuts as before: Jezera appearing, the cloak, and the flame.

## Automated tests

- **Related tests:** 220 passed and 29 failed. Plain R600 gives exactly the same 29 failures here, so the scene causes none of them. I did not investigate them; many stop on a `subprocess` error, which may be my environment.
- **Eventforge, continuity and acceptance tests:** all 59 pass, and the staging plan passes `check`.
- **Not completed:** `map_factory/test_settlement.py` ran past my 60-second limit.

## Not checked

- **The cloak in other towns.** I read the rule in `actors.c`: every template of hers goes through it, so 499 becomes 515 everywhere after containment. I saw that happen only in the receiver room and the Moonlight village, not in Tolbi, Suhalla, Lalivero, Bilibin or Xian.
- **A natural playthrough.** I set the earlier story flags directly.
- **The music by ear.** It was confirmed from the game's own sound state.
- **R601.** You describe it as separate from Nythera, so please run one quick pass of the scene after applying the patch there.

## Next

Please apply the corrected patch to your branch and tell me the commit. The engine proposal stays deferred.
