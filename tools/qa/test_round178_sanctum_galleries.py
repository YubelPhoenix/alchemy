"""Exact scope, append-only graphics, closed-seal and gallery connectivity."""
import subprocess,sys
from pathlib import Path
from PIL import Image
from io import BytesIO
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
from round_anchor import anchored
from test_pass459_forbidden_sanctum import flood
BASE='91633ca6ebcc89cdd6e9aeff4a8850d0d2076dc4'
MAP='games/tbs/src/map/fab_forbidden_sanctum/'
def old(p):return subprocess.check_output(['git','show',f'{BASE}:{p}'],cwd=ROOT)
def test_only_gallery_rectangles_and_append_only_art():
 p=MAP+'map.txt'; a=old(p).decode().splitlines(); b=(ROOT/p).read_text().splitlines(); assert a[0]==b[0] and len(a)==len(b)
 before=[l.split() for l in a[1:]];after=[l.split() for l in b[1:]]
 changed={(x,y) for y,(u,v) in enumerate(zip(before,after)) for x,(c,d) in enumerate(zip(u,v)) if c!=d}
 floor={(x,y) for y in range(18,27) for x in (*range(17,22),*range(26,31))};wall={(x,y) for x in (16,22,25,31) for y in (22,23)}
 assert floor<=changed<=floor|wall
 assert all(before[y][x].split(':')[1]=='ff' for x,y in changed)
 assert all(after[y][x].split(':')[1] in ('0','35','36') for x,y in floor)
 assert all(after[y][x].split(':')[1]=='ff' for x,y in changed-floor)
 assert (ROOT/(MAP+'metatiles.tsv')).read_bytes().startswith(old(MAP+'metatiles.tsv'))
 a=Image.open(BytesIO(old(MAP+'tiles_a.png')));b=Image.open(ROOT/(MAP+'tiles_a.png'))
 assert a.size==b.size
 for i in range(512):
  x,y=i%32*8,i//32*8
  if not 460<=i<468:assert a.crop((x,y,x+8,y+8)).tobytes()==b.crop((x,y,x+8,y+8)).tobytes(),i
 for n in ('map.s','palette.png','tiles_b.png','tiles_c.png','tiles_d.png','shapes.tsv'):assert (ROOT/(MAP+n)).read_bytes()==old(MAP+n)
@anchored("9466c581467c6555c70ffbb5906cb7f75439ed99")
def test_ritual_order_and_seal_not_bypassed():
 s=mapfab.Source.get('fab_forbidden_sanctum');assert not s.d['issues']
 floor={(x,y) for y in range(42) for x in range(48) if s.cell(0,x,y)[1]!=255}-{(10,28),(38,28),(10,17)}
 reach=flood(floor-{(23,12),(24,12)},(23,39))
 assert {(19,22),(28,22),(19,17),(19,27),(28,17),(28,27)}<=reach
 assert (23,5) not in reach and (23,5) in flood(floor,(23,39))
 original=[r.split() for r in old(MAP+'map.txt').decode().splitlines()[1:]]
 prior={(x,y) for y in range(42) for x in range(48) if original[y][x].split(':')[1]!='ff'}-{(10,28),(38,28),(10,17),(23,12),(24,12)}
 assert flood(prior,(23,39))<=reach and len(reach)-len(flood(prior,(23,39)))==90
 assert s.cell(0,19,22)[1]==53 and s.cell(0,28,22)[1]==54
 p='games/tbs/src/scene/forbidden_sanctum.inc';a=old(p).decode();b=(ROOT/p).read_text()
 for idx,name in [(53,'Convergence'),(54,'Separation')]:
  fn=f'static void ForbiddenSanctum_Read{name}(void) {{\n  Event_Start();\n  FieldMessage_Show(MsgWeyardSanctum{name}, 1);\n  Event_End();\n}}\n'
  event=f'  {{EXAMINE_TRIGGER(EXAMINE_SILENT),{idx},CONDITION_ALWAYS,EVENT(ForbiddenSanctum_Read{name})}},\n'
  assert fn in b and event in b;b=b.replace(fn,'').replace(event,'')
 assert a==b
