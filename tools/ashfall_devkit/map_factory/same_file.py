"""Is a rebuilt map file the installed one? Pictures by size, palette and pixels: a PNG's bytes change with the library that packed it."""
from PIL import Image


def same(a, b):
    if a.read_bytes() == b.read_bytes(): return True
    if a.suffix != '.png': return False
    with Image.open(a) as x, Image.open(b) as y:
        return (x.mode, x.size, x.getpalette(), x.tobytes()) == (y.mode, y.size, y.getpalette(), y.tobytes())
