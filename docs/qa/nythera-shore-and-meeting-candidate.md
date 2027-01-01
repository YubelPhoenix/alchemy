# Nythera source-only candidate (1 January 2027)

Base: 67d800ab10eff25061b9554f8d44b091f9d80b5c.

## Exterior shoreline (a regression introduced by the new rounded shore)

The earlier author review covered exactly 27 tree/root/canopy and bridge rail obstructions. The new art made (16,28) and (18,29) fully visible flat grass, but kept the old water collision, and the approval book included both under the earlier 27-cell review. These are two new false walls, not approved tree or bridge cells.

- Behavior changes from ff to 0 at precisely those two cells. Metatile, height, priority and every other cell stay unchanged. The shoreline script carries the same correction. No other walking changes.
- The isolated latest-source terrain scan applied the actual eight scene entrances and the current core/sim/edgescan/terrain and hidden modules: 1,039 -> 1,041 reachable cells; exactly two added, none lost; 29 -> 27 phantom hits at the worldscan threshold of 90%. This is exactly the original author-reviewed set. No same-height wall, directed edge, slope, hidden-layer finding or walk-off edge. The seven reached event IDs and all existing different-height boundary findings are unchanged.
- A regression asserts that the two visible shore cells are walkable. It fails on the incoming behavior ff.
- Correction scope: not the reported tree/stray-layer problem (#14/#18); those remain open until actual in-game traversal.

[Source render / collision comparison](nythera-shore-collision-comparison.png).

## Meeting house (#16): changed, not seen

- Existing carpet narrowed to three tiles with a continuous teal border; it stops inside the room, clear of both pairs of benches and the entrance. The front wall reuses the existing masonry cap/face, and the open entrance has a light stone threshold made from the existing floor texture.
- No furniture, NPC position, exits, movement behavior, height, or priority bits changed. The finish script is deterministic and idempotent, with guarded metatile layout and unused palette bank.
- Isolated actual terrain model: 156 reachable cells before and after, no blocked-floor finding, hidden actor, directed edge or slope. All three resident anchor cells and the existing exit area remain reachable.
- Source picture only, not mGBA footage. No author acceptance.

[Before and after source render](nythera-meeting-house-comparison.png).

## Release gate

Run full collision approve externally from a complete candidate checkout; the approval record only carries forward the exact 27 previously reviewed obstructions. Run all six handoff source suites, official CI, and native traversal before promoting. No branch/main movement until those gates pass. Northern Waystation and native tree review remain open.
