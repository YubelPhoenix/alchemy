# Round 133 — Survey Cavern shoreline and reward staging

Author flagged the squared-off lower waterline and treasure chest presentation in Round132 native captures. This is a bounded visual repair, not final author acceptance.

- Flooded passage: two appended, vertically mirrored native shoreline metatiles (45/211) retain the existing animated wave tile references; at (16,24) smooth the bank corner; restore native stone lip at (16,22) and (20,15). Dedicated previously unused palette row 9 matches sand colors; water colors unchanged. All 16,384 packed behavior/shape records unchanged.
- Sanctuary: relocate marker 100 from (15,6) to (15,5), transferring behavior 100 and leaving reward flag, item, trigger and event implementation unchanged. Remove the small luminous floor emblem beneath the chest; retain the main guardian altar and surrounding architecture. The approved visual direction is still pending. The chest is interactable from the revised approach; retreat into the aisle for an unobstructed view.

Final release ROM SHA256: `c795c1e061c544b2bd42b1420357df0e647b65e7c3d151e4f1cffc316337da27`
Final ELF SHA256: `302e1e72b955cb0b1b355ac2d4ede53e6eb5917c8827d53de2282746e198d89c`

All starts diagnostic, not natural campaign acceptance. Private mGBA 0.10.5 native captures; do not transfer ROM, ELF or cartridge saves. This isolated branch excludes the pending main-build alignment fix.

| Scenario | Result | Steps | Report SHA256 |
|---|---|---:|---|
| tone-route-retry | PASS | 103 | `066d44d98a02927f3ec2f8c6d689b2fc8675ada145a7ae512254c3e84bf959d9` |
| tone-full-bag-final | PASS | 58 | `da1777ea38c7a3fb654ba587ea76c358c9fd72adb83dd1f9766648a53c4ea659` |
| tone-shore | PASS | 8 | `4627879992664ef82dd8f979cb009f71b0f99de9747be23b2bfa58ad24761266` |
| full-bag | FAIL: field menu opened instead of expected dialogue | 42 | `751117feffca62be8dce02148bea3d371d96bb892f59d509d46b6cdf5c05f20f` |
| full-bag-retry | FAIL: expect: flag 0x106 != 1 | 50 | `951eb915c1faf1c25fcac71416d3c18df0e1b65498be3dedb06e7013138b0356` |

The first failed retry approached the moved chest from too far south; the second expected the field menu but actual repeat interaction opened the normal chest-examination dialogue. Final scenario walks closer and verifies the actual dialogue, unchanged reward count and cartridge persistence. No failures deleted. Final tests: 6 existing targeted host tests passed; all 3 final-ROM native scenarios passed (169 steps). Natural arrival, representative combat, connected defeat-to-retry and author visual approval remain open. No unrelated gameplay or main merge.
