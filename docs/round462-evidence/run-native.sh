#!/bin/bash
set -euo pipefail
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
: "${ASHFALL_MGBA_HOST:?}" "${BASE:?}" "${ROM:?}" "${ELF:?}" "${CONTROL_ROM:?}" "${CONTROL_ELF:?}" "${OUT:?}"
run(){ local name=$1; shift; python tools/ashfall_devkit/runner/capital_shrub_probe.py --base "$BASE" --out "$OUT/$name" "$@"; }
for s in 0 1; do initial=30000; [[ $s == 1 ]] && initial=90000; run shrub$s --rom "$ROM" --elf "$ELF" --shrub "$s" --initial "$initial"; run control$s --rom "$CONTROL_ROM" --elf "$CONTROL_ELF" --control --shrub "$s" --initial "$initial"; done
run diagonal --rom "$ROM" --elf "$ELF" --diagonal
run diagonal-control --rom "$CONTROL_ROM" --elf "$CONTROL_ELF" --diagonal --control
python tools/ashfall_devkit/runner/capital_cat_contact_probe.py --rom "$ROM" --elf "$ELF" --base "$BASE" --out "$OUT/cat" --case blocked
python tools/ashfall_devkit/runner/capital_vegetation_probe.py --rom "$ROM" --elf "$ELF" --base "$BASE" --out "$OUT/wind-crown"
