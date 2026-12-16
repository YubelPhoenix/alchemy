# Ashfall — Pass 459, Round 283: Forge Director

Base `464011172344dadb9bdf276dfaf37b5a0c00c21f`; tested tool commit `e7ef8fe06b29beab4791a86c26df691085827196`. Author content freeze remains in effect. The Director pins the original pre-modernization R267 games tree (`6035e1b89aa7836903e2976dcd7ac11c5a0f9f29`). Exact same games tree at baseline, tested commit, and after the run. No remote operations, main merge, new game source, or Claude reserved work changed.

## Implementation
- `tools/ashfall_devkit/forge_director.py` orchestrates existing Forge Review typed adapters with a schema-1 directed acyclic workflow. It rejects missing/duplicate IDs, cycles, unknown prerequisites and extra arbitrary command/receipt fields; gate stages must follow their required upstream checks. A failed or unverified stage blocks dependent stages, not independent ones.
- Clean-source preflight and frozen games-tree identity required. Rechecks commit, tracked diff, untracked state and adapter-declared artifact hashes throughout execution. Conflicting hashes or changed inputs invalidate affected recorded passes and block subsequent work. Outputs require a new path outside checkout. Not a complete transitive resource dependency scanner, filesystem sandbox, or proof of semantic linkage.
- Explicit editor registration, native, visual and author gates remain unsupported live adapters. No cached success receipts or automatic acceptance; no full-pipeline success exit yet. Static pass/failed/unverified/blocked states retained with actual adapter evidence. Pipeline exit 1 failed, 2 unverified.

## Live diagnostic workflow
`python tools/ashfall_devkit/forge_director.py docs/round283-evidence/Director-Manifest.json --out /mnt/data/round283/Director-Review.json --timeout 45` (existing detached R267 map build at `/tmp/r267-final/map`; not a freshly generated disk build). Exit 1, pipeline failed. All six static adapter kinds and all four deferred gates present. 36 input-hash entries across adapter results; zero changed inputs, clean before/after source, no preflight problems. Independent feature samples, not one linked playable region.

- Capital map: failed. Actor anchor (15,26) blocked/outside/isolated; Forge QA independently reports one lost `tolbi_dome` footprint cell at (13,4), while Map Factory disk check reports zero damaged prefab cells. Different review measurements retained, not reconciled; density and aligned fronts remain review-required. Editor gate blocked.
- Hollow Crown puzzle: static pass, not natural clue acquisition or native gameplay.
- Aja docks scene: static pass using existing Eventforge check, not native camera visibility.
- Rite Warden tactical contract and allocation: static pass, not engine AI or combat balance.
- Varethia region: unverified, ordinary world contact actor budget and missing reciprocal records remain blockers; no geography changes.
- Alderwatch collision: unverified, 86 unclassified static candidates, zero missed known findings. Not 86 confirmed defects; no alteration to author acceptance.
- Native diagnostic, visual and author gates blocked by upstream dependencies. No native ROM built or run.

## Regression and scope checks
- `python -m pytest -q tools/ashfall_devkit/test_forge_director.py tools/ashfall_devkit/map_factory/test_forge_review.py` — 36 passed (22 new Director cases, 14 existing Forge Review cases).
- Extended selection additionally includes `quest/test_progression_review.py`, `scene/test_shot_review.py`, `battleforge/test_tactics.py`, `worldforge/test_region_review.py` — 92 passed, includes the 36 above, not 128 unique tests.
- Tracker check, diff whitespace and frozen games tree parity pass. Full CI, native Ashfall build, editor and replay integration, exhaustive dependency closure and visual acceptance remain outstanding.

Next modernization candidate: Visualforge, using Campaignforge decoded RGB checkpoints rather than duplicating the replay backend. Subsequent Narrativeforge, Environmentforge, Progressionforge and Saveforge capability inventory remains open. No resumption of content development.
