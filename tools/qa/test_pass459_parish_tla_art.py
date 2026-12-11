"""Check the exact cross-game import, not a generic visual-quality approval."""
from pathlib import Path
import hashlib,io,json,subprocess,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
P='games/tbs/src/map/map_editor_parishexterior/'
MAN=json.loads((ROOT/'docs/settlement-redevelopment/parish-pass459-tla-art.json').read_text())
def old(name):return subprocess.check_output(['git','show',MAN['parent']+':'+P+name],cwd=ROOT)
def test_exact_grid_and_donor_sources():
 s=mapfab.Source.get('map_editor_parishexterior');before=mapfab.viewer.grid(old('map.txt').decode())[1];expected=list(before)
 for li,x,y,a,b in MAN['changes']:
  ox,oy=s.offs[li];i=(y+oy)*128+x+ox
  assert expected[i][0]==a and a&0xf000==b&0xf000
  expected[i]=(b,*expected[i][1:])
 # Pin the historical import; subsequent intentional grid edits have their own live test.
 assert mapfab.viewer.grid(subprocess.check_output(['git','show','a01069f487:'+P+'map.txt'],cwd=ROOT,text=True))[1]==expected
 assert len(expected)==16384 and all(a[1:]==b[1:] for a,b in zip(before,expected))
 assert len(MAN['changes'])==259
 for p,sha in MAN['donor_hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==sha
 for name in ['map.s','shapes.tsv','palette.png','blend.tsv','tileset_anims.tsv']:
  assert (ROOT/(P+name)).read_bytes()==old(name)
def test_map_local_tiles_and_budget():
 s=mapfab.Source.get('map_editor_parishexterior');before=mapfab.viewer.table(old('metatiles.tsv').decode(),['u16']*4);after=s.d['mt']
 assert after[:len(before)]==before and len(after)-len(before)==26
 used={(e&1023)-512 for r in before for e in r if (e&1023)>=512}
 slots=set(MAN['new_tiles']);assert len(slots)==84 and not slots&used and len(slots|used)<=512
 assert all(512<=e&1023<1024 and e>>12<14 and (e&1023)-512 in slots for r in after[len(before):] for e in r)
 a=Image.open(io.BytesIO(old('tiles_a.png')));b=Image.open(ROOT/(P+'tiles_a.png'))
 assert a.size==b.size==(256,128) and a.getpalette()==b.getpalette()
 px=lambda im:list(getattr(im,'get_flattened_data',im.getdata)());ap=px(a);bp=px(b);changed={y//8*32+x//8 for y in range(128) for x in range(256) if ap[y*256+x]!=bp[y*256+x]}
 assert changed<=slots
