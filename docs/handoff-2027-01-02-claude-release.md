# Ashfall release stabilization — Claude handoff, 2 January 2027

## Read first

Ashfall is content-complete. Feature freeze: no new content, locations, quests,
characters, mechanics, or ending changes. The author stopped his own playthrough
after Mia joined. Do not restart it until the candidate is safe. Prioritize his
**42 original observations** in `docs/author-notes-vale-to-mia.md` (the 42nd
observation was added Jan 1) over incidental watcher warnings. Use the upgraded
production forges and actual mGBA 0.10.5, not legacy approximations. Native
diagnostic starts are not a continuous playthrough; source/host/compile checks
are not native or author acceptance. No new waiver unless independently
justified by visible evidence and the existing approval procedure.

## Exact branches and commits

| Ref | State |
|---|---|
| `main` | `56352ea1ac0eef0ff1135a1bc5faff39194f1558`, deliberately fast-forwarded from `184d6d30c86e2478da6cc706f546dc23db639587` (green #518). ONLY the verified Nythera ground detail/fragment map & forge, approval hash, permanent tests, Altmiller 22 companion speaker-window flags, tracker/STATUS and QA receipts; 10 files. No Nereth/ending changes. |
| `weyard-verified-release-slice` | same `56352ea`; exact recovery/integration slice. |
| `weyard-nythera-ground-layer-review` | `157ada65a8038bfe20f2ccabd6258a27f8cd8ac9`; exact isolated Nythera package, integrated. |
| `weyard-late-campaign-review` | `7dc9eb82e8411407e5bfc088f195342e1933a06a`; cumulative QA/scene candidate, not merged wholesale. Native #12 running/queued as of handoff. Based on pre-integration main; reconcile overlaps, not blanket cherry-pick. |
| `weyard-qa-evidence-20270101` | evidence/tracker branch; `d44535f1529804eb4bd0f26973d13961155aec6c` reconciles 72 tracker entries without promoting any release state. This handoff is appended to that branch. |

**Main official build [#519](https://github.com/YubelPhoenix/alchemy/actions/runs/53321280463) is in progress, checker [#86](https://github.com/YubelPhoenix/alchemy/actions/runs/53321280493) passed.** Check final result before further integration. Last fully green official build remains #518 on 184d6d30 until #519 completes. STATUS correctly says the last verified integration checkpoint rather than prematurely declaring #519 successful. Once green, regenerate `STATUS.md` from the actual canonical tracker after updating integration evidence. If #519 fails, inspect exact steps/logs and only repair the implicated source; do not pretend main is green. The prior baseline remains reachable.

## Completed work and evidence

- [Evidence ledger](https://github.com/YubelPhoenix/alchemy/blob/efdaea18796d0f4c97be47b207827cd2252346d2/docs/qa/weyard-native-evidence-2027-01-01.md)
  (also included on main). It includes the complete original-note triage, exact
  run/artifact IDs, build/ROM hashes and historical failures. Follow it, not an
  outdated STATUS entry or a prior handoff claiming a scene was seen.
- [Original 42 notes](https://github.com/YubelPhoenix/alchemy/blob/c41341bf842fc68b0b54ac5c9b584c7572e25209/docs/author-notes-vale-to-mia.md);
  [emergency audit through run #6](https://github.com/YubelPhoenix/alchemy/blob/c41341bf842fc68b0b54ac5c9b584c7572e25209/docs/weyard-prerelease-emergency-audit.md);
  [prior Tuesday plan](https://github.com/YubelPhoenix/alchemy/blob/c41341bf842fc68b0b54ac5c9b584c7572e25209/docs/tuesday-5-january.md).
  Current freeze and documented evidence supersede older content-development goals.
- [Run #3, 17 scenes](https://github.com/YubelPhoenix/alchemy/actions/runs/53221373084):
  10/17 clean, 7 findings groups; Bilibin later passed; Aerie height findings,
  Vault's chest/urn/reward choreography remain open.
- Runs #4–6: Hama route reached free control and Ivan's permanent Reveal
  absence-before/presence-after ID 144 demonstrated; Xian north/south,
  Altin fallback and Hydros, Alpine Crossing, Lamakan Manticore return,
  Fuchin pair/Ape, Mogall victory completed diagnostically. Latest main does
  NOT contain every cumulative candidate change; inspect exact diff.
- Five Nythera input-driven walking PP lanes (village + four facility
  rooms): every 96 px +1 PP for all seeded depleted party members, idle
  recovered none. Still need other new dungeons and Djinn recovery.
- [Run #10](https://github.com/YubelPhoenix/alchemy/actions/runs/53254960764):
  Suhalla and invisible Babi entered actual handlers after actor-aware
  approach and full 8-frame turning; old stalls were invalid diagnostic
  contact/menu setups, not proven game stalls. 9/9 Nythera actual walking
  lanes at expected height, 21 exact native metatile readbacks before/after
  each; scoped flat detail / six copied tree fragment repairs verified.
  No blanket village acceptance.
- [Run #11](https://github.com/YubelPhoenix/alchemy/actions/runs/53256112087)
  ROM SHA256 2e2b924a35e9279edc85520fc0a6b29385324aa19db77991d73876a102a9a386,
  artifact 18449026712 SHA256
  dcdfbe9d9f919f9f9399e4935825f7789621ad01d234975090c3e4e2c7a73286.
  23 route tests, 8/9 watcher cases, 2/2 physical entry checks. Altmiller
  three previous speaker overlaps corrected, no warnings, flag set, free
  control. Kalay/Suhalla/Kraken clean repeat. Lalivero captain flags set,
  not visual pass (end field black); downfall farewell completed flags,
  six native warnings and persistent black field. Venus exterior Mystery
  actual battle entry, **not victory**. Both Nereth gate knowledge
  outcomes passed with expected flags and five speakers under the existing
  narrow facing allowance; physical open portal reached EndlessStair,
  post-Venus closed portal stayed in ruins. No ending or Nereth regression
  claim.

## Latest candidate work — HOLD until native #12

[Run #12, exact source 7dc9eb82](https://github.com/YubelPhoenix/alchemy/actions/runs/53321547612)
has 14 diagnostic scenes plus both physical gate probes. It reuses old
proven starts, changes no diagnostic allowance, extends Lunpa limit to 420s
to distinguish a long scene from a true stall, and checks for prolonged
dark field in Lalivero dialogue as well as a visible final field (text UI
alone is not proof of field rendering). The build has a conservative
140 MB artifact storage guard and 8 MB evidence-only artifact ceiling;
do not disable these. Artifacts expire two days from creation; download,
hash and inspect before expiry. Archive receipts or compact evidence
without distributing ROM/save binaries.

Four C files and permanent tests only in this new gameplay batch:
- `a07eb39e` Lalivero: engine source proves backdrop Finish sets palette
  target to original backdrop (black) and Start resets only current,
  leaving interpolation target black. Explicitly restore
  `PaletteFade_SetTarget(PALETTE_TINT_NONE, PALETTES_ALL)` before all four
  local reopens, including departure fallback; current color code reapplies
  ambient town lighting when target is NONE. Same initial map entry,
  same text, choices, state, item handoff and story. Wider Garet/Ivan and
  guards (24 px); target source map row 164 swept route test passed locally
  for the identical geometry before push. Iodem bottom, Mia above.
  Native result required. Black Orb 22/25 overlap is an intentional
  held-object choreography candidate: inspect real rendered frames after
  fade restored. Do not change the animation just to suppress a warning.
- `d3d9904a` Hama northern-position speaking windows in the remainder
  of Feizhi's arrival; 10 source calls -> bottom band. Preserve learned
  Reveal after the lesson and repeat actual before/after ability readback.
- `ee34c37e` Lamakan optional sighting: use explicit opposing box band
  based on Ash's actual safe spawn Z relative to leader. Only this
  sighting, not the Manticore finale. Run #7 established real flag/control
  and one speaker-covering warning.
- `a322107b` Suhalla Gate victory: Garet turns toward Mia before both
  speeches; no combat or route flag changes.
- `d1ecfa30` adds two source regressions, bringing total to 25 on
  the diagnostic branch. Main has only its original regression suite
  plus Altmiller regression; no tests requiring unmerged source were
  added there. CI native artifact and complete static tests are pending.

Verify build and each scene separately. If only Black Orb item
choreography remains, use focused frames and a narrowly documented
exception if justified; no blanket suppressions. If any unrelated
warnings appear, hold those changes. The official main build is a
separate test from this candidate audit.

## Work remaining, in order

1. Verify #519 and #12. Correct new fail/warnings only after exact source,
   current blob and native image/flag evidence. Preserve all prior reports.
   Integrate safe individual commits/slices into main, including remaining
   known verified Bilibin/Fuchin/Altin/Mogall/Tolbi etc as exact file/hunk
   comparisons permit. The cumulative branch includes unresolved Aerie,
   Vault, Hama, and dialogue edits. Never merge it wholesale just because
   compilation passed. Be careful with tracker merge (one canonical
   tracker). No conflict cleanup by wholesale theirs or replacement.
2. **Original 42 notes**: proof across actual early-game progression
   (Felix visible before first speech, Dora dawn/Hammet night,
   Goma/Mercury excluded lighting, consistent Kolima sections and
   barricade lighting, Whirlwind prompt Isaac portrait, Laurel hint,
   Tree skit gated after knowledge, Sarah after Vault face and dialogue,
   Mia/Alex clan not apprentice everywhere, Jezera's Bilibin reason and
   daylight/vigil, Ash Jenna question & Garet/Ivan agency).
   Repair remaining substantive dialogue under freeze, not new scenes.
3. Alderwatch nine static collision gates (725 reachable exterior;
   author-approved exact 3 roof cells) still await native walkthrough,
   8th house/door, terrace false elevations, armor counter, Aja well
   departure. Nythera all ten static gates preserve exact 27 reviewed
   obstructions, five PP probes and nine scoped repaired lanes passed;
   inspect all tree canopies, pool shoreline, inn, meeting house three
   residents, all facility wall/water fixes and puzzle path in native.
   Northern Waystation four static gates passed; native inn scale,
   exterior/interior and warmth visual review remains. No map waiver.
4. Vault remaining chest/urn/item choreography and Aerie fade-time
   height vs real jumps, Lamakan, Tolbi docks (height+crowding),
   Tolbi soldiers (wrong diagnostic contact, do not change scene until
   entered actual handler), Lunpa Toadonpa aftermath (14 earlier findings,
   source wall path and precise native review; extended test #12),
   later Weyard through Babi/Venus. Native actual battle win/loss/retry
   and path progression, not just seeded post-victory scenes.
5. Native PP for all encounter-bearing new dungeons + Djinn recovery;
   verify time-of-day and combat tuning with measured level/stats,
   not speculative buffs. Compare Garet Ember Burst and Ivan early
   damage against known original baseline. Confirm eight-move boss
   access/guard/psySeal and campaign vs arena, only balance repairs
   warranted by evidence.
6. Protected Nereth regression (no further content/story/ending changes)
   only after Weyard. Gate tests are not whole Nereth regression.
   Use existing catalogue's Nereth scenes and actual native battles
   / continuous path. Keep author-approved doors, ending, party and
   structural canon protected.
7. Reconcile `docs/ashfall-master-tracker.json` and regenerate `STATUS.md`
   using `python3 tools/qa/tracker_report.py` and `--check` per current
   help. No new acceptance states from diagnostics, no status counter
   inflation. Official build green, permanent source/native regressions,
   safe release candidate and a precise list of open author review
   items. Author's playthrough remains suspended until safe.

## How to use the upgraded tools

Inspect checked-in help/docs/CLI for actual versions. Core commands:
`python3 tools/qa/test_weyard_live_routes.py`,
`python3 tools/qa/test_nythera_emergency_collision.py`,
`python3 tools/qa/collision/approve.py <scene names>`; use the existing
production Eventforge routes and clearance checks, map graphics viewer,
collision Worldscan and approval book, Narrativeforge/effective dialogue
catalogue, and Watch `tools/ashfall_devkit/watch/scenewatch.py`.
Use native headless mGBA 0.10.5 runner via official workflow or local
complete checkout, the verified diagnostic save fixture as identified
in workflow; `fresh` versus saved starts, target actor slot and
facing, require expected completion flags/exit and actual return of
control. Do not bypass loader clears globally. Preserve exact ROM
hash, source hash, screenshots, and physical input/probe logs.
Check ordinary source branch and official workflow; diagnostic workflow
is bound to the exact source baseline with explicit diff guards.
The working repo did not have a full current compiler checkout in the
agent's shell; CI provided real build/native mGBA evidence. Claude should
use his full checkout to accelerate final verification. Avoid remotely
building unrelated source or using old local assets instead of current
source; do not download or publish unsupported ROM/music.

Author: Raven. Time budget target Tuesday January 5, 2027; release
quality over deadline. Keep reports short, continue actual fixes first.
