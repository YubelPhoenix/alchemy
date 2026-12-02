#!/usr/bin/env python3
"""Ashfall approved music auditions: disposable local ROMs only.

Heart: The Heart of Calamity (native V9).
???: The Empyrean Requiem (native V7, no custom ghost voice).
Both retain nine native samples. No ROM, sample bank or original audio is
distributed here. The embedded data is the two previously verified IPS patches.

Usage: python tools/music-auditions/build_auditions.py ORIGINAL_ROM_OR_ZIP PINNED_ASHFALL_IPS_OR_ZIP
Requires the exact release at 5d0d7f2ce21c32d740e2690e2b02cce1d4c7633c.
Run only with disposable saves in mGBA 0.10.5; these are NOT production ROMs.
44 existing BGM slots are redirected independently in each audition; do not
combine patches or apply them to another build. No campaign routing is changed
by adding this tool to the repository.

Static QA: 1110/1090 notes; 13/12 peak note gates; 48/46.667 second loops.
Tempo of the second theme rounded from 143 to 144 BPM.
Runtime playback, channel allocation, sound effects contention, loop seams,
and native balance remain unverified. Listen over two loops and during combat.
"""
import argparse
import base64
import hashlib
import lzma
from pathlib import Path
import zipfile

ORIGINAL_SHA = "c14f1151897e8d73f25ffdd67e21eebb6dc57973ff2458872ee89fa9060aaca1"
BASE_SHA = "b3814fd7ad32a2bf3be36c736f6b830464b08b04088d50d9b117d61593406173"
PAYLOAD_SHA = "8c0256824c8b45ca8907dfba5cf24ea8c436b281c34e3f5b5c82e91858dbff21"
THEMES = (
    ("The_Heart_of_Calamity", 5012, "d0e0c9ed51515b6ea226a48e28c4cd9b093e2dcad7c38f9413248dcc68e31286", "051598eeaac6846975c4901452c23cb2c4ff2957ae71165693a0d0e82824368e"),
    ("The_Empyrean_Requiem", 4988, "8a96661eaad9265228aab636a87ced1c9d8ac7eb055d13d02069b1dbfc1fbaae", "4a6486af0315634903af963eaa60237f7dc3ac78367511d8bb18e9162d7c30cf"),
)
PATCH_DATA = (
    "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"
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read_member(path, suffix):
    if path.suffix.lower() != ".zip":
        return path.read_bytes()
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith(suffix)]
        if len(names) != 1:
            raise ValueError(f"{path}: expected exactly one {suffix} file")
        return z.read(names[0])

def apply_ips(source, patch):
    if patch[:5] != b"PATCH":
        raise ValueError("Not an IPS patch")
    out = bytearray(source)
    pos = 5
    def take(n):
        nonlocal pos
        if pos + n > len(patch):
            raise ValueError("Truncated IPS")
        value = patch[pos:pos+n]
        pos += n
        return value
    while True:
        raw = take(3)
        if raw == b"EOF":
            break
        offset = int.from_bytes(raw, "big")
        count = int.from_bytes(take(2), "big")
        if count:
            data = take(count)
        else:
            count = int.from_bytes(take(2), "big")
            data = take(1) * count
        end = offset + len(data)
        if end > len(out):
            out.extend(b"\0" * (end - len(out)))
        out[offset:end] = data
    if len(patch) - pos == 3:
        size = int.from_bytes(take(3), "big")
        out = out[:size] + b"\0" * max(0, size - len(out))
    if pos != len(patch):
        raise ValueError("Unexpected IPS footer")
    return bytes(out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("ashfall", type=Path)
    parser.add_argument("--out", type=Path, default=Path("music_auditions"))
    args = parser.parse_args()
    original = read_member(args.original, ".gba")
    if sha(original) != ORIGINAL_SHA:
        raise ValueError("Original ROM hash mismatch")
    base = apply_ips(original, read_member(args.ashfall, ".ips"))
    if sha(base) != BASE_SHA:
        raise ValueError("Pinned Ashfall build hash mismatch")
    payload = lzma.decompress(base64.b64decode(PATCH_DATA, validate=True))
    if sha(payload) != PAYLOAD_SHA:
        raise ValueError("Embedded payload hash mismatch")
    pos = 0
    outputs = []
    for name, size, patch_sha, rom_sha in THEMES:
        patch = payload[pos:pos+size]
        pos += size
        if sha(patch) != patch_sha:
            raise ValueError("Audition patch hash mismatch")
        rom = apply_ips(base, patch)
        if sha(rom) != rom_sha:
            raise ValueError("Candidate ROM hash mismatch")
        outputs.append((args.out / (name + "_AUDITION_ONLY.gba"), rom))
    if pos != len(payload):
        raise ValueError("Unexpected patch data")
    if any(path.exists() for path, _ in outputs):
        raise FileExistsError("Will not overwrite any existing audition ROM")
    args.out.mkdir(parents=True, exist_ok=True)
    for path, rom in outputs:
        with path.open("xb") as f:
            f.write(rom)
        print(path, sha(rom))

if __name__ == "__main__":
    main()
