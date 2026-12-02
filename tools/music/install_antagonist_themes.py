#!/usr/bin/env python3
"""Emit relocatable approved battle sequences; never apply audition ROM redirects."""
import base64
import hashlib
import lzma
import runpy
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'games/tbs/sound/songs/mus_ashfall_antagonists.s'
VOICE = 0x080fba78
ROM_BASE = 0x08000000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def u32(data, at):
    return struct.unpack_from('<I', data, at)[0]


def emit_bytes(data):
    return ['\t.byte ' + ', '.join(f'0x{x:02x}' for x in data[i:i+16])
            for i in range(0, len(data), 16)]


# Stock Saturos/Fusion Dragon use initial track VOL values around 47-100,
# with emphatic notes often at velocity 100-127. The audition's melodic
# tracks were much quieter (VOL 26-59 and velocity commonly 40-75).
# Keep bass and percussion relatively restrained; do not change global SFX.
BATTLE_VOLUMES = {
    'sound_ashfall_heart': (100, 65, 76, 52, 88, 86, 96, 100, 74),
    'sound_ashfall_mystery': (100, 62, 90, 42, 88, 84, 94, 96, 88),
}
VELOCITY_PERCENT = (125, 120, 120, 100, 115, 115, 112, 112, 120)


def master_track(data, symbol, index):
    """Adjust only VOL/velocity operands; preserve all timing and note keys."""
    out = bytearray(data)
    pos = 0
    volumes = 0
    while pos < len(out):
        op = out[pos]
        pos += 1
        if 0x81 <= op <= 0xb0:
            continue
        if op in (0xbc, 0xbb, 0xbd, 0xbe, 0xbf):
            require(pos < len(out) and out[pos] < 128, 'control operand')
            if op == 0xbe:
                out[pos] = BATTLE_VOLUMES[symbol][index]
                volumes += 1
            pos += 1
        elif op >= 0xd0 or op == 0xcf:
            require(pos+1 < len(out) and out[pos] < 128 and out[pos+1] < 128,
                    'explicit note operands')
            vel = out[pos+1]
            out[pos+1] = min(127, (vel * VELOCITY_PERCENT[index] + 50) // 100)
            pos += 2
            if op >= 0xd0 and pos < len(out) and out[pos] < 128:
                pos += 1
        elif op == 0xce:
            require(pos < len(out) and out[pos] < 128, 'tie end key')
            pos += 1
        else:
            raise ValueError(f'unexpected approved track command {op:02x}')
    require(volumes == 1 and len(out) == len(data), 'one static volume per track')
    return bytes(out)


def emit_song(patch, symbol, expected_size):
    require(patch[:5] == b'PATCH' and patch[-3:] == b'EOF', 'IPS envelope')
    records = []
    pos = 5
    while pos < len(patch)-3:
        require(pos+5 <= len(patch)-3, 'truncated record')
        offset = int.from_bytes(patch[pos:pos+3], 'big')
        size = int.from_bytes(patch[pos+3:pos+5], 'big')
        pos += 5
        require(size > 0 and pos+size <= len(patch)-3, 'unsupported IPS record')
        records.append((offset, patch[pos:pos+size]))
        pos += size
    require(pos == len(patch)-3 and len(records) == 48, 'record count')
    offset, data = records[-1]
    require(len(data) == expected_size and offset % 4 == 0, 'payload size/alignment')
    redirects = [r[1] for r in records[:-1]]
    require(all(len(r) == 4 and r == redirects[0] for r in redirects), 'header pointers')
    base = ROM_BASE + offset
    header = u32(redirects[0], 0) - base
    require(header == len(data)-44 and data[header:header+4] == bytes((9,0,0,0xb2)), 'song header')
    require(u32(data, header+4) == VOICE, 'voice group')
    tracks = [u32(data, header+8+4*i)-base for i in range(9)]
    require(tracks[0] == 0 and sorted(set(tracks)) == tracks and tracks[-1] < header and all(t%4 == 0 for t in tracks), 'track offsets')
    lines = []
    for i,(start,end) in enumerate(zip(tracks, tracks[1:]+[header])):
        label = f'{symbol}_track_{i}'
        tail = b'\xb2' + struct.pack('<I',base+start) + b'\xb1'
        block = data[start:end]
        jump = block.rfind(tail)
        require(jump >= 0 and len(block)-jump-len(tail) < 4 and not any(block[jump+len(tail):]), 'loop relocation')
        lines += ['\t.balign 4', label+':'] + emit_bytes(master_track(block[:jump], symbol, i))
        lines += ['\t.byte 0xb2', '\t.4byte '+label, '\t.byte 0xb1']
    lines += ['\t.balign 4', '\t.global '+symbol, symbol+':', '\t.byte 9, 0, 0, 178', '\t.4byte Sound_BgmVoices']
    lines += ['\t.4byte '+f'{symbol}_track_{i}' for i in range(9)]
    return lines


def main():
    source = runpy.run_path(str(ROOT / 'tools/music-auditions/build_auditions.py'))
    payload = lzma.decompress(base64.b64decode(source['PATCH_DATA'], validate=True))
    require(digest(payload) == source['PAYLOAD_SHA'], 'audition payload hash')
    require(len(source['THEMES']) == 2, 'theme count')
    lines = ['\t.section .rodata', '@ Generated from approved native sequences; no ROM offsets retained.']
    pos = 0
    for entry, name, symbol, size in zip(source['THEMES'], ('The_Heart_of_Calamity','The_Empyrean_Requiem'), ('sound_ashfall_heart','sound_ashfall_mystery'), (4576,4552)):
        require(entry[0] == name, 'theme identity')
        patch = payload[pos:pos+entry[1]]
        pos += entry[1]
        require(digest(patch) == entry[2], 'patch hash')
        lines += emit_song(patch, symbol, size)
    require(pos == len(payload), 'payload length')
    OUTPUT.write_text('\n'.join(lines)+'\n', encoding='ascii')


if __name__ == '__main__':
    main()
