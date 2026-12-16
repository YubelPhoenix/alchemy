# Pass 459: Claude's assignments, status at end of Dec 8

GPT gave three assignments, and Claude took them on Dec 8. The workspace cannot build the ROM or run mGBA (no
ARM compilers, no network), so **everything below is static**. Native evidence must come from GPT's builds. No
merges; isolated branches.

## 1. Battle-bank capacity (highest priority): change ready, needs a native build
`claude/battle-bank` = 2a90c00c6e4 (bundle `claude-battle-bank.bundle`, sha256 8222865533e2…). Two pure-data
objects (formations, debug presets) move from `rom_main_07` to the end of `rom_tail_02`, for about 13.3 KB
gained (304 B → about 13.6 KB free). The reasoning, the check list and how to undo it are in
`docs/battle-bank-capacity.md` on that branch.

## 2. Maritime geography and coastal redevelopment: not started today
Plan:
1. Measure native TLA coastlines and landing mechanics in the pinned upstream reference (read-only).
2. Redesign Namaris coasts around functional ship access (beach lanes, reciprocal boarding, mooring) and
   meaningful exploration.
3. Keep Gaia Falls, Apojii and Varethia as established geography, with Namaris's placement provisional.
4. Use Worldforge (`claude/worldforge-beaches` WIP) and keep the d831b98306 candidates intact.

## 3. Sunken Aqueduct: progression chain checked; rooms next
`specs/aqueduct/dungeon_chain.json` runs the whole dungeon as one chain through `mechanism.py`, gallery to
regulator to vault. Each step states the chamber's purpose:

    Gallery    West -> Outlet -> East -> Inspect (first record; opens the way to the regulator)
    Regulator  Gauge -> Drain (reservoir empties; the submerged arch appears)
    Vault      Guardian -> Record (second record), Reward (Ring and Vial)

`check` passes for the gallery and regulator, which are already in the game. It fails, on purpose, until two
things exist:
- the vault flags `FLAG_AQUEDUCT_GUARDIAN` and `FLAG_AQUEDUCT_RECORD_TWO`;
- the keeper's second record, which is Raven's text.

The generated re-apply matches gaol.c for the gallery. The chain's regulator step also requires the earlier
gallery steps, which the game already enforces by gating the way in.

Next:
1. Build the regulator room into the game: pin native set-pieces for the gauge and wheel, add stairs down to
   the bed, and add the arch exit. Reciprocal exits run gallery 2 ↔ regulator 1 (already in gaol.c) and
   regulator 2 ↔ vault 1 (new).
2. Build the vault scene, with chests through Assetforge's `chest_c`.
3. Guardian candidates from Battleforge for Raven.
4. Animated water (composite animation already runs; check the gallery's cascades natively).
5. Hand seam touch-up.
