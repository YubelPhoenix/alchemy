"""Pack native TLA Vengeance sprites for TBS's double-width affine canvas."""
import argparse
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'games/tla/src/graphics/battle_fx'
DEST = ROOT / 'games/tbs/src/graphics/battle_anims/vengeance.bin'


def pack():
    images = [Image.open(SOURCE / f'sheet_0b0_{i:02d}.png') for i in range(4)]
    assert [im.size for im in images] == [(88, 192), (17, 12), (51, 12), (14, 13)]
    palette = images[0].getpalette()[:192]
    result = struct.pack('<64H', *[
        (palette[i*3] >> 3) | ((palette[i*3+1] >> 3) << 5) | ((palette[i*3+2] >> 3) << 10)
        for i in range(64)])
    for im in images:
        assert im.mode == 'P' and im.getpalette()[:192] == palette
        assert im.getextrema()[1] < 64
        result += im.resize(((im.width+1)//2, im.height), Image.Resampling.NEAREST).tobytes()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    data = pack()
    if args.check:
        assert DEST.read_bytes() == data, 'Vengeance art differs from original TLA inputs'
    else:
        DEST.write_bytes(data)
