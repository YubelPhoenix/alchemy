"""Installed redevelopment candidate; original Pass448 prefab source remains in Git."""
from pathlib import Path
import sys,unittest,json,re,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
import mapfab,pathing
class CrossboneCandidate(unittest.TestCase):
 def test_floor_and_both_routes(self):
  m=mapfab.Source.get('map_191');self.assertEqual((m.W,m.H),(38,34))
  spec=json.loads((ROOT/'docs/rift-redevelopment/crossbone-candidate.json').read_text())
  floor={(x,y) for rx,ry,rw,rh in spec['sections'][0]['ops'][1]['rects'] for y in range(ry,ry+rh) for x in range(rx,rx+rw)}
  for y in range(m.H):
   for x in range(m.W):
    if (x,y) not in floor:self.assertEqual(m.cell(0,x,y)[1],255,(x,y))
  self.assertEqual({m.cell(0,x,y)[1] for y in range(m.H) for x in range(m.W) if 1<=m.cell(0,x,y)[1]<=239},{1,2})
  for a in ((152,504),(456,504)):
   for b in ((146,136),(492,120),(152,504),(456,504),(328,280)):
    self.assertGreaterEqual(pathing.route('map_191',a,b,avoid=((168,136),(472,120)))[1],1)
 def test_migration_precedes_actor_snapshot_restore(self):
  s=(ROOT/'games/tbs/src/overworld/overworld/scene_manager.c').read_text();p=s.index('!GameFlag_GetFar(FLAG_RIFT_CROSSBONE_LAYOUT_V2)');e=s.index('Scene_ApplyEntrance();',p)
  self.assertIn('SceneId_UmbralCrossbone',s[p-100:p]);self.assertIn('GameFlag_ClearFar(FLAG_KEEP_PARTY_POSITION)',s[p:e]);self.assertIn('GameFlag_SetFar(FLAG_RIFT_CROSSBONE_LAYOUT_V2)',s[p:e]);self.assertLess(e,s.index('Actor_Restore();',e))
 def test_preserved_scene_logic(self):
  p='games/tbs/src/scene/umbral_rift.c';old=subprocess.check_output(['git','show','a9c20ec943:'+p],cwd=ROOT,text=True);new=(ROOT/p).read_text()
  start='static struct SceneEntrance sUmbralCrossboneEntrances[]';end='#define UMBRAL_IN_CROSSBONE()';helper='static void UmbralRift_Say(s32 message, s32 actor) {'; next_helper='static void UmbralRift_FountainDialogue(void) {';self.assertEqual(old.split(helper)[0],new.split(helper)[0]);self.assertEqual(old.split(next_helper)[1].split(start)[0],new.split(next_helper)[1].split(start)[0]);self.assertEqual(old.split(end)[1],new.split(end)[1]);self.assertIn('PIXELS(472), 0, PIXELS(120)',new)
 def test_heart_mugshot_scope(self):
  source=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text();helper=source.split('static void UmbralRift_Say(s32 message, s32 actor) {',1)[1].split('static void UmbralRift_FountainDialogue',1)[0]
  self.assertIn('UMBRAL_SCENE_IS(UmbralThrone) && actor == ACTOR_RIFT_HEART',helper)
  self.assertLess(helper.index('GameFlag_Set(FLAG_DARK_HEART_SPEAKING)'),helper.index('Event_ShowMessageThenWait(actor, 0, 20)'))
  self.assertLess(helper.index('Portrait_CloseWindow(actor)'),helper.index('GameFlag_Clear(FLAG_DARK_HEART_SPEAKING)'))
  self.assertEqual(helper.count('GameFlag_Set(FLAG_DARK_HEART_SPEAKING)'),1)
  self.assertEqual(helper.count('GameFlag_Clear(FLAG_DARK_HEART_SPEAKING)'),1)
 def test_vanilla_ledger(self):
  ledger=json.loads((ROOT/'docs/ashfall-pass449-vanilla-revisions.json').read_text());self.assertEqual(len(ledger['replacements']),5)
  p='games/tbs/text/en.po';old=subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True);base=subprocess.check_output(['git','show','a9c20ec943:'+p],cwd=ROOT,text=True);new=(ROOT/p).read_text()
  sys.path.insert(0,str(ROOT/'tools'));from dark_story_rewrite import decode_msgstr
  def msg(text,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',text) if f'msgid "{id}"' in b))
  for row in ledger['replacements']:
   self.assertEqual(msg(old,row['id']),msg(base,row['id']));self.assertEqual(msg(new,row['id']).replace('\\n','\n'),row['revised']);self.assertNotEqual(row['original'],row['revised'])
   for page in row['revised'].split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','',page).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
if __name__=='__main__':unittest.main()
