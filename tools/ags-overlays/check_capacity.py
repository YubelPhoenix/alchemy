#!/usr/bin/env python3
"""Check all allocated ELF sections, including BSS, against gOverlayArea."""
import pathlib
import struct
import sys
BASE, LIMIT = 0x02008000, 0x02010000
WARN_FREE = 2048
TARGET_FREE = 4096

def measure(path):
    data = path.read_bytes()
    if len(data) < 52 or data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError('expected little-endian ELF32')
    h = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    if h[1:3] != (2, 40):
        raise ValueError('expected linked ARM executable')
    off, stride, count = h[6], h[11], h[12]
    if stride != 40 or not count or off < 52 or off + stride * count > len(data):
        raise ValueError('invalid section table')
    sections = []
    for i in range(count):
        _, typ, flags, addr, pos, size, *_ = struct.unpack_from('<10I', data, off+i*stride)
        if flags & 2 and size:
            if typ != 8 and pos + size > len(data):
                raise ValueError('truncated allocated section')
            if addr < BASE or addr+size > LIMIT:
                raise ValueError('allocated section crosses gOverlayArea boundary')
            sections.append((addr,size))
    if not sections or min(a for a,_ in sections) != BASE:
        raise ValueError('missing overlay base')
    used=max(a+s for a,s in sections)-BASE
    return used, LIMIT-BASE-used

def main():
    if len(sys.argv)<2:
        return 2
    failed=False
    for name in sys.argv[1:]:
        path=pathlib.Path(name)
        try:
            used,free=measure(path)
        except (ValueError,OSError,struct.error) as exc:
            print(f'ERROR {path.name}: {exc}',file=sys.stderr);failed=True;continue
        level = "WARNING " if free < WARN_FREE else "ADVISORY " if free < TARGET_FREE else ""
        print(f'{level}{path.name}: {used}/32768 bytes, {free} bytes free')
    return int(failed)

if __name__=='__main__':
    sys.exit(main())
