# Repository maintenance — 2026-12-10

Read-only audit plus documentation-only proposed changes. This is not a gameplay integration or approval to delete protected work.

## Snapshot

- Before maintenance branch creation: 53 remote branches, two open PRs (#19 and #20), both Claude's work.
- `main`: `5508cb3c1c23a34a50cf2d2029034721611e309d`.
- `dev/integration`: `688a071e7236843221ceb881ffdc97edd12f79f3`, 294 commits ahead of main, zero behind.
- The latest local/bundled work may be newer than the remote integration head. Confirm it independently; do not merge on the basis of this audit.
- Repository size as reported by API: 389015 KB. No history rewriting or object pruning proposed.
- Draft release v0.9.0-rc.1 exists; no public release published.

## Branch retirement candidates

Each of the following heads was compared with the remote integration head above and had zero unique commits. This does not establish that a branch name is unused. Claude or a maintainer with Git access must recheck references in workflows, open PRs, local worktrees, bundles, docs and active handoffs; some historical names are intentionally referenced by recovery records. Do not delete if a live dependency exists.

| Branch | Expected remote SHA |
| --- | --- |
| `aja-rear-no-sword` | `1344079db35265207b94186912b81f6ed8ebd055` |
| `ashfall-audio-voice-budget-qa` | `bc309a983e1a8043f593b696b4e16ed670b05f7c` |
| `dev/aja-motion-repair` | `79986762e41e2ce445f60ac992b07036cbc90832` |
| `dev/ashfall-validators` | `d3b0b3eea0f28898a3d5b43b6ff8ff6ef8457412` |
| `dev/pass-214` | `422bf8e8960ccee68e4cce4460f2fb45dc96cd21` |
| `dev/pass-238` | `faf54a8e654d9d809033e1dc3d4806302ab6bb70` |
| `dev/pass-328-main-integration` | `5db727d845b6aa75f40b84a73fdc85889ce72a10` |
| `dev/pass-328-tools` | `489b02085d793ee0d02fb2be0b2a4aeb18d4bd6a` |
| `dev/pass-371-integration` | `7a9e6ef38f349961ecba28a965228b3d8b20661a` |
| `dev/pass-372-map-factory` | `be6bcdf200cc875fadba232a60352688280b8355` |
| `dev/pass-373-aja-motion` | `07d41a665125d490805bed46d961094d0675a5c8` |
| `dev/pass-398-integration` | `9d92bb172454b54762f20a082976f83ceddf7590` |
| `dev/pass-398-quest-factory` | `e1d6de4da818b9011289f4f93fe8e82421734b31` |
| `dev/pass-398-scenarios` | `d0070593a6866fc83d63d517268329d1ed667ada` |
| `dev/pass-405-integration` | `19cbb7da766f9e2c0bae6ab9e8f5c1dfcd243622` |
| `dev/pass-405-scenarios` | `19cbb7da766f9e2c0bae6ab9e8f5c1dfcd243622` |
| `dev/pass-406-townforge-tools` | `d825e0fcc64fb4f8b368e75522ac2be9acb62de8` |
| `dev/tracker-audit-pass456` | `c2ce9a02a280b41798a0d324719364d6138150d1` |
| `fix/pass-328-formation-count-v2` | `e892e12b466d36f081264611fbf99c43b5b28742` |

### Safe execution for maintainer

1. Fetch all remote refs; verify the accepted integration head is a descendant of the audited head. If not, stop and reconcile.
2. Check all candidate heads match this snapshot and use `git merge-base --is-ancestor <candidate-sha> origin/dev/integration`. A moved branch, nonzero exit, active PR, protected ref or outstanding dependency excludes that candidate.
3. Before deleting, preserve the current refs in an external verified Git bundle or push archival tags; confirm the bundle or tags contain the exact expected heads. Do not rewrite history or delete tags. Keep any referenced branch names until their dependencies are deliberately migrated.
4. Only after the author explicitly approves each named branch or listed group, and Claude delivers and verifies the recovery bundle with the author, may Claude retire eligible refs. Recheck remote heads and containment immediately before each deletion; stop on a changed head or dependency. No force-push, shared rebase, unconditional bulk deletion or history rewriting. Keep dev/integration operational.
5. Report each removed or retained branch, reason, and archive location. Verify the integration and main heads are unchanged.

All other branches remain outside the retirement list. In particular retain all `claude/*`, `ci-fixtures`, `archive/ci-evidence-index`, the shared integration branch, main, storage maintenance refs, and every protected historical branch named in the current development policy. Divergent branches can contain unrecovered material, even if a similar feature exists elsewhere. Do not delete them. No branch deletions have been performed by this audit.

## Documentation and ownership

The public README and documentation index are proposed as an independent docs-only change. Existing historical paths, tool-consumed manifests, assignments, evidence and canon are not moved or modified. The older build-policy document describes branches no longer present; index it as historical rather than silently changing the shared collaboration agreement. The current master tracker and policies are on the integration branch. Their ownership assignments must be reconciled with current author-approved handoffs before changes; do not overwrite or reset the live tracker from main.

## Actions and storage

API inventory returned two non-expired artifacts totaling 19,162,918 bytes (about 18.3 MiB), expiring 2026-12-19. They are official IPS build packages by artifact name, not confirmed gameplay acceptance. Preserve both pending a separate release decision; no artifact deletion necessary.

| Main workflow | Finding / next action |
| --- | --- |
| `ashfall-storage-failsafe.yml` | Scheduled/manual storage maintenance; keep. |
| `build-ashfall.yml` | Explicit historical branch allowlist contains retired names. Reconcile with accepted integration strategy before editing. |
| `validate-ashfall-dev.yml` | Main version restricts validation to dev/pass-*; Claude's #19 proposes integration validation changes. Do not duplicate or preempt. |
| `battle-motion.yml` | Main header describes commits to evidence branches and write permission; compare actual steps against shared storage policy and newer integration version before changing. |
| `verify-official-dialogue.yml` | Historical pinned official and upstream commits; preserve as baseline unless deliberately superseded. |

No workflow changes, runs, release publication, artifact deletions, gameplay edits or main merges are part of this proposal. Actual builds and tests are not needed for these docs-only changes; verify links and file diffs instead.

## Next steps

- Review the documentation-only PR before merging anything into main.
- Claude/maintainer executes branch retirement after the above checks.
- Coordinate workflow cleanup and assignment ownership reconciliation on the newest verified shared integration head, not on this older main-derived branch.
- Publish authentic native screenshots only after selecting spoiler-free evidence and recording the tested build. No generated substitutes.
