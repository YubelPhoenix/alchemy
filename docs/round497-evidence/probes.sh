#!/bin/bash
cd /mnt/data/recovery/ashfall
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/runner:tools/ashfall_devkit/map_factory:.
find ../round497/plans -name '*.json' -print0 | xargs -0 -P 6 -I '{}' bash -c 'p="$1"; n=$(basename "$p" .json); python tools/qa/collision/ashcol.py traverse --plan "$p" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --out "../round497/probes/$n" > "../round497/probes-$n.log" 2>&1' _ '{}'
echo $? > ../round497/probes.exit
