#!/bin/bash
# How much room the sprite pictures leave before the point where the next part of the ROM must begin (main.ld, rom_tail_01).
# Run before a push that adds a sprite: too much there stops the official link with "cannot move location counter backwards".
# Pictures that do not fit go under the last "frames c" row of layout.tsv. usage: picturecheck.sh      needs: make tools
set -eu; cd "$(dirname "$0")/../.."; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
LIMIT=$((0x08344000-0x08185000))
S=games/tbs/src/graphics/sprite; had=0; [ -e $S/sprites.spriteblocks ] && had=1
tools/out/ags-graphics $S/sprites.tsv $S/sprites.spriteblocks
total=36   # the far-call table and lookup, which this does not assemble (measured against build 51203492641)
for o in $(awk -F'\t' '$2=="rom_tail_01"{print $3"|"$4}' games/tbs/objects.tsv | sort -u); do f=${o%%|*}; sec=${o##*|}; [ -e "$f.s" ] || continue
 b=$W/$(basename "$f").o; [ -e "$b" ] || arm-none-eabi-as --defsym TBS_EDITION_EN=1 -I. -mcpu=arm7tdmi -mthumb-interwork -o "$b" "$f.s"
 n=$(arm-none-eabi-size -A "$b" | awk -v s="$sec" '$1==s{print $2}'); total=$((total+${n:-0})); echo "$sec ${n:-0} $f"; done
[ $had = 1 ] || rm -f $S/sprites.spriteblocks
echo "used $total of $LIMIT, free $((LIMIT-total))"; [ $total -le $((LIMIT-256)) ]
