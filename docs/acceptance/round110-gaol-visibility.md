# Round 110 — Forgotten Gaol, visual correction

Round109's claimed visibility was inaccurate: its register prop covered Isaac's head and torso on the south approach; the rear wall obscured the side approach. The other archive cabinets have the same layering problem. Round110 fixes depth and a separately observed top-edge crop without moving the cabinet, its trigger, or saved player positions.

| Requirement | Evidence |
|---|---|
| South, west, east register | Three final-ROM native dialogue/reward/repeat/Continue scenarios; all three actual screenshots manually inspected for head, body, feet, viewport edge, prop and text |
| Ledger, slip, lever and actual gate | Final 45-step connected archive route; active dialogue screenshots reviewed; alternate approach directions for nonregister props not exhaustively tested |
| Full inventory | Six-step native refusal preserves reward flags |
| Prior save | Byte-exact Round109 native cartridge save reload, both rewards retained |
| Geometry/ownership | 283 closed/299 open reachable floor cells, exact ownership/scope tests; no collision/trigger/art change in logical coordinates, no other scene edits |
| Historical runs | Three short-facing input failures preserved; corrected longer turn passed; initial layer-only build revealed top-edge framing limit and superseded |
| Acceptance | 6 final-ROM cases, 107 steps (including old-save reload); 19 host passes, 2 historical xfails; 8432 story contracts; full Gaol assignment remains open |

No new accepted assignment, no main merge, no Claude-owned source changes, no mandatory campaign work.
