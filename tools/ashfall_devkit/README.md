# Ashfall local development kit (Claude batch 4)
Imported from `Ashfall-Runner-and-Generator-Fixes 3.zip`, based on Pass 245. The quest and scene examples and their older patches are disposable test fixtures, not campaign updates; never apply stale example patches to the live tree. Regenerate plans against the actual target checkout. Original README evidence is historical and not necessarily current.

Run generator tests with `ASHFALL_TREE="$PWD" python -m pytest -q tools/ashfall_devkit/{quest,scene}/test_*.py` from the repository root. Runner uses the `--rom`, `--elf`, `--appimage`, `--base-save`, `--out` paths explicitly; the original save fixture is in the recovery package, not source history. The upstream default isolated network mode requires permission to create a network namespace. In environments where this is unavailable, `ASHFALL_SINGLE_SESSION=1` opts in to one sequential local session with GDB on port 2345. Never run multiple sessions or reuse a port in that mode. The Xian scenarios are diagnostic screenshot checks, not whole quest tests. Neither uses memory writes during the steps. Do not equate diagnostic initial conditions with a natural campaign run.

Current limitations: quest generator rejects conditional multi-row NPC triggers, Mind Read and battle steps; scene generator reuses source map art and has no original geometry generation; audit generated music and native overlay growth before campaign integration. Full dialogue exit, natural starts, and runtime resource profiling remain open. No example content has been added to the campaign.


## Collision, reachability and traversal tools
`tools/qa/collision/` extends the map viewer (`tools/qa/map_graphics`) and this runner: visual collision editor (`ashcol.py serve`), artwork-vs-collision audit, native reachability graph, mGBA traversal tester that reads live actor coordinates, native textbox previewer and the permanent acceptance gate (`ashcol.py accept`). See `tools/qa/collision/README.md`.
