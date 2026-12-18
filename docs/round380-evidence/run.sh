#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for f in tools/ashfall_devkit/runner/scenarios/{mogall-rescue-splint,pass457/kalay-altin-docket-file-retry,pass457/sheba-palace-request-diagnostic,pass459/round104/tolbi-list-choices,round366-xian-east,xian-manifest-anonymous}.json; do
 (n=$(basename "$f" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$f" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out "/tmp/r380/native/$n" > "/tmp/r380/native/$n.log" 2>&1; echo $? > "/tmp/r380/native/$n.exit") &
done
wait
