#!/usr/bin/env python3
"""Diagnostic mGBA walks near the existing Nythera exterior layer repairs.

Uses the normal saved-position diagnostic and physical movement input. Checks
the installed map words and captures native screenshots; a pass is not author
visual approval or evidence of natural campaign progression.
"""
import argparse
import struct
from pathlib import Path

from PIL import Image
from play import Game
from scenewatch import await_input_ready

SCENE = "NorthroadMoonlightVillage"
# Exact source-review locations (actor-space starts; art targets in screen-
# world pixels). Each movement has been checked against current source terrain.
PROBES = (
    ("west-upper-tree", (56, 264), 96, "RIGHT", [(25, 110)]),
    ("west-upper-scuff", (184, 168), 96, "RIGHT", [(88, 66)]),
    ("west-scuff", (88, 312), 96, "RIGHT", [(88, 210)]),
    ("bridge-scuffs", (328, 264), 96, "LEFT", [(248, 162), (328, 162), (408, 162)]),
    ("east-upper", (584, 280), 96, "RIGHT", [(568, 178), (610, 198)]),
    ("east-middle-tree", (616, 376), 64, "UP", [(633, 318)]),
    ("moon-bank", (168, 584), 32, "RIGHT", [(168, 536)]),
    ("east-lower-tree", (616, 680), 32, "LEFT", [(610, 647)]),
    ("south-scuff", (408, 712), 32, "RIGHT", [(408, 674)]),
)
SCUFFS = ((5, 4), (15, 10), (20, 10), (25, 10), (35, 11), (5, 13), (25, 42))
# Runtime grid includes layer offset: 42 columns for middle, 54 rows for foreground.
GRID = tuple((x+42, z, 481) for x,z in SCUFFS) + tuple((x,z+54,0) for x,z in SCUFFS) + (
    (10,33,549), (52,33,688), (10,87,0),
    (1,60,0), (38,66,570), (38,94,0), (39,73,0),
)
DIRECTION = {"RIGHT": (1,0), "LEFT": (-1,0), "UP": (0,-1)}


def check_words(g):
    for x,z,expected in GRID:
        got = struct.unpack("<H", g.cell(x,z)[:2])[0] & 0xfff
        if got != expected:
            raise RuntimeError(f"installed grid {x},{z}: expected {expected:#x}, got {got:#x}")
    print(f"{len(GRID)} installed grid metatile words match the candidate")


def probe(name, at, height, key, targets, out):
    g, before, after = None, None, None
    try:
        g = Game(SCENE, 1, at,
                 on=("FLAG_MOONLIGHT_ATTACK_SEEN", "FLAG_NYTHERA_JEZERA_TALKED"),
                 party=(0,1,2,3), fresh=False)
        g.advance(1)
        await_input_ready(g, SCENE)
        initial = g.person(0)
        before = g.frame().copy()
        print(name, "start", (initial.x,initial.y,initial.z), "camera", g.camera(), "art targets", targets)
        assert not g.flag("FLAG_MENU_OPEN") and not g.busy(), "no free field control"
        assert abs(initial.x-at[0]) <= 2 and abs(initial.z-at[1]) <= 2, "diagnostic position not preserved"
        assert abs(initial.y-height) <= 2, "unexpected native ground height"
        check_words(g)
        dx,dz = DIRECTION[key]
        for _ in range(12):
            g.hold([key], 3)
            current = g.person(0)
            if not current or g.scene()!=SCENE or g.busy() or g.flag("FLAG_MENU_OPEN"):
                raise RuntimeError("unexpected transition during field walk")
            along = (current.x-initial.x)*dx+(current.z-initial.z)*dz
            across = abs((current.x-initial.x)*dz-(current.z-initial.z)*dx)
            if along >= 12:
                break
        after = g.frame().copy()
        print(name,"end",(current.x,current.y,current.z),"camera",g.camera(),"displacement",round(along,2),round(across,2))
        assert 12 <= along <= 18 and across <= 4 and abs(current.y-height)<=2, "walk did not follow level source lane"
        check_words(g)
        return True
    except Exception as e:
        print(name, "NOT VERIFIED:", repr(e))
        if g is not None:
            try: after = g.frame().copy()
            except Exception: pass
        return False
    finally:
        images = [x for x in (before,after) if x is not None]
        if images:
            sheet = Image.new("RGB",(240*len(images),160))
            for i, frame in enumerate(images):
                sheet.paste(frame.convert("RGB"),(i*240,0))
            sheet.save(out/f"nythera-layer-{name}.png")
        if g is not None: g.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    results=[probe(*case,args.out) for case in PROBES]
    print(f"Native Nythera lanes: {sum(results)}/{len(results)} pass; screenshots require visual review")
    return int(not all(results))


if __name__=="__main__":
    raise SystemExit(main())
