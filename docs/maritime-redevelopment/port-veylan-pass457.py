#!/usr/bin/env python3
"""Regenerate the existing Port Veylan exterior with native composite assets.

This is a replacement of row 244, not a new scene or map ID. The old map
resource ID and all other map rows stay fixed; the local graphics resources
are appended. Run from a clean copy of the preceding candidate with the
updated Map Factory spec/library; never against a live playtest save.
"""
from pathlib import Path
import sys, json, re
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/map_factory'))
import mapfab
import integrate

def main():
    p = ROOT / 'tools/ashfall_devkit/map_factory/specs/port_veylan.json'
    spec = json.loads(p.read_text())
    b = mapfab.Builder(spec); b.build()
    assert b.composite and not b.comp.unresolved
    old = mapfab.Source.get('fab_port_veylan')
    def events(get):
        return {(x,y):get(x,y)[1] for y in range(30) for x in range(36) if 1 <= get(x,y)[1] <= 239}
    original = events(lambda x,y:old.cell(0,x,y))
    revised = events(lambda x,y:b.m.layers[0][y*36+x])
    expected = {(7,11):1,(8,11):1,(18,12):2,(19,12):2,(9,28):3,(10,28):3,(3,11):4,(22,9):5,(4,27):6}
    assert revised == expected and all(revised.get(xy)==v for xy,v in original.items())
    ds = ROOT / integrate.DIRECTORY; maps = ROOT / integrate.MAPS_C
    text = ds.read_text(); entries = mapfab.viewer.directory(text); first = entries.index('Field_Map001')
    own = [f'Field_FabPortVeylan_{k}' for k,_ in mapfab.COMPOSITE_SHEETS]
    existing = [x in entries for x in own]
    assert all(existing) or not any(existing), 'partial registration; recover before retry'
    if not any(existing):
        anchor = '@ Build timestamp'; assert text.count(anchor) == 1
        text = text.replace(anchor, ''.join(f'\tresource {r}, {r}\n' for r in own)+anchor, 1)
        entries = mapfab.viewer.directory(text)
    offsets = [entries.index(r)-first for r in own]
    oldmaps = maps.read_text(); rows = integrate.numeric_rows(oldmaps); assert entries[first+rows[244][0]] == 'Field_FabPortVeylan'
    m = re.search(r'\bgMaps\s*\[\s*\]\s*=\s*\{(.*?)\n\s*\};',oldmaps,re.S)
    matches = list(re.finditer(r'\{\{[^{}]+\}\}',m[1])); r = matches[244]
    newrow = '{{'+', '.join(str(v) for v in [rows[244][0]]+offsets)+'}}'
    newmaps = oldmaps[:m.start(1)+r.start()]+newrow+oldmaps[m.start(1)+r.end():]
    check = integrate.numeric_rows(newmaps); assert len(check)==len(rows) and check[:244]==rows[:244] and check[245:]==rows[245:]
    out = ROOT / 'games/tbs/src/map/fab_port_veylan'
    mapfab.write_output(spec,b,out); ds.write_text(text); maps.write_text(newmaps)
    print('row 244:',check[244], 'tiles',len(b.comp.tiles),'palette rows',len(b.comp.rows),'D tiles',len(b.comp.d_tiles))
if __name__ == '__main__': main()
