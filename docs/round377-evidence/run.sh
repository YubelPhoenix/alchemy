#!/bin/bash
cd /tmp/ashfall
export ASHFALL_MGBA_HOST=/tmp/buildkit/mgba-headless/mgba_host
for f in tools/ashfall_devkit/runner/scenarios/{round358-lamakan-0,pass457-tolbi-dice-player,pass457/lamakan-ash-detour-exit,pass459/round104/tolbi-list-choices}.json; do
 (n=$(basename "$f" .json); python tools/ashfall_devkit/runner/ashfall_runner.py "$f" --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --backend headless --base-save /tmp/r372-base-boot/native-save-13.sav --out "/tmp/r377/native/$n" > "/tmp/r377/native/$n.log" 2>&1; echo $? > "/tmp/r377/native/$n.exit") &
done
wait
