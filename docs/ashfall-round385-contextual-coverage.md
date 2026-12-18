# Round 385 — Contextual trace coverage

Base R384 `a259184c58`. Tool-only authorized work during the development freeze. No game files edited, no new scenes or dialogue; no natural mandatory playthrough, reserved ownership change, merge or push.

## Implementation
- Literal two-argument wrapper contracts now support explicit message/actor argument positions. Reviewed source and implementation SHA-256 contracts cover Veylan's QuestVeylanRegister_Say and Kalay_PairSay. Dynamic arguments remain unresolved.
- Conditional message setters with literal alternatives split into separate cursor paths. Direct `Event_AskYesNoWithActorAnimation` comparisons retain the actual 0=yes/1=no response. Standalone local zero-argument narrative calls expand with callee provenance and return to the caller; recursion/depth and unsupported boundaries remain explicit. No arbitrary C execution or runtime reachability proof.
- When the path budget is exceeded, preserve the original tree and independently review top-level segments, grouping adjacent straight-line operations. Segments start with unknown state and cannot be concatenated as proven complete routes. Keep the whole scope unsupported, including cross-segment return, flag and local-variable correlations.

## Actual audit
Same 32 scopes as R384: 31 ordered candidate scopes, 231 whole-scope structural paths, one whole-scope budget limitation (SuhallaDesert_TalkToHeart). Previously partial Veylan, Lalivero, Suhalla Aja/Heart, Altin Ash/Heart and Kalay Heart are now ordered. Suhalla's large encounter has 22 independent segments, 46 segment path candidates; all 43 distinct line/message-ID pairs from the static display model represented, no missing/extra pairs. That comparison uses the existing display model, not an independent runtime oracle. No literary acceptance or full-campaign coverage asserted.

Three actual Eventforge checks and C generation receipts pass; all three have ordered dialogue matches. No generated C integrated into game source. No native run/ROM rebuild for this tool-only round. 77 focused host tests passed (including four new trace regressions), 8,526 static story contracts, 280 protected messages/zero violations, 32 threads/75 beats/5 concealed subjects and 41 indexed encounter groups/zero source errors. Existing inherited failures/warnings not rebaselined.

Next: Eventforge native cinematic delivery verification and source-linked evidence, plus cross-segment composition/unsupported-flow and editorial disposition support in Narrativeforge. Atmosphereforge renderer/dusk blocker remains pending coordination; Forge Director and other upgrades queued. N1–N9 remain open. No lifting freeze without author authorization.
