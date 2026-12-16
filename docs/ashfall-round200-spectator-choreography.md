# Round 200 — spectator choreography diagnostic

Candidate `931415df218ce27a773b8b18d1f5da57a4a81477`, based on Round 199 `4103e11d14`. Diagnostic only. Resumed the uncommitted Round 200 changes and independently checked their saved native traces, source diff and captures before checkpointing. No production runtime merge.

## Changes
- Opening camera eases to yaw 0x4000, 105% zoom; Heart advances from z +56 to +36 while Ash Jenna stays at -56. Native trace confirms the target is reached by frame 200.
- Front-arc shots at yaw 0x3800 and 0x4800; anticipation hold at 125%, then neutral action axis. Meltdown and Avalanche retain their native action effects. Heart has a 24-frame additional damage-pose hold and recovery before retaliation. Closing shot pulls back to 100% and holds 120 frames before fade.
- Still a hardcoded two-action diagnostic, using existing battle music/background. No finished interruption, authored dialogue, music synchronization, native dodge, climactic third exchange or real Eventforge scene yet. No Assetforge art changes; Claude's Battleforge schema remains isolated at 81b8d2fedc. Actual story consequence, asymmetric facial details and every pose need verification.

## Native results
- Candidate ROM SHA256 `188c3ff953e1d7c739d4275f9e426edc359a92a3c78e1ac47faa5f4c87109b3d`, ELF SHA256 `b4bc544b2cb6fb5c3f56f92fc06e1d557d5811ca2308bccfbe93b01400028692`. Build and overlay checks passed in recovered run.
- Two saved independent mGBA traces are byte-identical. Heart HP 6500→6258 at sampled frame 340, Ash Jenna 9999→9858 at frame 760. Mode cleared and result 1000 at frame 1090 (~18 seconds). Sampled player-unit hash, party order and coins unchanged from frame 60 through exit.
- 103 paired actor samples, 102 with distinguishable screen-left positions; all 102 have the expected opposite matrix signs. One initialization sample has no distinguishable positions. This is a structure-based sample, not verification of every displayed frame, silhouette or mirrored anatomical detail.
- Native contact sheet and sampled GIF show the approach, attacks, recovery and closing tableau. Avalanche still obscures part of the battlefield; some camera frames place actors near the edge. GIF sampled every 20 emulator frames, no audio. Not an approved release scene.
- Real Eventforge return, normal-battle regression and generalized runtime interface remain untested. No natural campaign playthrough or Claude-reserved edits.

## Next
Build one complete narrative duel with a real reversal, deliberate dramatic pauses, authored music cues and a consequential aftermath; verify framing and asymmetry before the second duel. Maintain balanced non-duel development as well. Diagnostic bundle requires Round199 diagnostic commit; active continuation is separate. No push or main merge. Evidence excludes ROM, ELF and saves.
