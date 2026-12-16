#!/bin/bash
cd /mnt/data/ashfall-recovery/r403-narrative-subset
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
base=/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav; d=/mnt/data/r456; rom=out/tbs-en/tbs-en.gba; elf=out/tbs-en/tbs-en.elf
run(){ local name=$1 script=$2; shift 2; python "tools/ashfall_devkit/runner/$script.py" --rom "$rom" --elf "$elf" --base "$base" --out "$d/$name" "$@" >"$d/$name.log" 2>&1; echo $? >"$d/$name.exit"; }
run footprints fieldfx_footprint_probe --control-rom "$d/tbs-en.gba" --control-elf "$d/tbs-en.elf" --regression &
run motes optical_mote_probe --control-rom "$d/tbs-en.gba" --control-elf "$d/tbs-en.elf" --regression &
run ripple-day capital_ripple_probe --control-rom "$d/tbs-en.gba" --control-elf "$d/tbs-en.elf" --case day &
run ripple-night capital_ripple_probe --control-rom "$d/tbs-en.gba" --control-elf "$d/tbs-en.elf" --case night &
run ripple-far capital_ripple_probe --control-rom "$d/tbs-en.gba" --control-elf "$d/tbs-en.elf" --case far &
run canopy-day capital_canopy_probe --initial 30000 &
run canopy-night capital_canopy_probe --initial 90000 &
wait
