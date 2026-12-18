#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for f in tools/ashfall_devkit/runner/scenarios/{pass457/sheba-palace-request-diagnostic,pass457/sarah-sheba-report-diagnostic,round371-pre-colosso,pass457-content-babi-scholar}.json; do
 (n=$(basename "$f" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$f" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out "/tmp/r378/native/$n" > "/tmp/r378/native/$n.log" 2>&1; echo $? > "/tmp/r378/native/$n.exit") &
done
wait
