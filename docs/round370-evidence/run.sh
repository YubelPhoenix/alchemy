#!/bin/bash
cd /tmp/ash365
export ASHFALL_MGBA_HOST=/tmp/r365/kit/mgba-headless/mgba_host
printf '%s\n' tools/ashfall_devkit/runner/scenarios/round370-*.json | xargs -P 4 -I{} bash -c 'p="$1"; n=$(basename "$p" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$p" --backend headless --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base-save /tmp/r365/diagnostic-base.sav --out /tmp/r370/native/"$n" > /tmp/r370/native/"$n".log 2>&1' _ {}
