"""Create a separate four-member input for endgame_fixture.py."""
from pathlib import Path
import sys

import save_patch as sp


def prepare(source, output):
    save = sp.Sav(source.read_bytes())
    block = save.buffer(0)
    if [i for i in range(8) if sp.flag_get(block, i)] != [0]:
        raise ValueError("Expected the Isaac-only storm save")
    for i in range(4):
        sp.flag_put(block, i, 1)
    sp.flag_put(block, 0x20, 0)
    order = sp.SAVEBLOCK_OFF + 0x1F8
    block[order:order + 8] = bytes([0, 1, 2, 3, 255, 255, 255, 255])
    save.store(0, block)
    with output.open("xb") as stream:
        stream.write(save.d)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
