# Campaignforge, milestone 1 (Claude, Dec 8)

Campaignforge is the existing native runner (`ashfall_runner.py`, `campaign_chain.py`) made fast and reusable.
It is not a new tool. Every scenario in `scenarios/` and every chain in `chains/` runs unchanged.

| Capability | How | State |
|---|---|---|
| Accelerated native emulation | `--backend headless`: libmgba 0.10.5 through `headless/mgba_host`, no window, frame-exact game time, unthrottled | native in CI |
| Parallel runs | headless sessions share nothing: no display, no port | native in CI |
| Recorded routes | a passed headless run writes `route.json`; `--replay route.json` plays it back | native in CI |
| Natural checkpoints and recovery | `campaign_chain.py --library DIR` keeps every native-save handoff; `--resume` starts after the furthest matching one | native in CI |
| Evidence registration | `evidence_register.py RUNS` → `evidence-index.{json,md}` against the tracker's ids | in CI |
| Dialogue and battle handling | the runner's existing steps: `free` (dialogue detector), `until`, `fight` and `battle_checkpoint` (battle controller and readback) | as before; headless verified on dialogue, battles not yet |

## Results (CI run 48188997490, commit 2f85865c01; ROM e824d3bc…, ELF 9c2fd15d…)
All starts are natural (blank cartridge), with ordinary controller input only.

**Vale prologue, single scenarios**

| Scenario | Game time | Headless | Recorded inputs | Replay |
|---|---|---|---|---|
| natural-opening | 903 frames (15 s) | 0.5–0.7 s, passed | 28 | passed |
| natural-storm-exit | 3157 frames (53 s) | 1.4–2.0 s, passed | 110 | passed |
| natural-storm-menu-save (native menu save) | — | passed | 182 | passed |

- Parallel runs reproduced the same frames, positions and results as serial runs.
- The Qt/Xvfb runner could not start in CI ("no GDB stub on port 2345"), so the baseline is real time. The Qt
  runner is throttled to the game's speed and cannot be faster than the frames above.

**Second section: natural chains through the storm night to Garet joining**

| Chain | Segments | Native save handoffs | Wall time |
|---|---|---|---|
| storm-native-save | 2 | 1 | 3.2 s |
| storm-east-path | 2 | 1 | 3.7 s |
| storm-garet-join | 3 | 2 | 6.0 s |
| storm-garet-join, `--resume` | 1 run, 2 cited | from checkpoint 001 | 2.3 s |

Each chain starts from a blank cartridge, saves through the game's own Pause menu, power-cycles and Continues
from that cartridge. Four checkpoints were kept in the library.

## Using it
```
# one scenario, headless, records route.json when it passes
python3 ashfall_runner.py scenarios/natural-storm-exit.json --backend headless --rom ROM --elf ELF --out runs/x
# play the recorded route back (fails at the first difference; failure_kind: route)
python3 ashfall_runner.py scenarios/natural-storm-exit.json --replay runs/x/route.json --rom ROM --elf ELF --out runs/x-replay
# a natural chain that keeps checkpoints, and a rerun that resumes from the last one
python3 campaign_chain.py chains/storm-garet-join.json --rom ROM --elf ELF --out runs/garet --library ~/cf-library
python3 campaign_chain.py chains/storm-garet-join.json --rom ROM --elf ELF --out runs/garet-2 --library ~/cf-library --resume
# index everything for the tracker (never edits it)
python3 evidence_register.py runs --link natural-=vale --link 'Blank cartridge=vale'
```

## Offline install (no network)
The headless host needs cmake, a C compiler, and zlib and libpng development files.

From the CI artifact `evidence-campaignforge-bench-<commit>` (Actions, retained 14 days), take `offline/`:

| File | SHA-256 |
|---|---|
| `mgba-0.10.5.tar.gz` (the exact libmgba source) | c2bc17c6eb2b455bdcb9ef77a4d8b1ab2184b48268cb9111a07ac235490897a3 |
| `mgba_host` (built on Ubuntu 24.04; needs libz, libm and libc only) | 9409c98ca5fcbbbf5ee12f0682966b3080cc988d36cf3b8dee709c127ba12671 |

