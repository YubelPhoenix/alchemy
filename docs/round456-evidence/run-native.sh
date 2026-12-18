#!/bin/bash
set -u
cd /mnt/data/ashfall-recovery/r403-narrative-subset
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
base=/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav; d=/mnt/data/r456; rom=out/tbs-en/tbs-en.gba; elf=out/tbs-en/tbs-en.elf
run(){ local name=$1 script=$2; shift 2; python "tools/ashfall_devkit/runner/$script.py" --rom "$rom" --elf "$elf" --base "$base" --out "$d/$name" "$@" >"$d/$name.log" 2>&1; echo $? >"$d/$name.exit"; }
run wind-smoke capital_wind_probe --case smoke &
run wind-transfer capital_wind_probe --case firefly --travel &
run crown capital_vegetation_probe &
run resident capital_resident_probe --case day --travel &
run sound capital_soundscape_probe --case day --walk &
run cat capital_cat_contact_probe --case blocked &
run optical-transfer optical_worldstate_probe &
run relay relay_cue_probe --case powered &
run summit summit_cue_probe &
run locked optical_pulse_probe --case locked &
wait
