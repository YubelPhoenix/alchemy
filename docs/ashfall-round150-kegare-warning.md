# Round 150 — earned warning payoff in Tolbi

Base: 084ee09dce (Round 149). STATUS preflight: Kegare, dialogue, continuity active and GPT-owned. No mandatory playthrough or Claude-owned map work. No new location or architecture, so Map Factory, Dunforge and TLA art import are not applicable to this narrative-only round.

## Implementation

Kalay's optional delivered caravan warning now has a consequence at the existing pre-Colosso Tolbi dock directions NPC. The original directions always play first; the extra witness speaks only if the impersonation was witnessed, the caravan warning was delivered, Mia is in the party, Kegare has not been defeated and Colosso has not ended. The warning has travelled via a driver from Kalay; the witness describes a woman with the healer's face asking about the ship and refuses to share information. No name or new origin disclosure, no new flag, battle, item, actor or route, and no change to the original Mind Read or after-Colosso trigger table. The witness is ordinary repeatable optional talk, not a mandatory beat. No claim that Kegare's entire midgame gap is resolved.

Three registered Kalay/Lalivero lines give Mia ownership of her response and make Kegare challenge the party's trust instead of using a generic taunt. New message 13155 is registered in phase459_round150_kegare.tsv and the addition ledger; existing message IDs and protected text remain unchanged.

## Validation

11 focused tests passed, including extraction and execution of the actual new C event helper for all 32 flag combinations (ordinary directions always retained; extra witness only on the earned case). Materialized catalogue: 13,156 messages and 6,941 TSV rows verified; 1,754 layout messages, 2,137 pages, max width 27, zero violations. 8,465 story contracts; 280 protected messages, zero violations; narrative engine zero new proven findings; beat ledger zero errors (no approved reveal added). No native compiler or mGBA available in this environment; overlay capacity and native actor staging/optional talk on earned save remain unverified. Author's mandatory playthrough unaffected.
