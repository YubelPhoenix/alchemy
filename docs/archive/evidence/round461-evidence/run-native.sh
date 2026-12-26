#!/bin/bash
set -euo pipefail
export PYTHONPATH=tools/ashfall_devkit:tools/ashfall_devkit/map_factory:tools/ashfall_devkit/runner:.
: "${ASHFALL_MGBA_HOST:?}" "${BASE:?}" "${ROM:?}" "${ELF:?}" "${CONTROL_ROM:?}" "${CONTROL_ELF:?}" "${OVERLAY:?}" "${OUT:?}"
run(){ local name=$1 script=$2; shift 2; python "tools/ashfall_devkit/runner/$script.py" --rom "$ROM" --elf "$ELF" --base "$BASE" --out "$OUT/$name" "$@"; }
run dust fieldfx_dust_probe --control-rom "$CONTROL_ROM" --control-elf "$CONTROL_ELF" --regression
run motes optical_mote_probe --control-rom "$CONTROL_ROM" --control-elf "$CONTROL_ELF" --regression
run worldstate optical_worldstate_probe
run relay relay_cue_probe --case powered
run cat capital_cat_contact_probe --case blocked
run admission-hall observatory_admission_probe --overlay "$OVERLAY" --case hall
run admission-locked observatory_admission_probe --overlay "$OVERLAY" --case locked
# For separate diagnostic build only, set ROM/ELF/OVERLAY to exact pressure-build artifacts, then run:
# run stress-hall observatory_admission_probe --overlay "$OVERLAY" --case hall --stress
