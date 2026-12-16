#!/usr/bin/env bash
set -euo pipefail
kit=${ASHFALL_BUILD_KIT:-/mnt/data/ashfall-recovery/build-kit}
out=${1:?fresh output directory}
export PATH="$kit/tools/deps/usr/bin:$PATH"
export LD_LIBRARY_PATH="$kit/tools/deps/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ASHFALL_MGBA_HOST="$kit/mgba-headless/mgba_host"
export PYTHONPATH=tools/ashfall_devkit/battleforge:tools/ashfall_devkit:tools/ashfall_devkit/runner:.
for mode in accept cancel poor; do
 python tools/ashfall_devkit/runner/capital_repair_probe.py --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base "$kit/qa/pass247/original.sav" --out "$out/$mode" --case "$mode"
done
