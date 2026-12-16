# Pass 236 — B7: bounded indexed menu message ownership

Source pinned to 92b01f3d27e09eb772f6306010ba7bd7b407c589. Static source inspection only. All paths below are under games/tbs/src/menu/menu/. Numeric anchor IDs are from the Pass 235 evidence CSV; derived offsets are from inspected C call sites and local caller bounds, not a new ROM decode. No changes to dialogue, allocation, flags, scenes or executable source.

## Results

| Numeric range | Base symbol | Source | Bound / evidence | IDs | New vs Pass 235 |
|---|---|---|---|---:|---:|
| 03120–03121 | MsgDjinnInfoPrompt | djinn.c:781–785 | two prompt lines; local message increment | 2 | 1 |
| 03122–03128 | MsgDjinnInfoTopic | djinn.c:793–802, 811–829 | helpIndex 0..6; selection initialized to zero and wrapped modulo seven | 7 | 6 |
| 03129–03135 | MsgDjinnInfoText | djinn.c:802–829 | selection 0..6 in help page | 7 | 6 |
| 03036–03045 | MsgStatusAdvice | status.c:939–958 | labelIndex 0..4; two messages per present status | 10 | 9 |
| 03046–03054 | MsgProgressHelp | status.c:799–815, 974–1002 | eight entries with Djinn, seven without; skip index 4 if no Djinn; max level substitutes index 8 | 9 | 8 |
| 02222–02227 | MsgPreviewStatLabel | djinn.c:1770–1776 | six explicit consecutive stat labels | 6 | 5 |
| 02867–02872 | MsgItemCommandUse | item.c:1936–1963 | six explicit consecutive commands; disabled states only affect color | 6 | 5 |
| 02807–02808 | MsgStatLabel | status.c:1781–1783 | two explicit stat labels | 2 | 0 |

49 distinct numeric IDs across eight disjoint bounded groups; nine already in the 272-ID Pass 235 sample, 40 additional IDs. The union of these two targeted inventories is 312 IDs. These are explicitly menu/UI-owned references, not newly mapped NPC dialogue, not necessarily generic-context strings and not necessarily among Claude's earlier unresolved set. This evidence does not establish that a message is used exclusively in UI, nor that every branch is naturally reachable.

## Per-ID evidence

