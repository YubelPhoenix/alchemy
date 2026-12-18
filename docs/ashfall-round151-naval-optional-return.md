# Round 151 — ship access after new optional locations

Base: df8e92c2da (Round 150). STATUS preflight: maritime-e2 active, GPT owner. No terrain, coastline, Nythera scene, Observatory scene, or mandatory campaign edits. No new artwork; TLA assets and Map Factory/Dunforge are not needed for this gameplay-gate repair.

## Defect and repair

The owned-vessel entrance predicate ended the optional location range at Aqueduct (108). The newer ordinary returns from Moonlight Village/Nythera (109) and Observatory (110) were omitted. The predicate is used by the naval field controller, saved naval actor restoration and Port Veylan contact; a player returning from those locations could retain the serialized ownership and berth but lose local vessel access until another allowed entrance was used.

Explicitly allow the two new named ordinary entrances in the eastern campaign profile only. They are not acquisition entrances. Do not extend the numeric range indiscriminately to future scripted entrances. The original acquisition predicate, scripted exclusions, legacy fixture, mooring flags/bytes, save layout, chart marker and terrain are unchanged. Both current world-map entries have ordinary actor tables and return rows. Existing controller still requires authorization/ownership for use. This fixes a source gate, not a claim of full maritime acceptance.

## Validation

12 passed, 1 pre-existing xfail (historical byte snapshot), 4 subtests passed: tools/qa/test_pass457_naval_ownership.py, test_pass457_naval_campaign_draft.py, tools/ashfall_devkit/runner/test_naval_directional_dock.py, test_naval_berth_approach.py, test_naval_beach_landing.py. Exact C entrance predicate tested for -1 through 255 in both profiles; new return rows and ordinary actor path checked. Directional transition/rollback and collision-checked berth/beach controls pass. Native world-map returns, original mooring access, reboard, chart marker and Save/Continue need verification on a compiled current ROM. No native compiler or mGBA available locally. Historical xfail retained without waiver.
