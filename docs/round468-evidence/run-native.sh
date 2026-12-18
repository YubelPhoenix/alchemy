#!/bin/bash
set -euo pipefail
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
: "${ASHFALL_MGBA_HOST:?}" "${BASE:?}" "${ROM:?}" "${ELF:?}" "${CONTROL_ROM:?}" "${CONTROL_ELF:?}" "${OUT:?}"
python tools/ashfall_devkit/runner/capital_smoke_probe.py --rom "$ROM" --elf "$ELF" --control-rom "$CONTROL_ROM" --control-elf "$CONTROL_ELF" --base "$BASE" --out "$OUT" --lifecycle
