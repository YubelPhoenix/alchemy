# Round 59 — Nythera native reconstruction review

Integrated Claude's `e6682f3229` and `468feba533` over Round 58 (`359ad5b3d9`) without conflicts. Merge `57e337cb3d`. Both bundle SHA-256 values matched the supplied checksums. No main merge or push.

English ROM SHA-256: `c90d663ab2b48219488110517a3a929c70c52da3d0ecde485e46c4abc2f690fa`.

All 19 Claude scenarios pass on this exact ROM: 6 reciprocal doors, 8 resident interactions, 2 stairs, first arrival, save-in-place, and old-save diagnostic stand-in. The initial stair tests failed because their height bounds were `[32,3]`, whereas the runner expects `[min,max]`. The revised scenarios walk 1.85 seconds instead of 1.6 to reach the flat terrace and require height `[31,33]`. Both pass ascending and descending. Map suite: 8/8. The old-save stand-in is not a full historical-save compatibility matrix. All native runs were diagnostic; no natural campaign completion or author acceptance claimed.

## Visual review — still open

- `Nythera-native.png` and `Jezera-native.png` are contact sheets of native mGBA captures, not software previews.
- The moon still appears on a black field in `claude-nythera-door-facility/outside.png`. The layer-order change is not sufficient in the actual game; inspect donor transparency/priority and water/reflection compositing.
- Isaac's body is partly hidden by the facility cave foreground on the same frame. Check entry/arrival staging or foreground masks.
- Jezera's first apology is better framed, but her head is clipped by the three-line dialogue box during `fascination.png` and `her-decision.png`; she stands very close to Isaac. Remap staging or explicitly position windows without changing dialogue or event semantics. Inspect all key beats.
- Rejected fog is retired; new sprite fog is not implemented. Do not mark the visual reconstruction accepted yet.

No unrelated campaign or dungeon edits in this integration round. Claude owns exterior/fog; return to other workstreams after coordination. Full CI, GitHub sync, complete natural-route playthrough and final visual approval remain outstanding.
