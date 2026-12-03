# Pass 230 — flag ownership reconciliation (static source change)

Baseline: 31db3938589c26fcf1fcf882f1aaf7f8ed31c673; upstream c93e52be. All 145 added names compared against upstream; no added bit aliases a named upstream bit. All original dev numeric assignments preserved. 90 in allocation zone; 55 individually grandfathered in the exact name/id allowlist. New allocation zone unchanged. Registered records are existing ownership, not future reservations; reservations still reject collisions and out-of-zone bits. No save migration is intended. A full save compatibility comparison needs real old/new ELF files; none were available here.

39/45 existing numeric records reviewed and retained (including one neutral name for 0x9a6). The remaining 6 are retained as unreviewed; no retirement or reuse. Treasure notes identify the native trigger, not a separately proven setter trace. Unknown engine ownership is not fabricated. Gondowan 0x9a6 is a clear-only observed legacy bit with unknown meaning, not proof of an unused flag.

Deferred: full indirect reference audit, NULL entrance/exit changes (requires validated scene-specific fallback and natural tests), full save ELF comparison. No narrative or map changes. CI validation pending.
