#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for n in pass459-lamakan-sentinel-decline lamakan-return-upper-trace round377-lamakan-detour-decline; do
 python tools/ashfall_devkit/runner/ashfall_runner.py tools/ashfall_devkit/runner/scenarios/$n.json --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out /tmp/r377/native/$n
done
