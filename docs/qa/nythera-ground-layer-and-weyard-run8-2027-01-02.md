# Weyard stabilization — 2 January 2027

## Nythera exterior: source-confirmed layer defect (#14, not closed)

Base main: `184d6d30c86e2478da6cc706f546dc23db639587`.
Seven flat ground details at visual metatile coordinates (5,4), (15,10),
(20,10), (25,10), (35,11), (5,13), (25,42), plus the southeast
moon-pool bank (10,33), occupied the priority-1 foreground. The small
details are ground artwork, not tree crowns or hut eaves. Reassign them
to priority 2; for the bank, relocate the underlying ground to priority 3.
Seventeen existing grid words change only in their metatile ID. Every
behavior, shape and actor-priority bit stays identical. No new tile,
palette, animation, actor, event, or terrain is introduced.

Local verification used the repository's own viewer, hidden, worldscan,
and approve tools with the pinned exterior source files verified by blob
SHA. The new targeted regression fails first on the incoming foreground
scuff at (5,4) and passes after the edit. Composite render equality holds
for the initial image and animation ticks 0, 1, 30, 120 and 300. All
changed art uses nonanimated tiles except transparent tile zero, which
only self-copies. Full exterior worldscan JSON is identical: 1,041
reachable, 27 exact previously reviewed obstructions, no other
findings. The existing review record changes only its map fingerprint.
No new waiver. The head/feet scanner remains clear; it did not detect
these small foreground details. A permanent targeted regression is
called by the existing Nythera emergency collision suite.

Status: changed and source-verified; **not native-verified, not accepted**.
Full candidate build and in-game traversal of the relevant ground are
outstanding. The incomplete tree issue (#18), other environmental
defects and natural route verification remain open. No Nereth files changed.

## Native interaction rerun #8: fixture failure, not confirmed softlock

[Run 53252059605](https://github.com/YubelPhoenix/alchemy/actions/runs/53252059605),
job 164911430538; source `9f7172f11f391301f47c7cd88a57101d3037c86e`,
workflow `8c54644ed4e17c0c8623d77fd96537bd2d9d0dbf`.
ROM SHA-256 `82ff1e728aacafb2e34a4a6e41071c29589660ab65f62f30d1da81c1dd7fd33a`.
Build and native mGBA host completed successfully. Kalay Sarah and ship
Kraken victory controls passed; both original and settled-input variants
of Altmiller Babi and Suhalla Kegare returned nonzero. The 0.5-second
neutral settle did not change the outcome.

**Actual screenshot finding:** in both failed scene sheets the first A
opens the ordinary field menu, then the watcher enters the Psynergy
menu, chooses Cure and remains at the target-selection screen with
"Your HP is maxed out!". The final warning frames show the same menu.
No expected conversation is demonstrated. As recorded in the native
log, the expected completion flags stayed zero, and the busy flag
remained set with six windows and no dialogue box. This invalidates the
previous interpretation of these attempts as event stalls: no gameplay
softlock is established. It does not establish that either real event
works. The original tests are inadequate.

The actor templates put invisible Babi at (232,160) and Kegare at
(216,184). Both fixtures began 16 pixels south and four walking frames
left a separation of 14.51 pixels when A was pressed. The native
screens show the interaction did not select the actor. The next
diagnostic must approach within the actual talk radius, verify the
target and detect FLAG_MENU_OPEN before advancing dialogue. A menu
open is a fixture/input failure, never proof of event start or stall.

[Artifact 18447147132](https://github.com/YubelPhoenix/alchemy/actions/runs/53252059605/artifacts/18447147132),
two-day retention; downloaded and inspected, ZIP SHA-256
`91fa3d4046312af2871dfd5ad4a0b06e6602dd484724172c6c951e06f70428d0`.
Relevant screenshot names:
`weyard-altmiller-babi-meeting.png`, `weyard-suhalla-kegare-road.png`,
and both corresponding `-warning-frames.png` (including settled variants).
No acceptance or tracker closure promoted.

## Native follow-up — run #10, 2 January

The [combined native candidate](https://github.com/YubelPhoenix/alchemy/commit/d2b5bb7e142443aae96933bf98960df95319c804)
includes the **identical** reviewed Nythera map blob
`b2bdecd687825a4443601567507fa1a1e2040f22` (eight flat detail moves
and six isolated copied-tree fragments removed). No other gameplay change
to Nythera. [Run #10](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764)
built the ROM and passed the source collision gates (all ten Nythera
areas) and the independent Nythera mGBA walk step.
[Evidence artifact](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764/artifacts/18449075242)
SHA-256 `ff861c92546ea16a123470dc73f43b28ffd695e708d13148d55ceb81fff80a02`;
ROM SHA-256 `00b0f26c19161a9a2f6638c50bbb13b3b5703d504d3992dd33514faad9c1bf12`.

All 9/9 diagnostic lanes, ranging from the upper terrace to the south
waterfall, moved 13.51 pixels with physical directional input at the
expected native ground height and zero lateral drift. For each lane,
21 installed map metatile IDs matched the exact candidate both before
and after movement. Inspected all nine screenshot pairs: no unexpected
art loss in the sampled areas. Combined job was non-green due solely to
an unrelated Altmiller dialogue-box warning; both actual talk progression
flags completed.

This is scoped runtime evidence supporting the **specific** layer and
fragment corrections, not acceptance of the entire Nythera village,
all interiors or natural progression. The remaining shoreline/tree
quality and author review stay open. The map branch is still isolated
from main. No new waiver or Nereth change.
