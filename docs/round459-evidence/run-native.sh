#!/bin/bash
cd /mnt/data/ashfall-recovery/r403-narrative-subset
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/runner:.
export PATH=/mnt/data/ashfall-recovery/build-kit/tools/deps/usr/bin:$PATH
export ASHFALL_MGBA_HOST=/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host
run(){ n=$1; shift; python tools/ashfall_devkit/runner/summon_native_probe.py --rom out/tbs-en/tbs-en.gba --elf out/tbs-en/tbs-en.elf --base /mnt/data/r457/check-base.sav --out /mnt/data/r459/$n --summon 4 --finish --reward-feedback --finish-plan "$@" >/mnt/data/r459/$n.log 2>&1; echo $? >/mnt/data/r459/$n.exit; }
run physical attack attack attack attack &
run mixed attack attack psy:0 psy:0 &
wait