| Numeric ID | Expression | Source | Prior evidence |
|---|---|---|---|
| 03120 | MsgDjinnInfoPrompt+0 | djinn.c:781–785 | previously inventoried |
| 03121 | MsgDjinnInfoPrompt+1 | djinn.c:781–785 | newly traced |
| 03122 | MsgDjinnInfoTopic+0 | djinn.c:793–802, 811–829 | previously inventoried |
| 03123 | MsgDjinnInfoTopic+1 | djinn.c:793–802, 811–829 | newly traced |
| 03124 | MsgDjinnInfoTopic+2 | djinn.c:793–802, 811–829 | newly traced |
| 03125 | MsgDjinnInfoTopic+3 | djinn.c:793–802, 811–829 | newly traced |
| 03126 | MsgDjinnInfoTopic+4 | djinn.c:793–802, 811–829 | newly traced |
| 03127 | MsgDjinnInfoTopic+5 | djinn.c:793–802, 811–829 | newly traced |
| 03128 | MsgDjinnInfoTopic+6 | djinn.c:793–802, 811–829 | newly traced |
| 03129 | MsgDjinnInfoText+0 | djinn.c:802–829 | previously inventoried |
| 03130 | MsgDjinnInfoText+1 | djinn.c:802–829 | newly traced |
| 03131 | MsgDjinnInfoText+2 | djinn.c:802–829 | newly traced |
| 03132 | MsgDjinnInfoText+3 | djinn.c:802–829 | newly traced |
| 03133 | MsgDjinnInfoText+4 | djinn.c:802–829 | newly traced |
| 03134 | MsgDjinnInfoText+5 | djinn.c:802–829 | newly traced |
| 03135 | MsgDjinnInfoText+6 | djinn.c:802–829 | newly traced |
| 03036 | MsgStatusAdvice+0 | status.c:939–958 | previously inventoried |
| 03037 | MsgStatusAdvice+1 | status.c:939–958 | newly traced |
| 03038 | MsgStatusAdvice+2 | status.c:939–958 | newly traced |
| 03039 | MsgStatusAdvice+3 | status.c:939–958 | newly traced |
| 03040 | MsgStatusAdvice+4 | status.c:939–958 | newly traced |
| 03041 | MsgStatusAdvice+5 | status.c:939–958 | newly traced |
| 03042 | MsgStatusAdvice+6 | status.c:939–958 | newly traced |
| 03043 | MsgStatusAdvice+7 | status.c:939–958 | newly traced |
| 03044 | MsgStatusAdvice+8 | status.c:939–958 | newly traced |
| 03045 | MsgStatusAdvice+9 | status.c:939–958 | newly traced |
| 03046 | MsgProgressHelp+0 | status.c:799–815, 974–1002 | previously inventoried |
| 03047 | MsgProgressHelp+1 | status.c:799–815, 974–1002 | newly traced |
| 03048 | MsgProgressHelp+2 | status.c:799–815, 974–1002 | newly traced |
| 03049 | MsgProgressHelp+3 | status.c:799–815, 974–1002 | newly traced |
| 03050 | MsgProgressHelp+4 | status.c:799–815, 974–1002 | newly traced |
| 03051 | MsgProgressHelp+5 | status.c:799–815, 974–1002 | newly traced |
| 03052 | MsgProgressHelp+6 | status.c:799–815, 974–1002 | newly traced |
| 03053 | MsgProgressHelp+7 | status.c:799–815, 974–1002 | newly traced |
| 03054 | MsgProgressHelp+8 | status.c:799–815, 974–1002 | newly traced |
| 02222 | MsgPreviewStatLabel+0 | djinn.c:1770–1776 | previously inventoried |
| 02223 | MsgPreviewStatLabel+1 | djinn.c:1770–1776 | newly traced |
| 02224 | MsgPreviewStatLabel+2 | djinn.c:1770–1776 | newly traced |
| 02225 | MsgPreviewStatLabel+3 | djinn.c:1770–1776 | newly traced |
| 02226 | MsgPreviewStatLabel+4 | djinn.c:1770–1776 | newly traced |
| 02227 | MsgPreviewStatLabel+5 | djinn.c:1770–1776 | newly traced |
| 02867 | MsgItemCommandUse+0 | item.c:1936–1963 | previously inventoried |
| 02868 | MsgItemCommandUse+1 | item.c:1936–1963 | newly traced |
| 02869 | MsgItemCommandUse+2 | item.c:1936–1963 | newly traced |
| 02870 | MsgItemCommandUse+3 | item.c:1936–1963 | newly traced |
| 02871 | MsgItemCommandUse+4 | item.c:1936–1963 | newly traced |
| 02872 | MsgItemCommandUse+5 | item.c:1936–1963 | newly traced |
| 02807 | MsgStatLabel+0 | status.c:1781–1783 | previously inventoried |
| 02808 | MsgStatLabel+1 | status.c:1781–1783 | previously inventoried |

## Deferred ranges

- status.c:378 and djinn.c:670: Djinn names use element and per-element index; verify definitions and catalogue layout before assigning numeric ranges.
- djinn.c:1131–1137: Djinn effect descriptions use element * 20 + Djinn number. Do not treat the stride as a contiguous active range; verify element and index domains.
- djinn.c:1011,1777,1793 and status.c:1149,1494: class labels use unit classId; resolve actual class ID domain.
- item.c:335,394,869 and psynergy.c:279,283: item-use result offsets require producer-path analysis, not an assumed contiguous range.
- Item names, plain names, equipment-effect kinds and ability names/descriptions use data-driven IDs or masks. The mask is not a proof of an allocated or reachable ID.
- Continue broader source inventory and scene ownership; do not count all UI entries as NPC dialogue or infer a full denominator from this sample.

## Continuation checkpoint

Pass 235 CI workflow 47169611654 completed successfully; the earlier Pass 234 push run 47168993896 was cancelled (not an independent pass). No emulator was available in this continuation workspace, and no runtime acceptance is claimed. B7 remains open; after this bounded follow-up, rotate to gameplay/content rather than spend consecutive passes on narrow source mapping. Preserve existing narrative canon; priority remains early/middle campaign consequences, Northern Waystation, Kalay Survey Cavern, and Alderwatch acceptance. No main merge.

