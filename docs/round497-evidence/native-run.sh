#!/bin/bash
cd /mnt/data/recovery/ashfall
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/runner:tools/ashfall_devkit/map_factory:.
O=../round497
base=/mnt/data/ashfall-recovery/build-kit/qa/pass247/original.sav
run() { name=$1; scenario=$2; save=$3; python tools/ashfall_devkit/runner/ashfall_runner.py "$scenario" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save "$save" --out "$O/native/$name" > "$O/$name.log" 2>&1; echo $? > "$O/$name.exit"; }
run victory ../round495/victory.json ../round495/routing-party.sav &
run legacy ../round495/legacy-v2.json "$base" &
for i in grate-entry grate-hall grate-cell crack-cell grate-treatment; do run "$i" "$O/$i.json" "$base" & done
wait
