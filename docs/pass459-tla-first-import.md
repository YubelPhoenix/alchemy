# Pass 459 — first TLA sprite import and prologue retirement

Author approved selective TLA asset reuse and explicitly retired the gray Vale storm figure. The five donor assets are from the existing repository's `games/tla/src/graphics` tree at pre-change checkout `499e606f9e8b7daabc0427b4c1f7d337b59afde9`. Upstream Alchemy remains a read-only reference, not a merge.

| Donor sprite / image | TBS sprite ID | Use |
| --- | --- | --- |
| 131 / sprite/spr_131.png | 498 | Brown-cloaked Garoh villager; not placed; scary village location unapproved |
| 548 / monster/treant.png | 505 | Root Warden (enemy 184) |
| 540 / monster/man_eater.png | 506 | Rot Creeper (enemy 183) |
| 552 / monster/mummy.png | 507 | Reserved for future encounter design |
| 539 / monster/skull_mage.png | 508 | Reserved for future encounter design |

Source PNGs and animation TSVs are byte-identical to their local TLA donors. All five use the existing basic sprite palette (indices 0–223). Monster metadata uses the TBS cache codec 0 rather than the TLA codec 2. New compressed frame data is assigned to rom_tail_03, with resource IDs appended and cache mappings registered. Existing enemy stats, abilities, formations and IDs are unchanged. Host frame-pack output sizes (decoded): Treant 19777 B; Man Eater 11290 B; Mummy 15840 B; Skull Mage 18702 B. Each is below the existing two-slot 32768-byte cache limit. Mummy and Skull Mage are not yet bound to battle rows; their future allocation must respect decoded size and draw rules.

Vale storm: remove gray actor enum, actor template and staging sequence, including the 110-frame wait. The subsequent original rescue actor table remains paired with its enum. Keep sprite slot 407 and retired watcher flags reserved; do not restore the retired scene. Update current canon and its contract. Umbral Rift silhouettes are unrelated and unchanged.

Checks: source and palette tests, original frame-index bounds, registration in all three metadata tables, native graphics host encoder for four enemy frame packs and the English sprite metadata, story contracts. Native ROM linking, bank headroom, enemy draw/attack/camera and storm progression are not yet accepted. Keep main untouched; reconcile with unintegrated prior patches. No village or new geography is registered in this batch.
