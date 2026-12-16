#!/usr/bin/env python3
"""Static local-map graphics guard. Requires Pillow and the existing editor viewer.
MapGrid_LoadMap loads 14 palette banks (0x1c0 bytes) and three 0x4000-byte
4bpp sheets. Local asset directories are checked, not shared ROM-only resources.
Unused metatile rows may refer to unused banks; only grid-referenced rows are
checked for bank ownership. This is not visual or compiled-resource acceptance.
"""
import argparse, json, re
from pathlib import Path
from PIL import Image
import viewer

NAMES=('palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png')

def local_binary_names(d):
    """Only graphics incbins owned by this map, not other maps or shared sets."""
    d=Path(d); asm=d/'map.s'
    if not asm.is_file(): return set()
    paths=re.findall(r'^\s*\.incbin\s+"([^"\n]+)"', asm.read_text(), re.M)
    return {Path(p).name for p in paths if Path(p).name in BINARIES
            and (len(Path(p).parts)==1 or Path(p).parent.name==d.name)}


def required_names(d):
    """Validate the PNG for each locally owned resource slot independently.

    Hybrid maps may embed a single local sheet and borrow the rest via gMaps.
    Existing PNGs are checked too. Missing locally referenced PNGs still fail.
    The linked-resource audit checks borrowed resources against the ROM.
    Unregistered loose asset directories retain the full-set requirement.
    """
    d=Path(d)
    owned=local_binary_names(d)
    if not (d/'map.s').is_file(): return NAMES
    return tuple(n for n,b in zip(NAMES,BINARIES) if b in owned or (d/n).exists())

def check_map(d):
    d=Path(d); errors=[]
    def bad(msg): errors.append(msg)
    for name in required_names(d):
        p=d/name
        try:
            with Image.open(p) as im:
                im.load()
                if im.mode != 'P': bad(f'{name}: expected indexed PNG'); continue
                w,h=im.size; lo,hi=im.getextrema()
                if name=='palette.png':
                    if (w,h)!=(16,14): bad(f'{name}: expected 16x14 palette')
                    if hi>=224: bad(f'{name}: palette index exceeds 223')
                    # The encoder serializes PLTE order, not pixel traversal order.
                    # The preview uses pixel traversal; reject a disagreement.
                    palette=im.getpalette() or []
                    if list(im.getdata()) != list(range(224)):
                        bad(f'{name}: expected palette pixels in native index order 0..223')
                    if len(palette) not in (672,768):
                        bad(f'{name}: expected 224 entries (or 256 with zero padding)')
                    elif len(palette)==768 and any(palette[672:]):
                        bad(f'{name}: nonzero colors in unloaded banks 14/15')
                    if any(c&7 for c in palette):
                        bad(f'{name}: colors not exactly representable as native RGB555')
                    if 'transparency' in im.info:
                        alpha=im.info['transparency']
                        if not isinstance(alpha,bytes) or any(a!=255 for a in alpha):
                            bad(f'{name}: transparent palette entries unsupported')
                else:
                    if w%8 or h%8 or w*h!=512*64: bad(f'{name}: expected 512 complete 8x8 tiles')
                    if hi>15: bad(f'{name}: pixel index exceeds 4bpp range')
        except Exception as e: bad(f'{name}: {e}')
    try:
        rows=viewer.table((d/'metatiles.tsv').read_text(),['u16']*4)
        _,cells,_=viewer.grid((d/'map.txt').read_text())
        for i in sorted({c[0]&0xfff for c in cells}):
            if i>=len(rows): bad(f'grid references missing metatile {i}'); continue
            if any((word>>12)>=14 for word in rows[i]): bad(f'used metatile {i} references unloaded palette bank 14/15')
    except Exception as e: bad(f'grid/metatile parse: {e}')
    return errors

# Recognize local source ownership even if ALL PNGs were accidentally removed.
BINARIES=('palette.gbapal.lz', 'tiles_a.4bpp.mtf', 'tiles_b.4bpp.mtf', 'tiles_c.4bpp.mtf', 'tiles_d.4bpp.mtf')
def owns_local_graphics(d):
    d=Path(d)
    if any((d/n).exists() for n in NAMES): return True
    return bool(local_binary_names(d))

def scan(root):
    root=Path(root); maps=root/'games/tbs/src/map' if (root/'games/tbs/src/map').is_dir() else root/'src/map' if (root/'src/map').is_dir() else root
    dirs=sorted({p.parent for name in NAMES for p in maps.rglob(name)} | {p.parent for p in maps.rglob("map.s") if owns_local_graphics(p.parent)})
    results=[{'map':str(d.relative_to(maps)), 'errors':check_map(d)} for d in dirs]
    return {'checked':len(results),'maps':results,'passed':bool(results) and not any(x['errors'] for x in results),'scope':'local PNG asset directories only'}

def main():
    p=argparse.ArgumentParser(); p.add_argument('root'); p.add_argument('--json'); a=p.parse_args(); r=scan(a.root)
    if a.json: Path(a.json).write_text(json.dumps(r,indent=2))
    for item in r['maps']:
        for e in item['errors']: print('ERROR',item['map'],e)
    print(f"native map graphics: {r['checked']} local maps, {sum(len(x['errors']) for x in r['maps'])} errors")
    return 0 if r['passed'] else 1
if __name__=='__main__': raise SystemExit(main())
