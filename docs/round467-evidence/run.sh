#!/bin/bash
set -euo pipefail
kit=/mnt/data/ashfall-recovery/build-kit
export PATH="$kit/tools/deps/usr/bin:$PATH" LD_LIBRARY_PATH="$kit/tools/deps/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" ASHFALL_MGBA_HOST="$kit/mgba-headless/mgba_host" PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
python tools/ashfall_devkit/runner/lighting_coverage_probe.py --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base "$kit/qa/pass247/original.sav" --out "$1" "${@:2}"
