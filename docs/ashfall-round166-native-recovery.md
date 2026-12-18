# Pass 459 — Round 166 native recovery and integration checkpoint

## Scope and Git

- Source build commit: `aa417a1bdc7259512440142dd8614f62c5b58348` (actual code; documentation and tracker evidence follow separately).
- Previous Round 165: `9e8b3076708187cc07e0f1187816f5d138ad424b`.
- GitHub main inspected: `63bf8dde1078e551d0db49fbdfad4f5ffd326878`; remote is ten commits ahead of common ancestor `78c8c281d41bfe821727440b2d4f14c1324f83de`. Claude tracker `6f6377022d1c774319b0a8470bc6e3bb9afa69ff` is one commit ahead of that main; run 48722013783 validate succeeded. The local Round145 schema-2 migration already incorporates the tracker tooling. Genuine remote merge ancestry is **not** established: direct git transport fails DNS. No GitHub refs changed, no PR/merge created; use a connected Git checkout and the cumulative bundle based on `78c8c281d41bfe821727440b2d4f14c1324f83de` to perform real reconciliation. Do not fast-forward or force-push main.
- Reconciled remote official build workflow to blob `2ad7e9ce85b4195966456924bc7cbe6402cecc45`, the private validation workflow to remote blob `74527de69c181fcde9ac75063dd2f4a448096d3f` plus Claude's tracker gates, and GNU mirror script `4e4a6ab1f94f6cef0472b20ac7414ed38b00897b`. The earlier main.ld/resource backdrop alignment corrections were already byte-identical to main; the new EN linker adjustment is intentional. Pinned stock Worldforge reference SHA256 verified. No terrain changed.

## Native environment restored

Recovered `Ashfall-Native-Offline-Build-Kit.zip` from Library (SHA256 `698420224c548cdfa1de80673aa4f9931571975f965f90f5a82a25aa7ecd74e9`); original tools and mGBA 0.10.5 headless manifests verified. Installed emulator locally; seven native backend unit tests passed (Python subprocess/file ResourceWarnings observed; no assertion failures). Used the kit's offline build script, rebuilding source and host tools, and no submodule download. Build succeeded using archived pinned compiler binaries; git submodules themselves remain uninitialized. This is native ARM/GBA compilation and emulator execution, not hardware acceptance or a fresh toolchain bootstrap.

### Three actual compilation failures corrected

1. Round161 Sanctum palette: entries 158, 174, 190, 206 contained non-BGR555-exact channels; rounded only those four entries to multiples of 8 and verified the native graphics encoder. No map cells, triggers or rite logic changed.
2. ROM bank 04 exceeded EN boundary `0x080a1680` by 4 bytes (linker reached `0x080a1684`). Moved only EN bank 05 start to `0x080a16c0`; final ELF links and all overlay capacity/growth checks performed by make passed. Bank 05 symbol headroom 1580 bytes; bank 08 remains tight (516 bytes), bank 06 954. Symbol headroom is not a full accounting of linker padding.
3. Round156 Heart aftermath used declarations after statements, rejected by native compiler. Declared `debt, advance` at function start; evaluation stays at original scene point. Choreography and text preserved.

## Exact-build native results

ROM SHA256 `0c71020c5549fa6f74fac8f11add52ee37c068f9622f29d5c3382b1c9be0b139`
ELF SHA256 `3acfb229f61e94921d610d5e0f74b38ca3925ce61d62cf537013cdf3866181f7`.

All start from a diagnostic patched save (not natural progression): seed recovered from `Ashfall-Pass459-Round33-New-Chat-Recovery.zip`, member `evidence/new-work/veylan-berth/diagnostic.sav`, SHA256 `14e5e1098991f0d410f85140ae23464d110c351e635e2f83b6197bbe116ba79a`. Controller-only steps, read-only assertions.

| Scenario | Result | Scope |
|---|---|---|
| Observatory Move | Pass, 12 steps | Actual Move alignment, gate unlock, Save/Continue, actor positions and flags retained. Other two lens flags seeded. |
| Port Veylan arrival/talk | Pass, 8 steps | Reciprocal arrival into workshop from harbor and original netmaker dialogue. |
| Port Veylan supply purchase | Pass, 27 steps | Native stock/menu, Herb +1, 100→90 coins, closed menu and dialogue, control returned. New reusable scenario committed. |
| Forbidden Sanctum Reveal | Pass, 10 steps | Final rite completes from seeded three previous flags; all four retained after native save/reload. |
| Rift Wraith sighting | Pass, 8 steps | Actual sighting, Maze transition, flags and Save/Continue preserved. No Wraith battle/aftermath acceptance. |

Evidence archive `Ashfall-Round166-Native-Evidence.zip`, SHA256 `f8124da6b0c3994a76a17daa918e7a9ae38c924b5d11863bff2d9501061d7719`. Contains native PNGs, reports, route recordings and validator logs; no saves, ROMs, ELF or compiler binaries. Contact sheet `Ashfall-Round166-Native-Screenshots.png`. Exact source code remains at build commit above.

## Static/host validation

- Combined original suite initially 86 passed / 5 failed / 1 expected failure; five historical scope assertions compared whole catalogues or map trees against earlier rounds. Existing `round_anchor.py` now runs them unchanged at their original commits. Round165 exact historical guard also anchored after the necessary C89 fix; live generated-scene and bridge-state tests still run at HEAD. Added three native-recovery regression tests. Final focused suite 94 passed, 1 expected failure; two Pillow deprecation warnings. Full repository test suite not rerun.
- 8,468 story contracts passed; 1,754 dialogue messages/2,137 pages width ≤27, 280 protected messages pass; effective catalogue, location manifest, flag registry, allocation and scene lint passed (warnings retained). Strict tracker and beat validation passed prior to final evidence updates; current checks rerun separately. Narrative Continuity Engine check exceeded 15-second attempt; full result not claimed.
- Build is restored, not remote CI acceptance. Official upstream baseline alignment comparison and save-compat against actual remote main remain outstanding. Native presentation checks for Aja, Ash Jenna, Kegare, Heart, Wraith Healing Gust animation, ship voyage, complete optional routes and battle outcomes remain open. No author release acceptance changed. No mandatory playthrough performed.

## Next

Continue actual character work through Eventforge with native evidence; maritime exploration remains next in rotation. Before remote integration, fetch actual main and tracker branch histories, import the bundle on an isolated branch, reconcile all conflicts and run CI. Never merge main without author authorization. Retain all previous recovery bundles until actual remote ancestry is consolidated.
