# Repository publication and recovery audit — 2026-12-10

This is a non-destructive maintenance review. It does not update the master tracker, certify gameplay, change branch ownership or authorize branch deletion, integration or release.

## Recovery and integration

| Reference | Audited SHA |
| --- | --- |
| main | `5508cb3c1c23a34a50cf2d2029034721611e309d` |
| dev/integration | `688a071e7236843221ceb881ffdc97edd12f79f3` |
| Latest located Pass 459 recovery (Round 120) | `87758ba597b87c08b9ef33e0161b8f85787e45f7` |
| Round 119 recovery | `1aa99ae44c6264c97a742534c760df8cde3a5b8d` |
| Cumulative bundle prerequisite | `d9c078ed3e413fb0d8f4f5342b702fcf4c14a13e` |

The Round 119 and 120 ZIP archives in the author's Library both pass their ZIP CRC checks. Round 120's cumulative bundle advertises its checkpoint as HEAD and the prerequisite above; GitHub resolves the prerequisite but does not resolve the Round 120 commit at the time of this audit. SHA-256 of Round 120 recovery ZIP: `6cc76cb9e0dd8a6d8b8cef4352e8de4bd6d09744fa8ee14d90dab784f10ad692`. SHA-256 of its embedded cumulative bundle: `e3d96501dadae991b40be5823aa50255583dd9910681e997a9eedb48ac6086b1`. The Round 120 archive's ten final native report files match all ten hashes in its verification manifest (236 recorded steps). These are archived diagnostics, not a fresh run or natural campaign acceptance.

Full bundle restoration could not be completed in this audit environment: Git could not fetch the prerequisite because the container could not resolve github.com. ZIP integrity and the bundle header do not prove complete Git connectivity. A maintainer with authorized Git access should extract the cumulative bundle into an isolated recovery workspace with the prerequisite available, run `git bundle verify <bundle>`, fetch its HEAD into a new local recovery ref, confirm the expected SHA and run `git fsck --full`. Compare with the accepted integration head and Claude's latest independent work before proposing a new remote recovery branch. Do not overwrite or merge any current branch automatically.

## Branch retirement dependencies

Claude reported HTTP 403 refusals for all 24 attempted deletions and a successful recovery-bundle test restore. Remote enumeration still shows 54 branches. No deletion occurred in this maintenance session. PR #19 remains open from claude/integration-setup into dev/integration; PR #20 remains open from claude/worldforge into claude/integration-setup. Both branch names are operational dependencies and must be retained until these PRs are resolved and a new deletion decision is approved. Preserve the 28 protected branches, dev/integration, and main; check active dependencies as well as commit containment. No permission workarounds.

## Documentation link audit

Compared the five proposed documentation files with the exact maintenance tree and remote integration tree using GitHub Git tree metadata. All 43 repository-relative and integration-path link/image occurrences resolve; all nine internal anchor occurrences refer to headings present in the README. No truncated tree results. Third-party sites and badge delivery were not independently tested. These results refer to the audited refs on this date; later changes can invalidate links.

## Asset inventory (read-only)

The assets subtree is identical at the audited main and dev/integration heads. It contains 92 tracked file entries totaling 2,771,840 bytes (sum of file sizes, not Git storage). The largest are heart/aura.gif (1,586,756 bytes) and heart/aura_red.gif (748,832 bytes). The root promotional PNG is 2,388,716 bytes. All are below the existing 3 MB single-file approval threshold.

Four pairs of paths refer to identical Git blob hashes: heart/v2 and v3 cast.png, dash.png and lunge.png; mystery/dash0.png and dash7.png. Git already deduplicates identical blob contents; deleting these paths would not reclaim historical blob storage and could break asset consumers. Preserve every file. This scan does not cover every game asset, historical pack or Git object. Do not interpret the repository's reported size as removable asset bloat.

## Release-readiness review

The draft release v0.9.0-rc.1 is not published. Active development is the accurate public description. The recovered Round 120 tracker log reports 62 assignments, 362 warnings, 186 open location-manifest items and zero release-blocking tracker errors in its development-mode audit. Warnings include historical evidence and stale records; they are not 362 independent confirmed bugs. Open manifest items block location acceptance. Zero development-mode errors is not a release gate pass.

| Gate | Next step |
| --- | --- |
| Exact source baseline | Restore and validate the cumulative recovery, reconcile both developers' work and record the author-approved candidate. |
| Mandatory campaign | Author-owned continuous natural playthrough from Vale to ending; record exact build, failures and saves. |
| Original locations, optional encounters, maritime travel and combat | Each owner closes outstanding acceptance requirements; check visual quality, collision, outcomes, return paths and persistence. |
| Story and assets | Preserve canon, protected dialogue, credits and distribution permissions; verify text, voices, audio, resource budgets and native presentation. |
| Release packaging | Validate the actual selected commit with the release gate, publish only a patch with checksum, exact build metadata and known limitations after approval. |

Proposed gameplay gallery: four original 240x160 mGBA captures were copied from the verified Round 119/120 archive entries, with recorded build associations and SHA-256 provenance, into a separate author-review package. No game ROM, save, binary recovery bundle or screenshot has been published by this audit. These diagnostic captures illustrate work in progress, not the current main build or final release. Choose additional combat and environmental captures only after inspecting actual native evidence for spoilers and quality.

No game source, current canon, tracker, branch refs other than the maintenance branch, release records or workflow safeguards were modified.
