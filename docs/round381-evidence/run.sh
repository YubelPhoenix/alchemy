#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for f in tools/ashfall_devkit/runner/scenarios/{round370-contact-east,round371-contact-east,round362-contact-east,pass459/round104/tolbi-list-choices,pass457-content-lalivero-0,pass457-content-lalivero-1,round170-sarah-lalivero}.json; do
 (n=$(basename "$f" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$f" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out "/tmp/r381/native/$n" > "/tmp/r381/native/$n.log" 2>&1; echo $? > "/tmp/r381/native/$n.exit") &
done
wait
