# Another Vale • AshFix boot and Continue

The English AshFix ROM (SHA-256 6daf059d4df6a7a6a3469fe68091ca9a7725e7b5d2a92ddc8ec969676803499c) passed the remaining another-vale-flow checks on headless mGBA 0.10.5. No production edits. The tracker retains its historical pass numbering.

Campaignforge started with a blank cartridge, skipped the playable opening, reached storm night, used the native Save command and power cycled. Continue restored scene 3, entrance 15 and the six expected flags. The save receipt in storm-save.json matches the input hash in existing-save.json.

Four independent boots used copies of that save. Each waited 7,200 frames without starting the prologue. Continue resumed the field. Canceling name entry returned to the file menu. In a new game, START then B restored control and A dissolved one figure. START then confirmation reached scene 8, entrance 20. A separate new game dissolved all six figures with zero doors, reached the reflection, played formation 428, and reached the bedroom. The image native.png shows those tests in reading order.

All 13 sampled flash dumps matched the input hash. Sampling does not exclude intervening writes or prove restoration of RAM, inventory, RNG or time. Isolation, wider battle tests and author acceptance remain open.

## Repeat in the restored source directory

Use a fresh output path per run. The host comes from the recovery kit. The script reads addresses specific to this ROM and uses controller inputs only.

```bash
export ASHFALL_MGBA_HOST="$(realpath ../kit/mgba-headless/mgba_host)"
runner=tools/ashfall_devkit/runner
python3 "$runner/ashfall_runner.py" "$runner/scenarios/ashfix-storm-save-continue.json" --backend headless --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --out ../storm-check
python3 docs/ashfix-flow/replay.py ../storm-check/native-save-13.sav ../flow-check
```
