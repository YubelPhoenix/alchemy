#!/bin/bash
cd /tmp/ash365
export ASHFALL_MGBA_HOST=/tmp/r365/kit/mgba-headless/mgba_host
printf '%s\n' tools/ashfall_devkit/runner/scenarios/round360-{heart,mystery,fuchin-1,altin-1}.json tools/ashfall_devkit/runner/scenarios/round363-xian-east.json | xargs -P 4 -I{} bash -c 'p="$1"; n=$(basename "$p" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$p" --backend headless --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base-save /tmp/r365/diagnostic-base.sav --out /tmp/r367/earlier/"$n" > /tmp/r367/earlier/"$n".log 2>&1' _ {}