```
make -C tools/ashfall_devkit/runner/headless MGBA_TARBALL=/path/mgba-0.10.5.tar.gz \
     MGBA_SHA256=c2bc17c6eb2b455bdcb9ef77a4d8b1ab2184b48268cb9111a07ac235490897a3
python3 tools/ashfall_devkit/runner/headless/test_headless.py     # needs out/mgba_host
```
Or copy the prebuilt `mgba_host` to `tools/ashfall_devkit/runner/headless/out/` (or set `ASHFALL_MGBA_HOST`) if
your glibc is 2.39 or newer. Otherwise build from the tarball.

## Rules kept
- **Starts:** natural, existing-save and diagnostic starts stay exactly as the scenario declares them. Replay
  does not change the start. A route recorded from a diagnostic start stays diagnostic evidence.
- **Replay** sets nothing but the key register. It compares the state after every step with the recording and
  reruns every `expect`. Its evidence says "recorded controller route replayed".
- **Checkpoints** are only native cartridge saves earned by a chain:
  - They are used only for the same plan, ROM, ELF and earlier segments, with the save hash checked.
  - A resumed report cites the checkpoint and the run that earned it.
  - Savestate handoff stays forbidden.
- **Failures are kept:** runs, chains and indexes record them. The index closes no assignment.

## Known limits
- **Battles are not yet exercised headless.** `fight` and `battle_checkpoint` use the same read-only reads, but
  the next check is GPT's field-battle fixtures on the headless backend.
- **A changed ROM can break a route.** The replay then stops with `failure_kind: route`; rerun the live
  scenario to record a new one. Routes are bound to their scenario; a ROM change is allowed but flagged.
- **`pass457-storm-west-waterfall-route` needs `original.sav`,** which is not in the repository.
- **No same-machine Qt comparison yet.** GPT's local Qt runs are the baseline.
- **Linking:** the evidence index links by the scenario's own `assignments` field, a `--link` prefix, or the
  assignment id as a name prefix.

## Recovery
Every change is on `claude/campaignforge`. The runner without `--backend headless` or `--replay` behaves as
before. `--library` and `--resume` are opt-in. Reverting the branch's commits restores the previous runner.

### Replay coverage and visual checkpoints (R282)

Replay preflight requires all scenario boundaries in order, the expected reload-session count, a complete bounded controller timeline and the recorded start contract. Replay rechecks `expect`, `until`, reload and checkpoint conditions; remembers read-only item/coin baselines. Explicit `shot` steps recorded by the headless backend carry decoded native 240×160 RGB fingerprints. Replay captures a separate PNG and marks each checkpoint identical, changed or unverified. Pixel changes require review; they do not automatically mean a gameplay regression, and identical pixels are not author approval. Legacy route files without visual hashes remain visually unverified. The report's replay coverage is separate from natural or visual acceptance. Native save-step contents, battle outcomes and every specialized step's side effects are not comprehensively revalidated by replay yet.

## Paired diagnostic checkpoint archives (R313)

`paired_checkpoint_review.py PLAN FIRST SECOND --out NEW_REPORT` independently
checks two archived diagnostic `review.json` files and all named native-size PNG
checkpoints against a pinned plan: exact ROM/ELF and report identities, ordered
checkpoint names and frames, controller masks, complete step receipt indices,
battle entry/outcome and explicit expected state. It compares all resulting
checkpoint state, PNG and decoded-pixel hashes, controller events and step
receipts, except the battle's nondeterministic host elapsed seconds. It never
runs an emulator, accepts a save, or promotes an archived comparison to a live
Director/native/visual gate. `docs/round313-evidence/Paired-Checkpoint-Plan.json`
reproduces the R312 isolated diagnostic archive with its two extracted session
directories. Plan fingerprints were derived from the archived reports; a passing
comparison is integrity/consistency evidence, not independent proof of provenance.
