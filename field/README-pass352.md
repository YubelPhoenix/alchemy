# Ashfall — Pass 352 field battle fixtures for Claude

Two isolated 64 KiB mGBA flash cartridges (slot 1 / runner file 0). Both generated from checksum-verified, previously exported Pass 345 diagnostic saves; no original player save was accessed or included. Only records 0 and 3 exist, with valid checksums. Unit stats/equipment/HP/PP retained from those sources. Unrelated inherited state remains: these are encounter-routing fixtures, not natural campaign progress or difficulty calibration. `sequenceResult` reset to 0 in both. All flags modified and all set flags are listed in manifest.json. Source and target build stamps are documented there.

## Build provenance
- Pass 352 commit `63951d2f79f600ca7b4475f2e6c87487f80314c5`
- Tree `d317e6a0f3eed1b3349492018459c007d089cc2e`
- ROM SHA-256 `ace23a70dc4cecc6b4c45c4d741964fa4e8f3581cae6d8b9b819d43a6996c090`
- ELF SHA-256 `e37744080b13ceb2c0a785e886e296ff0b4992c1fce5a3a4ddf2104c66bbcf15`

Both saves booted unchanged via ordinary input on this exact ROM/ELF pair in mGBA 0.10.5; settled field screenshots and reports included. No battle outcome or entry confirmed on this build. Restamp a **copy** using your target ROM/ELF; never write back to the fixture. The local candidate keeps `FORMATION_COUNT=405` (0..404).

## Tret roots
Scene 44, entrance 0, (328,228), three-member diagnostic party Isaac 7 / Garet 7 / Ivan 5. Tret's stand-in is near (327,194). Approach north, talk, accept Yes. Pending and both Mind Read clues pre-armed; fight and curse-lifted flags clear. Formation 402; after victory expect field scene 44 entrance 3, sequenceResult 3, pending 0xabc=0, fight 0xabf=0, heard 0xabd/0xabe=1, curse lifted 0x845=0 (Hermes Water still required). Actual battle start/flee/defeat and reward progression remain to test. Underleveled party may need a strategy or stronger isolated copy; no claim of balance.

## Altin Remnants
Scene 86, entrance 0, (328,118), four-member party Isaac/Garet/Ivan 21 and Mia 26. Approach chest to the north and examine it. Hydros defeated and all drains set; pending 0xa9b=1, fight 0xa9c=0, cleared 0xa9d=0, Lifting Gem 0xf08=0. Formation 398; victory returns scene 86 entrance 97, sequenceResult 2; pending/fight clear, cleared set; gem flag must stay unset until separately opening the chest. Verify native reward and full-bag handling separately; do not infer victory from closed battle.

`make_fixtures.py` can regenerate the saves into an empty output directory from the exact previous diagnostic exports and Pass 352 ROM/ELF. `*-boot.json` are byte-exact boot-only runner scenarios, not combat scripts. SHA256SUMS covers the saves. Main not modified. No ROM or original save distributed.
