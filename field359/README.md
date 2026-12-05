# Claude field battle fixtures — Pass 359
Six isolated 64 KiB diagnostic saves. All six booted to the intended scene with required flags verified on commit 03db9d86ee (exact ROM/ELF hashes in manifest.json). Preserve original bytes and restamp copies for any other ROM. Slot 1 only. Do not merge fixture saves into main. The stronger Tret and Fuchin parties are intentionally boosted diagnostic parties, not balance tests.

- tret-root-defense-strong.sav: formation 402, expected 3, entrance 3; flags 0xabc/0xabf clear, 0x845 still clear. Passed native full battle on 03db9d86ee; report provided in verification archive. Rename a copy to tret-root-defense.sav for existing case, or override fixture name.
- tret-root-defense-control.sav: same encounter, original early-level party restored to full HP/PP. Outcome pending.
- fuchin-ape.sav: scene 60, formation 138, expected 1, entrance 6; 0xa66 clear and 0xa67 set. Walk north to Ape, talk and accept. Boot passed; follow-up build entered battle but did not complete before timeout.
- lamakan-trail-guard.sav: formation 399, expected 2, entrance 97, pending/fight flags clear; recording tracks separately sets 0xa9a. Guard artificially armed, stricter preview gate off.
- survey-alcove.sav: formation 401, expected 3, entrance 3; this is the three-enemy optional alcove, not the solo Golem. Rewards separate.
- ossuary-guardian.sav: formation 405, expected 3, entrance 2; requires our later registered maps and formation. Reward separate.

Detailed expected flags, positions, provenance, SHA-256 and party records in manifest.json; generation scripts and boot evidence included. These are diagnostic starts, not natural campaign saves. All outcomes except strong Tret remain outstanding.
