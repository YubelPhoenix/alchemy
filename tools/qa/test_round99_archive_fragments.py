"""Historical Round99 art-only snapshot. Round116 growth has its own live-map preservation test."""
from pathlib import Path
from io import BytesIO
import subprocess,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
BASE='e54ed7b178'
ROUND99='e07b86b2fd'
DIR='games/tbs/src/map/fab_rift_archive/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)
def snapshot(p):return subprocess.check_output(['git','show',ROUND99+':'+p],cwd=ROOT)
def test_only_floor_changes_and_all_physical_cells_preserved():
 before=m.viewer.grid(old(DIR+'map.txt').decode())[1]
 after=m.viewer.grid(snapshot(DIR+'map.txt').decode())[1]; assert len(before)==len(after)==128*128
 changed=[i for i,(a,b) in enumerate(zip(before,after)) if a!=b]
 assert len(changed)==233
 for i in changed:
  x,y=i%128,i//128
  assert (4<=x<=14 and 13<=y<=23) or (24<=x<=34 and 8<=y<=19)
  assert before[i][0]==9 and after[i][0]>=48
 assert all(a[1:]==b[1:] for a,b in zip(before,after))
 for name in ['map.s','shapes.tsv','tiles_b.png','tiles_c.png','tiles_d.png']:
  assert snapshot(DIR+name)==old(DIR+name)
 # Original metatile rows stay in place, exactly.
 before_mt=old(DIR+'metatiles.tsv').decode().splitlines();after_mt=snapshot(DIR+'metatiles.tsv').decode().splitlines()
 assert after_mt[:len(before_mt)]==before_mt
 assert len(after_mt)==len(before_mt)+5

def test_original_character_tiles_and_other_palette_banks_remain():
 a=Image.open(BytesIO(old(DIR+'tiles_a.png')));b=Image.open(BytesIO(snapshot(DIR+'tiles_a.png')))
 for i in range(157):
  x,y=i%32*8,i//32*8
  assert a.crop((x,y,x+8,y+8)).tobytes()==b.crop((x,y,x+8,y+8)).tobytes()
 a=Image.open(BytesIO(old(DIR+'palette.png'))).convert('RGB');b=Image.open(BytesIO(snapshot(DIR+'palette.png'))).convert('RGB')
 # Native bookcase palette bank 0 is the only original bank deliberately retinted.
 assert a.crop((0,0,16,1)).tobytes()!=b.crop((0,0,16,1)).tobytes()
 # Composite can use free entries in banks 1..6; every originally used nonzero color remains.
 for y in range(1,7):
  for x in range(16):
   if a.getpixel((x,y))!=(0,0,0):assert a.getpixel((x,y))==b.getpixel((x,y))

def test_quest_and_character_code_unchanged():
 for name in ['games/tbs/src/scene/umbral_rift.c','games/tbs/text/en.po','games/tbs/include/flags.h']:
  assert snapshot(name)==old(name)
