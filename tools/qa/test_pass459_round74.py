"""Round74: preserve original art/collision and farewell contracts."""
from pathlib import Path
import subprocess,sys,re
from PIL import Image,ImageChops
from test_pass295_continuity import ROOT
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
from harmel_memorial import COURT
BASE='ebaf74c1bd'

def old(p): return subprocess.check_output(['git','show',BASE+':'+str(p.relative_to(ROOT))],cwd=ROOT)

def test_harmel_court_preserves_geometry_and_old_metatiles():
 p=ROOT/'games/tbs/src/map/map_editor_exporttrial';s=mapfab.Source.get(p.name)
 before=mapfab.viewer.grid(old(p/'map.txt').decode())[1];after=s.d['cells'];assert len(before)==len(after)==16384
 assert all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for a,b in zip(before,after))
 assert {i for i,(a,b) in enumerate(zip(before,after)) if a!=b}=={y*128+x for x,y in COURT}
 assert all(after[y*128+x][0]&4095==1051 for x,y in COURT)
 assert (p/'metatiles.tsv').read_bytes().startswith(old(p/'metatiles.tsv'))
 for name in ['map.s','palette.png','tiles_a.png','tiles_c.png','tiles_d.png','shapes.tsv']:
  assert (p/name).read_bytes()==old(p/name)
 from io import BytesIO
 im=Image.open(p/'tiles_b.png').convert('RGB');prev=Image.open(BytesIO(old(p/'tiles_b.png'))).convert('RGB'); assert im.size==prev.size
 for y in range(im.height):
  for x in range(im.width):
   if im.getpixel((x,y))!=prev.getpixel((x,y)):
    assert (y//8)*32+x//8 in (508,509,510,511)
 assert (ROOT/'games/tbs/src/scene/editor_exporttrial_tables.h').read_bytes()==old(ROOT/'games/tbs/src/scene/editor_exporttrial_tables.h')
 assert (ROOT/'games/tbs/src/map/map_harmel_chapel/map.txt').read_bytes()==old(ROOT/'games/tbs/src/map/map_harmel_chapel/map.txt')

def test_farewell_preserves_every_dialogue_beat_and_flags():
 p=ROOT/'games/tbs/src/scene/lalivero.c';start='static void Lalivero_KegareAftermath(void) {';end='// Keep the three actors in the lower half'
 extract=lambda s:s.split(start,1)[1].split(end,1)[0]
 a,b=extract(old(p).decode()),extract(p.read_text())
 for pattern in [r'Event_SetMessageId\((\w+)\)',r'GameFlag_Get\((\w+)\)',r'GameFlag_(?:Set|Clear)\((\w+)\)']:
  assert re.findall(pattern,a)==re.findall(pattern,b)
 assert 'framed = Lalivero_FrameKegare(actor, staged);' in b
 assert 'if (framed) FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);' in b
 assert 'KEGARE_RETURN_Z = 328' in p.read_text()
 assert re.findall(r'Event_ShowMessageThenWait\((\w+), 0, 20\);',a)==re.findall(r'Event_ShowMessageThenWait\(Lalivero_KegareSpeaker\((\w+), framed\), 0, 20\);',b)
