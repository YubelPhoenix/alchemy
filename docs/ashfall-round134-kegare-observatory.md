# Round 134 — Observatory donor and Kegare verification

Base candidate: 55b92b587dcb4516b1cb0d37a85aa9ce02ccef0a (Round 133; PR23 integrated tree plus isolated Survey and Kegare changes). Main and the separate alignment-fix branch are not modified.

## Kegare
Actual native mGBA diagnostic: formation 394, HP 5600, victory, farewell including revised messages 12365–12368, and native Save/Continue. 18 scenario steps. Deliberately boosted level 55 / 7 Djinn per hero, not representative balance or natural campaign. Earlier level-35 attack-only timeout remains recorded, with 2669 HP remaining. No game combat parameters changed. Evidence ROM SHA256 `c795c1e061c544b2bd42b1420357df0e647b65e7c3d151e4f1cffc316337da27`; ELF SHA256 `302e1e72b955cb0b1b355ac2d4ede53e6eb5917c8827d53de2282746e198d89c`. Report SHA256 `dfcccc308af33283aff60dfb5798bde743c4350a17f826c9fe1b0d140c348940`.

## Observatory
New unregistered `observatory_ankohl.py` uses Map Factory Composite to preserve the original first 30x24 bounds of TLA map_031 scene 193 (palette35), both foreground structure layers, source collision and shape flags and 17 terrain definitions; separately scrolling original panorama excluded. Source hashes emitted with the donor export. 258 unique tiles, four palette rows, no unresolved tile words. The existing Observatory maps, flags and runtime scripts are unchanged. This is a source art transfer and terrain inventory, not native ladder implementation; convert shape and climb semantics to TBS, add the Suhalla panorama separately and verify actual ascent, exits, guardian, and old saves before registering. No new location or approved reward added.
