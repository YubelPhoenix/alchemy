# Acceptance library: earned Goma Cave checkpoints

Moved from `docs/acceptance/library/` on the integration line (Round 124 + Claude reconciliation, PR #23), because
the storage policy (`docs/ashfall-development-policy.md` section 7; validate-ashfall-dev.yml) keeps saves out of
the main source. Bytes are unchanged: `SHA256SUMS` matches the hashes recorded in the evidence files.

Fetch: `git fetch --depth 1 origin ci-fixtures && git archive FETCH_HEAD acceptance-library | tar -x`, then
`(cd acceptance-library && sha256sum -c SHA256SUMS)`.

| Save | sha256 | Added in | Metadata |
|---|---|---|---|
| `goma-cave-entrance-east-pillar-approach.sav` | `3930680b14f11cf5…` | `715d251f94` | docs/acceptance/earned-checkpoints.json, docs/ashfall-pass459-round40-evidence.json |
| `goma-ivan-rejoined.sav` | `825a034718c6ed10…` | `751c2fcbb9` | docs/ashfall-pass459-round39-evidence.json, docs/ashfall-pass459-round40-evidence.json |
| `goma-ivy-cleared.sav` | `a1b3e83fe07ba33a…` | `d2d5974dc8` | docs/ashfall-pass459-round40-evidence.json |
| `goma-lower-passage.sav` | `ca887043f6227e83…` | `e27c266553` | docs/ashfall-pass459-round41-evidence.json |
| `goma-stream-entry.sav` | `5de5079c24db5159…` | `d2d5974dc8` | docs/ashfall-master-tracker.json, docs/ashfall-pass459-round40-evidence.json |
| `goma-stream-post-battle.sav` | `469c6317e20a583e…` | `e27c266553` | docs/ashfall-pass459-round41-evidence.json |
| `goma-stream-south-trail.sav` | `2f29134b4fa277d7…` | `e27c266553` | docs/ashfall-pass459-round41-evidence.json |
| `goma-stream-west-bank.sav` | `d646e12ee45e0d94…` | `e27c266553` | docs/ashfall-pass459-round41-evidence.json |
| `goma-stump-cleared.sav` | `2d1ea99d1b027577…` | `d2d5974dc8` | docs/ashfall-pass459-round40-evidence.json |

`goma-cave-entrance-east-pillar-approach.sav` carries its full lineage (ROM and ELF sha256, every natural segment)
in `docs/acceptance/earned-checkpoints.json`; the others are recorded in the Pass 459 Round 39-41 evidence files.
