#!/usr/bin/env python3
"""Harvest Ankohl's tower module without flattening its terrain or panorama.

This is an unregistered donor package, not a finished Observatory map. TLA
shape flags are retained as source metadata, NOT treated as TBS behaviors.
"""
import argparse
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
import tla_moonlight as t
from composite import Composite
from observatory_desert import donor

RECT = (0, 0, 30, 24)  # vine-bearing first bounds record
LADDER_RECT = (31, 0, 30, 24)  # second bounds record, with wooden ladders


def extract(out, rect=RECT):
    p = t.TLA / 'map/map_031'
    d = t.load(31)
    # Map 031 is reused by scene 32 and 193 with different palettes.
    # Select the actual Ankohl summit (193 / c1), not the first table hit.
    d["palette"] = donor()["palette"]
    x, y, w, h = rect
    assert rect in (RECT, LADDER_RECT)
    assert d['layers'][2][2:4] == [12, 12]
    src = SimpleNamespace(ref=f'ankohl_tower_031_{x}', dir='tla/map_031', d=d)
    comp = Composite()
    # Foreground structure only. Preserve both native structural planes, including
    # ladder overlays; don't bake in the separately scrolling forest/mountains.
    def translate(li, xx, yy):
        words = t.metatile(d, li, x+xx, y+yy)
        if li == 0 and words == (0x2000,)*4:
            # Original tile zero is in the reserved character block: the
            # authored transparent metatile, not missing structural art.
            return (0,)*4
        return comp.translate(src, li, words)
    raw = [[[translate(li, xx, yy) for xx in range(w)]
            for yy in range(h)] for li in (0, 1)]
    comp.finalize()
    assert comp.report()["unresolved_tile_words"] == 0
    out.mkdir(parents=True, exist_ok=True)
    comp.write(out)
    planes = [[[[comp.final_word(v) for v in cell] for cell in row]
               for row in layer] for layer in raw]
    metadata = {}
    for key in ('grid_collision', 'grid_shape', 'shape_grid'):
        plane = t.plane(p / (key + '.tsv'))
        metadata[key] = [plane[(y+yy)*128+x:(y+yy)*128+x+w] for yy in range(h)]
    shapes = [[int(v,0) for v in ln.split()] for ln in (p/'shapes.tsv').read_text().splitlines()[1:] if ln.strip()]
    sources = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
               for f in p.iterdir() if f.is_file()}
    data = dict(source='games/tla/src/map/map_031',source_hashes=sources,
                scene_row=193, rect=rect, layers=planes, native_priority=d['header'][4:7],
                original_layers=d['layers'], shape_definitions=shapes,
                source_terrain=metadata, report=comp.report(),
                status='donor only: adapt TLA shape semantics to TBS, add native climb behaviors, author Suhalla panorama separately, verify transitions and progression before scene registration')
    (out/'tower.json').write_text(json.dumps(data,indent=2)+'\n')
    # Render the two transferred structural planes from the TBS-local sheets,
    # not from a flattened reference screenshot.
    pal = list(Image.open(out/'palette.png').convert('RGB').getdata())
    sheets = [Image.open(out/f'tiles_{c}.png') for c in 'ab']
    layers=[]
    for layer in planes:
        im=Image.new('RGBA',(w*16,h*16))
        for yy,row in enumerate(layer):
            for xx,cell in enumerate(row):
                for k,word in enumerate(cell):
                    idx=word&1023; s=sheets[idx//512]; z=idx%512
                    tile=s.crop((z%32*8,z//32*8,z%32*8+8,z//32*8+8))
                    if word&1024: tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    if word&2048: tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    pix=Image.new('RGBA',(8,8)); pix.putdata([(*pal[(word>>12)*16+(v&15)],255) if v&15 else (0,0,0,0) for v in tile.getdata()]); im.paste(pix,(xx*16+k%2*8,yy*16+k//2*8))
        layers.append(im)
    structure=Image.new('RGBA',layers[0].size)
    for layer in layers: structure.alpha_composite(layer)
    structure.save(out/'tower-alpha.png')
    preview=Image.new('RGBA',layers[0].size,(26,29,33,255))
    for layer in layers: preview.alpha_composite(layer)
    preview.convert('RGB').save(out/'tower-preview.png')
    return data

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--ladders',action='store_true',help='harvest the second bounds record with wooden ladder overlays')
    a=ap.parse_args();d=extract(a.out,LADDER_RECT if a.ladders else RECT);print(json.dumps(d['report'],indent=2))
