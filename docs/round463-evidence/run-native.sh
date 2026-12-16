#!/bin/bash
set -euo pipefail
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
: "${ASHFALL_MGBA_HOST:?}" "${BASE:?}" "${ROM:?}" "${ELF:?}" "${CONTROL_ROM:?}" "${CONTROL_ELF:?}" "${OUT:?}"
run(){ python tools/ashfall_devkit/runner/capital_square_staging_probe.py --base "$BASE" "$@"; }
for a in south north east west; do
 run --rom "$ROM" --elf "$ELF" --out "$OUT/$a-candidate" --approach "$a"
 run --rom "$CONTROL_ROM" --elf "$CONTROL_ELF" --out "$OUT/$a-control" --approach "$a" --control
done
for a in southwest southeast northwest northeast; do run --rom "$ROM" --elf "$ELF" --out "$OUT/$a-night" --approach "$a" --initial 90000; done
for a in south west; do run --rom "$ROM" --elf "$ELF" --out "$OUT/$a-motion" --approach "$a" --motion; done
python tools/ashfall_devkit/runner/capital_cat_contact_probe.py --rom "$ROM" --elf "$ELF" --base "$BASE" --out "$OUT/cat" --case blocked
python tools/ashfall_devkit/runner/capital_vegetation_probe.py --rom "$ROM" --elf "$ELF" --base "$BASE" --out "$OUT/crown"
