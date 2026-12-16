"""Eldermere local composition contract; no world registration or quest changes."""
from collections import Counter
from pathlib import Path
import re, subprocess, sys
from round_source_scope import ROOT, at, function
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab as mf
import core, sim

BASE='dfd5bf01d8deebb9a283b09b1e42c44e93a5714a'
MAP='games/tbs/src/map/fab_eldermere/'
SCENE='games/tbs/src/scene/'

def geometry():
    s=mf.Source.get('fab_eldermere')
    prior=mf.parse_grid(at(BASE,MAP+'map.txt'),s.W,s.H)
    return s,prior

def test_entrances_and_perimeter():
    s,prior=geometry()
    m=core.Map(str(ROOT),'Field_FabEldermere')
    seen,_=sim.reach(m,[(1,30)],strict=True)
    assert len(seen)==870
    for x,z in [(24,488),(152,280),(264,296),(408,264),(264,456),(392,472),(600,456)]:
        assert (x//16,z//16) in seen
    for x,y,id_ in [(9,16,2),(16,17,3),(25,15,4),(16,27,5),(24,28,6),(37,27,7)]:
        assert s.cell(0,x,y)[1]==id_
    for y in range(s.H):
        for x in range(s.W):
            if x in (0,s.W-1) or y in (0,s.H-1):
                assert s.cell(0,x,y)[1:]==prior[0][y*s.W+x][1:]
            if y>=18:
                assert s.cell(0,x,y)[1:]==prior[0][y*s.W+x][1:]
    assert Counter(c[1] for c in prior[0] if 0<c[1]<255)==Counter(s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W) if 0<s.cell(0,x,y)[1]<255)

def test_legacy_mask_and_safe_landings():
    s,prior=geometry()
    body=function((ROOT/(SCENE+'northroad.c')).read_text(),'Northroad_EldermereSettleKeptPosition')
    masks=[int(v,16) for v in re.findall(r'0x([0-9a-f]{8}),',body)]
    expected=[]
    for y in range(11,17):
        mask=0
        for x in range(s.W):
            if prior[0][y*s.W+x][1:]==(0,3) and s.cell(0,x,y)[1:]!=(0,3):
                mask|=1<<x
        expected.append(mask)
    assert masks==expected
    for x,y in [(11,17),(29,17),(11,18),(29,18)]:
        assert s.cell(0,x,y)[1:]==(0,3)
    assert 'FLAG_KEEP_PARTY_POSITION' in body

def test_west_field_and_existing_quest_scope():
    s,prior=geometry()
    for dy in range(6):
        for dx in range(4):
            assert s.cell(0,2+dx,8+dy)[0]==prior[0][(6+dy)*s.W+36+dx][0]
            assert s.cell(0,2+dx,10+dy)[1:]==(0,3)
    for p in (SCENE+'quest_eldermere_levy.inc',SCENE+'eldermere_levy_event.inc','games/tbs/include/flags.h','games/tbs/text/en.po',MAP+'shapes.tsv',MAP+'metatiles.tsv'):
        assert (ROOT/p).read_text()==at(BASE,p)
