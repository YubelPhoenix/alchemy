#!/usr/bin/env bash
# Fetch only the compiler/toolchain archives pinned by this source tree.
set -euo pipefail
cd "${1:-.}"
fetch() {
  local path="$1" sha="$2" gnu_path="$3" mirror
  [[ "$sha" =~ ^[0-9a-f]{64}$ ]] || { echo "Missing or invalid checksum for $path" >&2; return 1; }
  mkdir -p "$(dirname "$path")"
  if [[ -f "$path" ]] && printf '%s  %s\n' "$sha" "$path" | sha256sum -c --status; then
    echo "Verified cached archive: $path"
    return 0
  fi
  rm -f "$path.part"
  for mirror in https://ftp.gnu.org/gnu https://ftpmirror.gnu.org/gnu https://mirrors.kernel.org/gnu https://mirror.csclub.uwaterloo.ca/gnu; do
    echo "Fetching $gnu_path from $mirror"
    if curl -fsSL --connect-timeout 15 --max-time 120 -o "$path.part" "$mirror/$gnu_path" &&
       printf '%s  %s\n' "$sha" "$path.part" | sha256sum -c --status; then
      mv "$path.part" "$path"
      return 0
    fi
    rm -f "$path.part"
  done
  echo "All GNU mirrors failed or returned an invalid archive: $gnu_path" >&2
  return 1
}
fetch alchemy-gcc/arm/sources/gcc-2.95.2.tar.gz "$(sed -n 's/^SHA256 := //p' alchemy-gcc/arm/Makefile)" gcc/gcc-2.95.2.tar.gz
fetch tools/out/toolchain/binutils-2.10.tar.gz "$(sed -n 's/^GAS_SHA256 := //p' Makefile)" binutils/binutils-2.10.tar.gz
