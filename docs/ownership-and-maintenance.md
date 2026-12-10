# Ownership and maintenance boundaries

Navigation note for the author and both developers, 2026-12-10. This summarizes the latest author-provided coordination constraints available at this review, not a replacement for the shared development policy or the tracker. If a later handoff contradicts this note, stop and resolve ownership before editing shared source. The remote integration checkout may lag actual local work.

## Work boundaries

| Area | Coordination boundary |
| --- | --- |
| Mandatory campaign and natural mandatory playthrough | Author-owned; do not make unsolicited edits or overwrite campaign work. |
| Sunken Aqueduct, Ossuary (including formation 405 and Reveal/progression), Northern Waystation collision | Claude-reserved; GPT must not edit pending explicit coordination. |
| Nythera exterior, fog and environment; Worldforge geography, coastlines, beaches and terrain | Claude-reserved. |
| Imported enemy battle depth, pivot and alignment | Claude-reserved. |
| Hollow Roots | Conflicting historical ownership; hold until resolved. |
| Umbral Rift, Blackmere, Alderwatch, Mournhollow, Forsaken Parish, Kalay Survey Cavern, Forgotten Gaol, Forbidden Sanctum | GPT work candidates only where the latest handoff confirms no overlapping Claude or author work. |
| Original character scenes, optional content, combat/equipment outside reserved alignment, ship persistence outside shared terrain | GPT work candidates subject to current ownership and shared-table checks. |
| Shared tables, flags, dialogue, scene IDs, resources, integration | Coordinate before changes; existing flag ranges and protected dialogue rules remain in force. |

Do not treat the absence of an owner field in the tracker as permission to edit an area. Do not alter the 62 assignments or evidence/failure history during maintenance. The older 2026-12-05 collaboration responsibility list and 2026-12-06 tool assignment note are historical references where subsequent explicit author directions have changed responsibilities.

## Repository cleanup safety (author-provided Claude note, 2026-12-10)

- No branch deletion unless the author approves the exact name or listed group; the cleanup audit alone does not grant authorization.
- Keep main and dev/integration, all 28 branches identified as protected by Claude, all unique source/evidence, fixtures and archived recovery material.
- No force-push, shared rebase, history rewrite, or main merge without separate authorization.
- Claude handles approved retirement, with a verified recovery bundle delivered to the author first. Recheck ancestry, heads and operational dependencies immediately before deletion; preserve containers until contained refs have been safely handled.
- Documentation changes stay in reviewable PRs. Do not touch games/, canon, protected dialogue, CI financial/storage safeguards or the tracker.
- Keep canon registry, master tracker and location manifests at their established paths unless a separate coordinated migration updates the consumers and validates the result.

For the initial retirement candidate snapshot, see [maintenance audit](repository-maintenance-20261210.md). It is an audit, not a deletion queue. Claude's broader containment list is not approved for deletion and does not supersede operational protections.
