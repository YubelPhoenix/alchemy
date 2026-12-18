#!/bin/bash
# Explicit build paths: control and disposable variant, from the documented hashes.
set -euo pipefail
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
: "${ASHFALL_MGBA_HOST:?}" "${BASE:?}" "${CONTROL_ROM:?}" "${CONTROL_ELF:?}" "${VARIANT_ROM:?}" "${VARIANT_ELF:?}" "${OUT:?}"
python tools/ashfall_devkit/runner/capital_soundscape_probe.py --rom "$CONTROL_ROM" --elf "$CONTROL_ELF" --base "$BASE" --out "$OUT/sound-control" --case day --boundary inside
python tools/ashfall_devkit/runner/capital_soundscape_probe.py --rom "$VARIANT_ROM" --elf "$VARIANT_ELF" --base "$BASE" --out "$OUT/sound-variant" --case day --boundary outside
python tools/ashfall_devkit/runner/capital_soundscape_probe.py --rom "$VARIANT_ROM" --elf "$VARIANT_ELF" --base "$BASE" --out "$OUT/sound-near" --case day
python tools/ashfall_devkit/runner/capital_ripple_probe.py --rom "$CONTROL_ROM" --elf "$CONTROL_ELF" --control-rom "$CONTROL_ROM" --control-elf "$CONTROL_ELF" --base "$BASE" --out "$OUT/ripple-control" --case day
python tools/ashfall_devkit/runner/capital_ripple_probe.py --rom "$VARIANT_ROM" --elf "$VARIANT_ELF" --control-rom "$CONTROL_ROM" --control-elf "$CONTROL_ELF" --base "$BASE" --out "$OUT/ripple-variant" --case day
