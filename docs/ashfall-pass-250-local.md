# Ashfall — Pass 250 local candidate

Continued actual working tree from 5d0ce4a (Pass 248), preserving Pass 249's uncommitted changes. No remote operations.

## Content
- Pass 249: Tolbi optional 30-coin supper donation and Kalay lower-drain report reactions retained.
- Pass 250: Ancient Chamber western alcove now contains an expedition warning sign at (72,312). Readable by ordinary talk; its discovery persists independently of Heart's investigation, the original lower-drain report and the guardian fight. It warns of the stone figure and asks players to report changes to Kalay's watch.
- Returning to Kalay after reading the warning and defeating Rift Golem allows a distinct one-time guardian report to the peace-protecting soldier. The soldier says he will notify the crew so they can recover abandoned equipment. Repeat and Mind Read reactions added; no additional item or coin reward, and no new gate on the dungeon. Actual crew movement is not implemented.
- Two allocator-selected flags (0xa6b, 0xa6c); five new messages (11934–11938). Across 249–250, 15 appended messages and three flags. Existing map geometry, all existing text, guardian stats and encounter flow remain unchanged.

## Verified
- Native candidate build succeeded after resuming an initially timed-out build. SHA-256 7d7d6e753c668b765a8714cc8c0283002f2a4dc62575d6d91a549e0716367093.
- Overlay checks: Kalay 5,480 free, Tolbi Docks 22,468 free, Survey Cavern 29,308 free. Existing 812-byte headroom warning unchanged.
- Flag registry exit 0 with pre-existing unnamed-ID warnings. Generator tests 45 passed, one deprecation warning. The earlier eight skips were caused by ASHFALL_TREE not being set; rerun used the actual tree.
- Ancient Chamber diagnostic emulator scenario passed: ordinary input approaches the warning, reads it, and sets warning flag while guardian beaten and report flags stay clear. Screenshot inspected. Not natural progression or save persistence evidence.
- Tolbi diagnostic run reached original passenger and Sarah-list dialogue; earlier screenshots from Pass 249 instead showed the menu. Current attempt timed out before offer/choice or donation assertions. Do not claim donation verified. Low emulator speed (10–14 fps) observed; longer holds helped.

## Outstanding
- Verify Tolbi donation accept/decline/insufficient/repeat/native save and both report branches in Kalay, including Mind Read and post-victory return. No claim of natural traversal through the cavern, natural battle, or save/reload verification in this pass. New sign position was tested with diagnostic start only.
- Alderwatch natural quest/Aja acceptance not addressed in this pass. Continue balanced narrative, world expansion and existing content completion. No changes to main, pushes or GitHub builds.
