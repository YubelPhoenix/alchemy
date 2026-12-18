# R566 Aja takeoff and return refinement

Author reported extra idle-to-leap motion and excessive height at the attack end. Removed the Aja-only five-frame preparation pose; Ash Jenna retains hers. Aja-only return gravity 0x4000 (was shared 0x7000), measured 7.0 px apex (was 12.25), same 15-frame return path and anchor, standing pose on the first frame after landing. No sprite art changes. Existing 26.25px forward leap unchanged.

14 focused tests passed. Full English ROM linked, SHA256 4b4c5d10689519539bc824cfce63fa6bfdedea9c17e27eb3d834c0777afd9235. Seeded defensive four-member mGBA diagnostic (not a natural playthrough), two rounds complete: normal attack and Onslaught. No pose 7 during Aja action; both return arcs 7px; first standing frame after landing at anchor. Remaining target/camera combinations and exact blade contact remain open; author visual acceptance pending. Earlier trace retained in motion.json.gz (takeoff-only candidate).
