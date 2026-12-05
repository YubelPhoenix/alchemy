## Field battle verification: FAIL (8 of 10)

Evidence collection and gameplay verification are separate: this verdict is the gameplay result.

- source: commit 9d92bb172454b54762f20a082976f83ceddf7590 tree c07f0cb2bb278bda62f9858606b4b42e124def10
- rom: `6c74537ed59f8090f12675ed6d9ddf26b3d0eb06818b2ad3d53b08558d97de86  out/tbs-en/tbs-en.gba`
- rom: `ff764a240409bda4fe2b7f1f25dc329e86a11bdecbaff54ef17a1d58b3022b85  out/tbs-en/tbs-en.elf`

| test | kind | result | why |
|---|---|---|---|
| altin-flood-defeat | field battle | pass |  |
| altin-flood-victory | field battle | pass |  |
| altin-remnants-victory | field battle | pass |  |
| fuchin-ape-victory | field battle | pass |  |
| goma-victory | field battle | pass |  |
| lamakan-guard-victory | field battle | **FAIL** | battle did not start |
| ossuary-guardian-victory | field battle | pass |  |
| survey-alcove-victory | field battle | pass |  |
| tret-control-victory | field battle | **FAIL** | sequence_result -1 (expected 3); flags expected/actual 0xabc 0/1, 0xabf 0/1; scene 9 (expected SceneId_KolimaForestTree); entrance 12 (expected 3); the party was defeated |
| tret-strong-victory | field battle | pass |  |
