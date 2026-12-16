#!/bin/bash
set -u
cd /mnt/data/ashfall-recovery/r403-narrative-subset
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
export PATH=/mnt/data/ashfall-recovery/build-kit/tools/deps/usr/bin:$PATH
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
base=/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav; d=/mnt/data/r458; rom=out/tbs-en/tbs-en.gba; elf=out/tbs-en/tbs-en.elf
run(){ local name=$1 script=$2; shift 2; python "tools/ashfall_devkit/runner/$script.py" --rom "$rom" --elf "$elf" --base "$base" --out "$d/$name" "$@" >"$d/$name.log" 2>&1; echo $? >"$d/$name.exit"; }
run wind-smoke capital_wind_probe --case smoke &
run wind-transfer capital_wind_probe --case firefly --travel &
run cat capital_cat_contact_probe --case blocked &
run ripple-day capital_ripple_probe --control-rom "$d/control.gba" --control-elf "$d/control.elf" --case day &
run resident capital_resident_probe --case day --travel &
run crown capital_vegetation_probe &
wait
