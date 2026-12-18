#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for f in tools/ashfall_devkit/runner/scenarios/xian-manifest-anonymous.json tools/ashfall_devkit/runner/scenarios/pass457/{altin-supply-entry-retry,kalay-altin-docket-file-retry,kalay-altin-docket-board,kalay-altin-docket-gate-retry}.json; do
 (n=$(basename "$f" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$f" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out "/tmp/r376/native/$n" > "/tmp/r376/native/$n.log" 2>&1; echo $? > "/tmp/r376/native/$n.exit") &
done
wait
