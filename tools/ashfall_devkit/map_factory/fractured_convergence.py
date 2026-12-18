#!/usr/bin/env python3
"""Round165: extend native room fragments into the Hall's existing routes.
Append-only composite translation; preserve packed bridge templates and collision.
Run from exact Round164 map, never on a regenerated map.
"""
from pathlib import Path
from types import SimpleNamespace
import subprocess, json
import mapfab as m
from composite import Composite
from tla_moonlight import load,metatile,PIN
from gaol_native_masonry import paint

REF='fab_rift_fractured'
BASE='1258e2bf14'

def install():
    s=m.Source.get(REF); p=m.ROOT/m.MAPDIR/REF
    for name in ('map.txt','metatiles.tsv','palette.png','tiles_a.png','tiles_b.png'):
        f=p/name; assert f.read_bytes()==subprocess.check_output(['git','show',BASE+':'+str(f.relative_to(m.ROOT))],cwd=m.ROOT)
    assert (s.W,s.H,s.offs)==(44,42,[(0,0),(44,0),(0,42)])
    c=Composite(p); orig_tiles=len(c.tiles); orig_pal=len(c.rows)
    d=load(183); donor=SimpleNamespace(ref='tla_map_183',dir='tla/map_183',d=d)
    # Native sandstone floor from the Ankohl room. Its floor is
    # opaque on layer zero; there is no animation, overlay or donor collision.
    raw={}
    for y in range(21,23):
        for x in range(11,17):
            assert paint(d,0,metatile(d,0,x,y)).getchannel('A').getextrema()==(255,255)
            assert all(paint(d,l,metatile(d,l,x,y)).getchannel('A').getextrema()==(0,0) for l in (1,2))
            raw[x,y]=c.translate(donor,0,metatile(d,0,x,y),(66,65,75))
    c.finalize(); r=c.report(); assert not c.anim_use and not r['unresolved_tile_words'] and not r['rows_beyond_map_palette']
    mt=[tuple(a) for a in s.d['mt']]; old_mt=len(mt); patch={}
    def floor(x,y,v,kind):
        a=s.cell(0,x,y); assert a==(9,0,0),(x,y,a)
        assert all(s.cell(l,x,y)[0]&4095==0 for l in (1,2)),(x,y)
        assert (x,y) not in patch; patch[x,y]=(v,kind)
    # Two distinct floor tongues continue the original local Vale and Kalay
    # textures into the always-open lower route. Leave statues and bridge
    # destinations (rows 18/19) unchanged, including every saved bridge state.
    for y,xs in [(20,range(10,12)),(21,range(11,13)),(22,range(11,13)),(23,range(9,14)),(24,range(9,14)),(25,range(10,13))]:
        for x in xs: floor(x,y,s.cell(0,7+x%2,18+y%2)[0]&4095,'vale')
    for y,xs in [(20,range(35,37)),(21,(34,36)),(22,(32,33,34,36)),(23,range(31,36)),(24,range(32,36)),(25,range(32,35))]:
        for x in xs: floor(x,y,s.cell(0,32+x%2,18+y%2)[0]&4095,'kalay')
    # A cold, ancient threshold at the southern arrival court: one complete
    # 6x2 source rectangle repeated in three rows, framed by the existing statues and Rift flooring.
    for y in range(36,39):
        for x in range(20,26):
            words=tuple(c.final_word(w) for w in raw[11+x-20,21+(y-36)%2])
            if words not in mt:mt.append(words)
            floor(x,y,mt.index(words),'ankohl')
    # No regenerated grid, hidden storage rewrite, or palette renumbering.
    lines=(p/'map.txt').read_text().splitlines(); grid=[line.split() for line in lines[1:]]
    for (x,y),(v,_) in patch.items(): grid[y][x]=m.hexcell((v,0,0))
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(row) for row in grid)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    unused={name:(p/name).read_bytes() for name in ('tiles_c.png','tiles_d.png')}
    c.write(p)
    for name,bytes_ in unused.items():(p/name).write_bytes(bytes_)
    report={'base':BASE,'map':REF,'TLA_pin':PIN,'TLA_donor':{'map':183,'rect':[11,21,6,2]},'patch':[{ 'x':x,'y':y,'metatile':v,'fragment':k} for (x,y),(v,k) in patch.items()], 'old_tiles':orig_tiles,'old_palette_rows':orig_pal,'old_metatiles':old_mt,'new_metatiles':len(mt),'budget':r}
    print(json.dumps(report,indent=2))
if __name__=='__main__':install()
