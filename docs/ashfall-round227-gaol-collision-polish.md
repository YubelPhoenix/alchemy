# Pass 459 / Round 227 — Gaol collision and layer repair
Base d3e8011f99. User rejected Round226 footage (signpost/bookshelf intersection,
wall traversal, grate occluding Isaac). No expansion or changes outside GPT-owned Gaol.
Relocated ledger actor from (72,408) to (56,440), retaining its event and index.
`ashcol audit` reported two probable blocked-but-open-looking cells. Artwork review
showed left halves of desks blocked and right halves passable, not invisible walls.
`ashcol edit` blocked right halves (13,4), (4,14), preserving art and shapes.
Seven drain grates and one crack were on priority-1 foreground layer over walkable
terrain. Removed these eight decorations locally; they must be restored as proper
background artwork later, not reintroduced as foreground. Supply generator/spec
omit the offending grate/crack. No shared palette/sheet, gate donors, flags, text,
rewards or other scene changes. Base floor walkability reduced by exactly two cells.

Dedicated collision audit after repairs: zero findings (heuristic static audit,
not exhaustive acceptance). Six ordinary-input targeted native probes passed:
west/central/east/lower supply-wall contacts and both desk halves. Full signpost/cache
route (30 steps, reward once and Save/Continue), closed-gate (4), full inventory (6),
legacy wrong-direction (15) and Mind Read (7) also passed. 11/11 scenarios, 98 steps.
Exact final ROM SHA256 563d7a835328377fde6de2804717a4d7dc2e7010af6fe02bb4bb3c1df0034b21.
Five focused host tests passed; original Round226 map invariants updated only for
explicit authorized repair cells. Native replay from matching ROM and recorded
controller timeline; inspected sampled frames. No claim of complete wall/diagonal
coverage or visual acceptance. Exact wall segment reported by author not identified;
legacy full connected infirmary Force regression remains open, not retested.
No natural playthrough. Main/Claude refs untouched. Tools: Ashcol collision audit,
editor, overlay; Map Factory native source reader/spec; Quest Factory dependency
solver and Eventforge contract via focused tests; Campaignforge headless native
runner. Other forges not run in this focused repair; no geography or combat changes.
