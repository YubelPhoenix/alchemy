# Round 109 ownership correction — December 10, 2026
Round 109 Ossuary candidate was halted on author correction. Source restored to Round 108 `88aa673dfd`. Uncommitted patch, generator, test, fixture, candidate ROM/ELF and evidence retained under r109, not accepted or integrated. Rebuild before further native runs. Master tracker has no explicit owner field; do not infer ownership from missing field or historical contributor.

Reserved/hold: Ossuary (historical split responsibility; author correction means hold whole location until coordinated), Sunken Aqueduct, Northern Waystation collision, Nythera exterior/fog/environment, maritime Worldforge terrain/coasts/beaches, imported enemy alignment including formation 405. Hollow Roots older ownership handoff conflicts with later list: hold pending coordination. User owns mandatory campaign and natural mandatory playthrough.

Confirmed GPT areas: Umbral Rift, Blackmere, Alderwatch, Mournhollow, Forsaken Parish, Kalay Survey Cavern, Forgotten Gaol, Forbidden Sanctum, original character encounters including Nythera Jezera excluding Claude's environment, optional content, combat/equipment outside reserved alignment, ship persistence outside shared terrain. Check latest author/Claude ownership before each round; do not edit shared areas based on tracker alone. No main merge.

## Required preflight and closure for every subsequent round
1. Read this guard and latest explicit author/Claude ownership coordination before selecting a tracker entry. If new information conflicts, hold the disputed assignment and update this guard only after coordination.
2. Start from the recorded clean commit; record the selected assignment and allowed runtime paths/sections. Shared compilation units require exact unchanged-outside-owned-section proof, not merely a filename check. A shared area itself is never authorized by a file name or missing owner field.
3. Run a diff against the pre-round commit before each build and again before commit. Fail the round if any unapproved game source path or shared section changed. Record this result with the actual tests. No changes to the author's mandatory campaign or Claude's reserved work. Do not advance acceptance for quarantined changes.
4. Store this document in the cumulative recovery, not only in transient chat context.

Round 109 restart: confirmed GPT-owned Forgotten Gaol, allowed only `ArchiveVest` and `ArchiveRegister` message placement inside gaol.c (eight arguments), plus Gaol test/evidence and tracker records. Claude-owned Ossuary and Aqueduct routines in that shared file are byte-identical to Round 108; no other runtime files changed. The abandoned Ossuary attempt is not part of this round or its commit.
