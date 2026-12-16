"""Current-build contract for the new Ossuary assets and eastern burial niche."""
from pathlib import Path
import subprocess,sys,json,re
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision'),str(ROOT/'tools')]
import mapfab,core,sim
from dark_story_rewrite import validate,decode_msgstr
BASE='9f6df2fd44'  # reconstructed pre-Ossuary tree; map blob matches 59d98bb2d4
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def read(p):return (ROOT/p).read_text()
def test_ossuary_encounter_preserves_gameplay_and_new_art_is_reserved():
 for p in ['games/tbs/src/game/enemies.c','games/tbs/src/battle/formations.c','games/tbs/src/overworld/encounter_zones.c']:
  assert old(p)==read(p)
 p='games/tbs/src/battle/battle_sprites.c';rows=lambda s:re.findall(r'    \{\n.*?\n    \},',s,re.S);a,b=rows(old(p)),rows(read(p));assert len(a)==len(b);assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[189,190]
 for i,anim,name in [(189,507,'mummy'),(190,508,'skull_mage')]:
  assert f'.animation = {anim}' in b[i] and '.attackAnim = 2' in b[i]
  assert (ROOT/f'games/tbs/src/graphics/monster/tla_{name}.png').read_bytes()==(ROOT/f'games/tla/src/graphics/monster/{name}.png').read_bytes()
  t=read(f'games/tbs/src/graphics/sprite/spr_{anim}.tsv').splitlines();assert len(t)>2 and 'frame' in t[2]
  im=Image.open(ROOT/f'games/tbs/src/graphics/monster/tla_{name}.png');assert im.getpalette()[:672]==Image.open(ROOT/'games/tbs/src/system/memory/basic.png').getpalette()[:672]
 p=read('games/tbs/src/game/game/party.c');assert 'ENEMY_ROW_OSSUARY_GHOST_GUARD ? MsgEnemyGraveKeeper' in p and 'ENEMY_ROW_OSSUARY_GHOST_MAGE ? MsgEnemyBoneScribe' in p

def test_crypt_cells_and_routes():
 p='games/tbs/src/map/map_editor_ossuaryvault/map.txt';before=mapfab.viewer.grid(old(p))[1];after=mapfab.viewer.grid(read(p))[1];s=mapfab.Source.get('map_editor_ossuaryvault');assert (s.W,s.H)==(34,20)
 allowed={(y+oy)*128+x+ox for ox,oy in [(0,0),(34,0),(0,20)] for x in range(26,29) for y in range(13,15)}
 # The December 15 rebuild redraws the room; behaviour and shape changed only where four empty strips were opened.
 opened={4*128+x for x in (10,14,24,29)}
 assert {i for i,(a,b) in enumerate(zip(before,after)) if a[1:]!=b[1:]}<=allowed|opened and all(after[i][1:]==(0,0) for i in opened)
 assert s.cell(0,27,14)[1:]==(57,2)
 seen,_=sim.reach(core.Map(ROOT,'Field_EditorOssuaryVault'),[(6,18)])
 assert all((x,y) in seen for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]==0)
 assert {(27,15),(26,6),(22,12),(30,15)}<=seen
 assert not any((x,y) in seen for x in range(26,29) for y in range(13,15))
 assert not mapfab.project().render(s.row)[1]
 t=read('games/tbs/src/scene/gaol.c');assert '{EXAMINE_TRIGGER(EXAMINE_SILENT),57,CONDITION_ALWAYS,EVENT(OssuarySealedGrave)}' in t
 assert t.split('static void OssuaryGuardianReturn(void)',1)[1].split('static void OssuaryVigilReward(void)',1)[0]==old('games/tbs/src/scene/gaol.c').split('static void OssuaryGuardianReturn(void)',1)[1].split('static void OssuaryVigilReward(void)',1)[0]

def test_contiguous_catalogue_and_ledger():
 p='games/tbs/text/en.po';s=read(p);ids=list(map(int,re.findall(r'^msgid "(\d+)"$',s,re.M)));assert len(ids)==len(set(ids)) and sorted(ids)==list(range(min(ids),max(ids)+1))
 j=json.loads(read('docs/ashfall-pass457-vanilla-revisions.json'));a={r['context']:r for r in j['additions']};
 for ctx in ['MsgEnemyGraveKeeper','MsgEnemyBoneScribe','MsgWeyardAltinReserveAudience','MsgWeyardOssuarySealedGrave']:
  row=a[ctx];v=decode_msgstr(re.search(r'msgctxt "'+ctx+r'"\nmsgid "'+row['id']+r'"\n.*?(?=\n\n|\Z)',s,re.S)[0]);assert v==row['text'].replace('\n',r'\n');validate(row['id'],v,v)
 row=next(r for r in j['replacements'] if r['id']=='08764');v=decode_msgstr(re.search(r'msgctxt "'+row['context']+r'"\nmsgid "08764"\n.*?(?=\n\n)',s,re.S)[0]);assert v==row['revised'].replace('\n',r'\n');validate(row['id'],row['original'],v);assert f"08764\t{row['context']}\t{v}" in read('tools/dark_story/phase49_babi_palace.tsv')
