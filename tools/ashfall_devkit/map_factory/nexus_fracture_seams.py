#!/usr/bin/env python3
"""Round235: blend existing Nexus street and pier through jagged, 8px seams.
All graphics are existing map-local native tile words. Preserve every collision,
shape, trigger, overlay, original metatile, strip address, and animation order.
This is a one-time patch on the Round234 grid, not a map regeneration.
"""
import re, json, subprocess
from pathlib import Path
import mapfab as m
from gaol_native_masonry import paint

REF='fab_rift_nexus'
BASE='c1b375a2e4'
ROOT=m.ROOT
MAP=ROOT/m.MAPDIR/REF
STRIPS=ROOT/'games/tbs/src/scene/rift_nexus_strips.inc'

def old_file(p):
    return subprocess.check_output(['git','show',BASE+':'+str(p.relative_to(ROOT))],cwd=ROOT)

def make_patch(s):
    mt=[tuple(t) for t in s.d['mt']]
    original_count=len(mt)
    cells=list(s.d['cells'])
    edits={}
    # Texture coordinates keep the repeating native 3x2 cobble pattern and
    # 2x2 pier pattern phase-continuous throughout each fractured tongue.
    def native(material,x,y):
        if material=='V': return 12+3*(y%2)+(x+1)%3
        if material=='P': return 18+2*(y%2)+x%2
        assert material=='R'; return 9
    def mixed(pattern,x,y):
        words=tuple(mt[native(material,x,y)][i] for i,material in enumerate(pattern))
        if words not in mt: mt.append(words)
        return mt.index(words)
    def put(x,y,pattern,label,*,packed=False):
        assert (x,y) not in edits
        v,b,h=cells[y*128+x]
        if not packed:
            assert (v,b,h)==(9,0,0),(x,y,v,b,h)
            assert all(s.cell(li,x,y)==(0,0,0) for li in (1,2)),(x,y)
        else:
            assert b==h==0 and 12<=v<=21,(x,y,v,b,h)
        id=mixed(pattern,x if not packed else label[1],y if not packed else label[2])
        if id!=v:
            cells[y*128+x]=(id,b,h)
            edits[x,y]={'x':x,'y':y,'old':v,'new':id,'pattern':pattern,'area':label if not packed else 'joined_bridge'}
    # Extend from each original material, but leave the seal, statue bases,
    # marker sockets, actors and all geometry untouched. A stepped margin uses
    # half-metatile shards rather than a rectangular change of flooring.
    # Each row specifies a contiguous west/east tongue, with an irregular tip.
    for y, west, east in [(7,(14,14),(25,25)),(8,(14,17),(22,25)),(9,(11,18),(21,29)),(10,(11,19),(20,28)),
                           (24,(12,13),(27,29)),(25,(9,20),(21,31)),(26,(12,20),(21,27)),(27,(18,19),(20,21)),(28,(18,19),(20,21)),(29,(18,19),(20,21)),(30,(18,19),(20,21)),(31,(18,19),(20,21)),(32,(17,19),(20,23)),(33,(18,19),(20,22)),(34,(18,19),(20,22)),(35,(17,19),(20,23)),(36,(17,19),(20,22)),(37,(18,19),(20,22)),(38,(19,19),(20,21))]:
        for mat,(a,b) in [('V',west),('P',east)]:
            for x in range(a,b+1):
                if s.cell(0,x,y)!=(9,0,0) or any(s.cell(li,x,y)!=(0,0,0) for li in (1,2)): continue
                if mat=='V' and x==b: pattern=('VRVV','VVRR','VVRV','VVVR')[y%4]
                elif mat=='P' and x==a: pattern=('RPRP','RRPP','PRPP','RPPP')[y%4]
                elif mat=='V' and x==a and y>=25: pattern=('RVVV','RRVV','RVRV')[y%3]
                elif mat=='P' and x==b and y>=25: pattern=('PPPR','PPRR','PRPR')[y%3]
                else: pattern=mat*4
                put(x,y,pattern,'north_terrace' if y<11 else 'south_approach')
    # Existing packed state uses exactly 52 floor cells. Retain the same strip
    # tables, only changing the source words in their original storage slots.
    # The alternating diagonal seam shifts across the bridge, with narrow Rift
    # fragments appearing inside the mixed material, not altering collision.
    bridge_src=STRIPS.read_text().split('sNexusConvergenceBridge[] = {')[1].split('};')[0]
    seam={11:(3,4),12:(4,5),13:(5,6),14:(6,5),15:(5,4),16:(4,3),17:(3,2),18:(2,3),19:(3,4),20:(4,5),21:(5,4),22:(4,3),23:(3,4)}
    count=0
    for sx,sy,w,dx,dy in (tuple(map(int,a)) for a in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',bridge_src)):
        if dx>=40 or not 11<=dy<=23:continue
        for i in range(w):
            x=dx+i;assert 18<=x<=21
            pattern=''
            for q in range(4):
                u=(x-18)*2+q%2; row=q//2; edge=seam[dy][row]
                material='V' if u<edge else 'P'
                # Occasional rift-colored central cracks, never at the outside
                # edges; a visible solid floor remains underneath Isaac.
                if dy in (12,15,18,21) and u==edge and row==0: material='R'
                pattern+=material
            put(sx+i,sy,pattern,('joined_bridge',x,dy),packed=True);count+=1
    assert count==52
    assert len(mt)<4096
    assert all(a[1:]==b[1:] for a,b in zip(s.d['cells'],cells))
    assert tuple(mt[:original_count])==tuple(tuple(t) for t in s.d['mt'])
    for i in set(e['new'] for e in edits.values()):
        assert paint(s.d,0,mt[i]).getchannel('A').getextrema()==(255,255),i
    return cells,mt,edits

def main():
    for f in (MAP/'map.txt',MAP/'metatiles.tsv',STRIPS):
        assert f.read_bytes()==old_file(f),f
    s=m.Source.get(REF)
    cells,mt,edits=make_patch(s)
    lines=(MAP/'map.txt').read_text().splitlines();header=lines[0];rows=[r.split() for r in lines[1:]]
    # The original grid has compact rows; patch only explicit cells.
    for (x,y) in edits:
        assert y<len(rows) and x<len(rows[y])
        rows[y][x]=m.hexcell(cells[y*128+x])
    (MAP/'map.txt').write_text(header+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    p=MAP/'metatiles.tsv';p.write_text(m.table_text(p.read_text().splitlines()[0],mt,True))
    print(json.dumps({'base':BASE,'map':REF,'old_metatiles':len(s.d['mt']),'new_metatiles':len(mt),'edits':list(edits.values())},indent=2))
if __name__=='__main__':main()
