## Field battle verification: FAIL (7 of 10)

Evidence collection and gameplay verification are separate: this verdict is the gameplay result.

- source: commit 7a9e6ef38f349961ecba28a965228b3d8b20661a tree f86119996af59495bf8f9560d2d6c5d2e7c726f0
- rom: `e2d42852b47e0a77d55be2ea4e26db1b9e61cb81e1b20ad7b264102a0a6f4738  out/tbs-en/tbs-en.gba`
- rom: `912dbd3554d6b8c190e59febb42b990218136ffc198a66b191bfe3ed9ce6a48f  out/tbs-en/tbs-en.elf`

| test | kind | result | why |
|---|---|---|---|
| altin-flood-defeat | field battle | pass |  |
| altin-flood-victory | field battle | **FAIL** | entrance 96 (expected 99) |
| altin-remnants-victory | field battle | pass |  |
| fuchin-ape-victory | field battle | pass |  |
| goma-victory | field battle | pass |  |
| lamakan-guard-victory | field battle | **FAIL** | battle did not start |
| ossuary-guardian-victory | field battle | pass |  |
| survey-alcove-victory | field battle | pass |  |
| tret-control-victory | field battle | **FAIL** | sequence_result -1 (expected 3); flags expected/actual 0xabc 0/1, 0xabf 0/1; scene 9 (expected SceneId_KolimaForestTree); entrance 12 (expected 3); the party was defeated |
| tret-strong-victory | field battle | pass |  |
