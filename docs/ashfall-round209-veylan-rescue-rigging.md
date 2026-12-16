# Pass 459 / Round 209 — Veylan rescue rigging

Base `6490c4632199ba653ea49f3ae9896062bdc36aa5`; runtime `7f903c0fd1175038148857424fa2b0f8437f5878`. Branch `gpt/round209-rescue-rigging`. GPT-owned maritime E3 only; no terrain, sailing engine, mooring geometry, Claude assignment, mandatory campaign or main changes. The separate spectator branch remains Round207 `8c112528c6`; Claude tool branch remains `2de9de454b`.

## Implementation
Quest Factory check/apply generated the dockhand's optional 40-coin contribution after medical cargo delivered, while the registered owned vessel is in the eastern berth and not at a beach. Decline/insufficient funds leave state unchanged; the player may retry, and successful payment sets GPT-owned flag `0xb95` once. The existing medical quest remains the fallback before eligibility. The netmaker has a conditional greeting but retains the original native shop interface. An earlier uninstalled candidate would have intercepted the netmaker's shop; the final configuration instead places the contribution with the dockhand. Six append-only messages 13278–13283. No visual rescue-boat repair or tangible change to actual ship capabilities. Eventforge and map changes not required for this choice; the installed map/collision model was inspected for route verification.

## Exact native build
ROM SHA256 `2a7e9dbfbbc1370401fcea20031c49c04c2b0f3c7eecc5619bf011374928e1cd`; ELF `d1817743e948a0e65b4a3db492a179edc3ae156fec66e2ecde6c3281c1fdd624`. Offline ARM/GBA build passed; mGBA 0.10.5 native diagnostic. Nine focused host tests passed (three new, six dispatch/cargo regression). An initial host test mistakenly compared new flag against a reservation helper that includes all current defines; corrected to compare pre-round header and reserved byte ranges. Beat ledger 0 errors.

Eight passing native runs, 167 controller-test steps plus three sailing legs:
- Decline/retry/Continue/repeat (23); 100->60 once, cargo unchanged, no repeat charge.
- Poor (8, 39 coins), pre-cargo (8), beach (8), not-east (8): no payment or flag.
- Funded shop (27): native Herb purchase, 100->90, +1 Herb, control returned.
- Connected outbound voyage (53 steps + three sailing legs): start in Lalivero with prior dispatch accepted/received, no cargo or reward, 100 coins, no random encounters. Earn Vial, board, sail 240 frames east, Save/Continue afloat, sail 1096 east and 740 south, land at Veylan, receive 60 dispatch and 100 cargo coins and consume Vial, Save/Continue, decline contribution then accept, 260->220 once; Save/Continue and repeat. No live state writes. The existing Round191 runner accepts `--rescue-rigging`; its old no-repeat control explicitly declines the new follow-on choice.
- Connected shop continuation (32): byte-exact unmodified native save from connected voyage's step 47, ordinary controller movement to netmaker, +1 Herb, 220->210. First direct west route stopped at well (119.1,277.0), retained failure; corrected route around well passes. No changes to collision.

Diagnostic fixture SHA256 `64cbf6f056e8fae4d4dbe561def058d5e2cee15cc56517e61bb6f502e23f26a1`; earned save step 47 SHA256 `c4bbbf38afe8607552481aed7849c9a62478bf23bac4eca9a0c869743af7d50e`. Silent GIF replays the exact final ROM decline/retry route, frames 711–1619 sampled every six emulated frames (152 captures, 15.2 seconds). No raw saves, ROMs, ELF or emulator binaries distributed.

## Open work
This is a modest optional local consequence and connected outbound regression, not completion of maritime E3 or proof of rescue-boat behavior. The full natural two-way route, encounters, acquisition and visual acceptance remain open. No remote CI or branch push verified. Next rotate to Umbral Rift / original-character interactions, then return to the spectator runtime and larger dungeon polish. Do not treat this round as a full balanced pass.
