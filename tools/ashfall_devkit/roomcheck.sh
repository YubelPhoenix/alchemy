#!/bin/bash
# Compile scenes with the game's own compiler before pushing, and check what the official link would refuse:
# errors, engine calls missing from the room's import list, and how much the room's code grew.
# usage: roomcheck.sh BASE_COMMIT scene/venus_lighthouse [scene/lalivero ...]     (BASE: the last commit whose official build passed)
# One-time setup, no ROM needed: make tools; make -C alchemy-gcc gcc
set -u; R=$(cd "$(dirname "$0")/../.." && pwd); cd "$R"; W=${TMPDIR:-/tmp}/roomcheck; B=$1; shift; CC=$R/alchemy-gcc/build/gcc
INC="-Igames/tbs/include $(for d in battle field game graphics lib menu sound system; do echo -Igames/tbs/include/$d; done)"
rm -rf "$W/old"; mkdir -p "$W/old" "$W/n" "$W/o"; git archive "$B" games/tbs/src games/tbs/include games/tbs/text/en.po | tar x -C "$W/old"
cc(){ mkdir -p "$1/.gen/text"; "$R/tools/out/ags-text" "$1/games/tbs/text/en.po" "$1/.gen/text/msg_ids.h" --header --as-value >/dev/null || exit 1
 (cd "$1"; "$CC/xgcc" -B"$CC/" -O2 -mthumb -mthumb-interwork -nostdinc -fcall-used-r4 $INC -DTBS_EDITION_EN=1 -I.gen -S -o "$3.s" "games/tbs/src/$2.c" 2>&1 | grep -vE "warning|In function|At top level|In file included|^ +from" ; arm-none-eabi-as -mcpu=arm7tdmi -mthumb -mthumb-interwork -o "$3.o" "$3.s" 2>&1 | grep -i error | head -5); }
fail=0
for f in "$@"; do n=$(basename "$f"); rm -f "$W/o/$n.o" "$W/n/$n.o"; cc "$W/old" "$f" "$W/o/$n"; cc "$R" "$f" "$W/n/$n"; imp=games/tbs/src/$(dirname "$f")/import/$n.s
 [ -f "$W/n/$n.o" ] || { echo "FAIL $n does not compile"; fail=1; continue; }
 for s in $(comm -13 <(arm-none-eabi-nm -u "$W/o/$n.o" | awk '{print $2}' | sort) <(arm-none-eabi-nm -u "$W/n/$n.o" | awk '{print $2}' | sort)); do case $s in Msg*|Tower_*|Garet_*|NerethDoor_*|Crystal_*|PushedStone_*|SceneId_*|ResourceId_*|g[A-Z]*) continue;; esac
  grep -q "import\.$s," "$imp" || { echo "FAIL $n calls $s, which is not in $imp"; fail=1; }; done
 a=$(arm-none-eabi-size "$W/o/$n.o" | awk 'NR==2{print $4}'); b=$(arm-none-eabi-size "$W/n/$n.o" | awk 'NR==2{print $4}'); echo "ok   $n $a -> $b bytes ($((b-a)))"
done; rm -rf .gen; exit $fail
