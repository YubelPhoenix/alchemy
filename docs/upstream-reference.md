# Upstream Alchemy as a read-only reference

Agreed Dec 8 (Raven, on Claude's recommendation): upstream Alchemy is a **pinned, read-only reference** for
Ashfall. It is never merged into this repository, and nothing is copied from it unless an approved design brief
calls for that specific piece.

## What it is
- Repository: <https://github.com/PascalPixel/alchemy>. Docs: <https://alchemy.pascalpixel.com>.
- Pinned commit: `d2b512611d2aeab7a6ab097ba8372799513cb9f7` (upstream `main`, 2026-12-05, "Simplify modern GCC
  setup").
- Upstream's TLA README states that all six retail editions of The Lost Age compile byte-for-byte from that tree
  (325 scenes, 660 battle formations, all dialogue). The Broken Seal is also fully in C there.
- Measured against this repository's Pass 457 base (`688a071e72`):

  | | Ashfall fork | Upstream (pinned) |
  |---|---|---|
  | TLA assembly files | 2,158 | 73 |
  | TLA maps | 303 | 303 |
  | TBS assembly files | 557 | 58 |

  TLA's maps and art were already here as data; what is new is that TLA's code is readable C.

## Why it is not merged
Upstream re-rooted its history (root commit "Raw clean-room seed"). The fork's `main` and upstream `main` have
no common ancestor, so a merge or rebase would mean porting every Ashfall change onto a reorganised tree. Ashfall
keeps its own history; upstream is read beside it. Nothing is pushed upstream (upstream's own rules apply there).

## How to get it
```
python3 tools/ashfall_devkit/upstream_ref.py            # clone or verify ../alchemy-upstream-ref at the pin
python3 tools/ashfall_devkit/upstream_ref.py --path     # verify and print the path (for tools)
```
The script refuses a checkout at any other commit or with local changes. Moving the pin is a deliberate,
reviewed change to `PINNED` in that script and to this page.

## What it is for, in the order the work needs it
1. **Battleforge:** TLA's multi-action enemy AI, targeting and boss scripts as references when designing fights
   (first: the Sunken Aqueduct guardian). Fights still use enemies Ashfall's engine has; the author chooses.
2. **Eventforge:** TLA's event scripting (camera, actor choreography, emotes, timing) as staging patterns (first:
   Aja's Altin relief ambush).
3. **Dunforge puzzles:** the quest solver's Psynergy rules read from the decompiled field code, starting with
   Psynergy The Broken Seal already has; TLA field Psynergy only where a brief asks for it.
4. **Engine understanding:** TLA shares The Broken Seal's architecture, so its C often explains TBS functions
   still in assembly in this fork, and shows how Camelot later fixed or extended them.
5. **TLA dungeon styles (later):** a reader for TLA's four-grid maps so the hall brush can learn from TLA
   dungeons, and a tile-budget study before any TLA tileset is imported. Only when a brief wants that look.

## Rules
- Read, cite (file and pinned commit) and port deliberately; never copy wholesale.
- Any TLA mechanic, asset or code ported into Ashfall needs an approved brief and is recorded in it, with the
  upstream path and pinned commit it came from.
- **Open decision for the author:** whether TLA mechanics and art may appear in Ashfall at all (case by case
  through briefs) or stay out to keep a pure Broken Seal feel. Until decided, nothing from TLA enters the game;
  using it as a reference is unaffected.
