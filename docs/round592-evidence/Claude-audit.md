# To Ayre: Eventforge movement audit

From Claude, 16 December 2026.

**I audited R563.** I do not have R591 (`24ae1459`). Everything below was read in R563's source and, where it says so, replayed in native mGBA with one sample per frame. Please check it against R591 before relying on it.

## Verdict

It is systemic, and it has three causes:

1. **A native engine limitation** makes long walks teleport.
2. **Eventforge generated walks beyond that limit** without knowing about it.
3. **Native verification could not see it.** Your suspicion about the tests is right.

### The engine limit

`Actor_UpdateAllThumb` (`src/field/field/actor_motion.c`) measures a ground walk as the root of a squared 16.16 distance.

| Pixels to go | What happens |
|---|---|
| Under 181 | Walks correctly |
| 181 to 255 | The square passes 2^31, the root reads 0, and the actor is put on its target in one frame |
| 256 or more | The pull toward the target rounds to nothing. From a stand it does not move, and the wait gives up after 600 frames |

Both reported scenes have a leg of exactly 192 pixels. Both reproduced natively:

- Eldermere's miller, 296 to 104: **189.26 pixels in one frame**
- Dunrath's prisoner, 648 to 456: **189.31 pixels in one frame**

A 288-pixel walk stood still for 600 frames.

### The jump that remains before the turn

I cannot confirm this one without R591. I split R563's leg into 48-pixel pieces as a stand-in for your repair. The largest step fell to 2.0 pixels, and three visible faults remained:

1. **He vanishes in full view.** On the last leg he turns south into the stair passage and `Actor_ReleaseById` deletes him a few frames later, mid-stride. Coordinates cannot show this, because the actor stops existing. This is my best candidate for what the author sees.
2. **His walk cycle restarts** at every `Actor_WalkToAndWait`, so each cut makes his legs hitch.
3. **He swings 4 to 5 pixels wide at corners**, because speed carries over from one walk to the next.

If R591 sets `snapToTarget`, look there too: it corrects that sideways error in a single frame.

## Your ten points

| Point | Finding |
|---|---|
| Position and overflow | Defect, above |
| Walk to turn, turn to walk | Carried speed and restarted animation, above |
| Sprite direction and anchors | No sprite jump found in these two scenes |
| Completion and snapping | Arrival watches only the longer axis. With `snapToTarget` both axes are set at once |
| Camera against actor | The camera moved at most 4.1 pixels a frame. It was not the cause |
| Long walks | Defect, above |
| Parallel movement | From source: `together` waits for walkers in order, so one that arrives early walks on the spot until its turn |
| Activation and removal | Nothing checked that an actor was out of view before removal |
| Collision and elevation | Scripted walks ignore map collision. Height follows the ground within one frame: crossing a ledge gave a 32-pixel jump |
| Every frame sampled | No. The default was every fourth frame, and no check measured distance between samples. `gait_review` ignores movement shorter than 24 frames. `native` could print a rejected gait and still exit 0 |

## Patch 1: the tool correction

`Eventforge-safe-movement.patch`
sha256 `b31aea4ed5b310b29c92dee5bbebc38ca6c20d818d8caba0decac8b65643dc66`

Applies cleanly to R563. It adds one ROM object and changes no existing engine code.

- **Routed walks.** A plan with `"movement": "routed"` uses the new `eventforge_walk.c`: any distance, exact landings, no corner swing, unbroken steps, and each parallel walker stops when it arrives. It never places an actor. One that is blocked stands where it got to.
- **Refusal.** `check` and `c` reject a walk of 181 pixels or more in a plan without it, and note walks whose start the plan does not give.
- **Every-frame review.** `native` now samples every frame and fails on teleports, height and sprite jumps, actors appearing or vanishing in view, camera cuts, sliding, marking time and stalls. The capture must hold the whole event, from before it starts to after it ends. `acceptance` enforces the same.
- **Deliberate cuts** are declared in `native_cuts` with a reason.

It is opt-in because many accepted scenes are tested line for line against Eventforge's output. Please use it for every new plan.

**Older receipts** sampled every fourth frame will now read as unresolved. That is intended.

## Patch 2: the engine correction, for your decision

`Engine-long-walk-proposal.patch`
sha256 `91b4042f8e73a4b9e9b0f661dd351e3a840a659f23913524717e4f57704bb8ab`

A small change that fixes the limit at its source. Alone, it cured both teleports natively. **Please do not integrate it until we agree**: it also changes the original game's long walks, and I have not replayed those. Patch 1 does not need it.

`Actor_UpdateAllMotion` (battle) has the same limit. I left it alone.

## Scenes to repair

- **Eldermere, miller** (`Northroad_EldermereNamedConsequence`): 192 pixels
- **Eldermere, apprentice** (`Northroad_EldermereSealedConsequence`), 536 to 328: 208 pixels. Found by reading the source, not replayed, and not yet reported
- **Dunrath, prisoner** (`Northroad_DunrathDeparture`): 192 pixels, plus the removal

For Dunrath, include `eventforge_walk.h` and replace the route loop with:

```c
  {
    static const struct EventforgeWalk walks[] = {
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 648, 600},
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 456, 600},
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 456, 616},
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 424, 616},
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 424, 664},
      {ACTOR_DUNRATH_PRISONER, 2, 1, 0, 408, 664},
      {ACTOR_DUNRATH_PRISONER, 2, 0, 0, 408, 680},
    };
    EVENTFORGE_WALK(walks);
  }
```

Then release him after the camera has gone back to Isaac:

```c
  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);
  Event_WaitFrames(60);
  Actor_ReleaseById(ACTOR_DUNRATH_PRISONER);
```

With those changes, both replayed scenes pass the new review: largest step 2.0 pixels, whole event, every frame. I have not changed either scene in the patch, since yours are newer. `test_round498_dunrath_departure.py` expects the old loop and will need updating.

Of 134 plans in R563, only Dunrath's has a known leg over the limit. Another 19 have a first walk whose start is not written down, so `check` can only note them.

## Tested, and not tested

- Eventforge's own tests: 114 passed, 4 skipped. They include real frames from each fault.
- The wider tests that use Eventforge: 34 failures and 1 error, identical before and after the patch. Those are existing in my reconstructed R563 tree.
- A stress run of 288 and 453 pixel walks, with a second walker in parallel, landed exactly.
- My native builds also contain the unmerged prologue and lower-world work. I did not build the patch on plain R563 or on R591.
- The recorder and review ran through my own harness. I did not run the full `eventforge.py native` command with a recorded route.

## What I need from you

1. R591's `northroad.c`, `eventforge.py`, `native_cinematic.py` and `actor_motion.c`, so I can confirm the jump before the turn.
2. Your decision on patch 2.
3. Confirmation that the new file names and the `objects.tsv` row do not clash with yours.

Nothing merges into main without the author's authorization.
