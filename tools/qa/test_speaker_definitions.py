"""Verify native linked dialogue voice metadata; does not certify audible playback.
Usage: python tools/qa/test_speaker_definitions.py ROM ELF [--nm NM]
"""
import argparse
import struct
import subprocess
from pathlib import Path

# Sprite id -> first native voice sound, independently specified by character.
EXPECTED = {
    72:276, 73:284, 74:276, 75:276, 76:272, 77:284, 78:276,
    79:280, 80:276, 81:264, 82:260, 83:272, 84:280, 85:272,
    86:276, 87:284, 88:284,
    # Jenna, Mia, Menardi, Heart, Ash Jenna, Kegare, Sarah, commander.
    3:268, 5:268, 33:276, 69:268, 94:268, 95:268, 129:268, 490:276,
    # Nythera residents share one field sprite.
    449:276,
    # Jezera before and after the Nythera reveal.
    499:268, 515:268,
    # Male and silent controls.
    0:272, 1:272, 2:272, 20:0, 0xffff:272,
}


def read_table(rom, elf, nm):
    lines = subprocess.check_output([nm, '-S', str(elf)], text=True).splitlines()
    row = next(line.split() for line in lines if line.endswith(' gSpeakerDefinitions'))
    address, size = (int(value, 16) for value in row[:2])
    assert size % 4 == 0 and 0x08000000 <= address < 0x0A000000
    data = Path(rom).read_bytes()
    offset = address - 0x08000000
    assert offset + size <= len(data)
    return list(struct.iter_unpack('<HBB', data[offset:offset+size]))


def validate(rows):
    assert rows[-1] == (0xffff, 16, 0), 'missing or incorrect fallback'
    assert len({row[0] for row in rows}) == len(rows), 'duplicate speaker IDs'
    assert all(value in (*range(0, 29, 4), 255) for _, value, _ in rows)
    by_id = {sprite: (0 if value == 255 else 256+value) for sprite, value, _ in rows}
    for sprite, expected in EXPECTED.items():
        assert by_id.get(sprite) == expected, (sprite, by_id.get(sprite), expected)
        print(f'PASS sprite {sprite:3}: {expected}')
    print(f'PASS {len(EXPECTED)} voice assignments; {len(rows)} unique linked rows; terminal fallback intact')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom'); p.add_argument('elf'); p.add_argument('--nm', default='arm-none-eabi-nm')
    a = p.parse_args(); validate(read_table(a.rom, a.elf, a.nm))
