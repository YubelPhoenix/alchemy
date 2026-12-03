# Pass 233 — Djinn description reconciliation (B8)

Baseline 7432fa220a3a156ccd2452c148ab86b5378b38d3; CI run 47165134777 completed successfully before this edit (Pass 232, including its native build).

Evidence: static source trace. No new emulator claim.

Message 01638, MsgDjinnEffect, describes Mire, the first Venus Djinni in Ashfall. The native djinn menu offsets MsgDjinnEffect by element * 20 + index. games/tbs/src/game/djinn_table.c maps Mire to ABILITY_DJINNI_FIRST (0x12c). games/tbs/src/game/abilities.c assigns that ability ABILITY_EFFECT_GROUND, foe target, range 1. The old "Flint" comment denotes the original slot, not Ashfall's displayed name. In games/tbs/src/battle/battle/target_exec.c the effect tests whether the target has an entry in the round's action list, then sets target->immobile = 1 and emits MsgImmobile. The source notes an auto-battle exception to clearing action entries. Ordinary battle targets that already acted are not held; the description is not a promise of universal success.

Decision: retain the existing private materialized wording "Stop a foe's next action." It conveys the mechanic more directly than "Use gravity to hold a foe." Synchronize the phase78 TSV, and remove the exact 01638 exemption from effective_catalogue.json. No PO edit, message ID change, generator invocation, ability change, or main-branch change. The historical official ROM remains as originally built; only a future build using the reconciled source will use the synchronized wording. A menu/battle test of Mire against a foe with a pending action and a foe that already acted remains part of runtime acceptance.

A3 is not declared complete: Pass 230 traced the identified Sarah indirect setters and watcher/Rift trigger conditions. The supplied CSV of Weyard flags has three read-without-direct-set entries (Survey chest and Altin elder/worker delivery), all already traced in Pass 230. The full direct scanner report is needed to reconcile every remaining discrepancy; no flag retired on the basis of a missing literal call.
