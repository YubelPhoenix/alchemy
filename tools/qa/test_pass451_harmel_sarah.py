"""Pin the targeted Harmel stair correction and Sarah road-watch continuity."""
from round_anchor import anchored
from pathlib import Path
import sys, subprocess, re, json, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools')]
import mapfab
from dark_story_rewrite import decode_msgstr
BASE='0b3738f749'
def before(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
class Pass451(unittest.TestCase):
 @anchored('9a6b39b293')  # round guard: checked at its own round
 def test_exact_stair_correction(self):
  p='games/tbs/src/map/map_editor_exporttrial/map.txt'; old=mapfab.viewer.grid(before(p))[1]; cur=mapfab.Source.get('map_editor_exporttrial'); new=cur.d['cells']
  changes=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]; self.assertEqual(changes,[7*128+6]);self.assertEqual(old[changes[0]],(0x13c,255,0));self.assertEqual(new[changes[0]],cur.cell(0,4,7)); self.assertEqual(new[changes[0]],(0x813c,0,0));self.assertEqual(cur.cell(0,6,6)[1],255)
 def test_all_harmel_exit_and_scene_resources_unchanged(self):
  for p in ['games/tbs/src/scene/editor_exporttrial_tables.h','games/tbs/src/scene/umbral_rift.c','games/tbs/src/map/map_harmel_chapel/map.txt','games/tbs/src/map/map_editor_exporttrial/map.s','games/tbs/src/map/map_editor_exporttrial/metatiles.tsv']:
   self.assertEqual((ROOT/p).read_text(),before(p))
 @anchored('9a6b39b293')  # historical text before Round170 editorial revision
 def test_vanilla_ledger(self):
  p='games/tbs/text/en.po';old=subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True);base=before(p);now=(ROOT/p).read_text();ledger=json.loads((ROOT/'docs/ashfall-pass451-vanilla-revisions.json').read_text());self.assertEqual(len(ledger['replacements']),5);self.assertEqual(len(ledger['additions']),6)
  def get(text,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',text) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  def fit(text):
   for page in text.split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','',page).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
  for r in ledger['replacements']:
   self.assertEqual(get(old,r['id']),get(base,r['id']));self.assertEqual(get(old,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(old,r['id']),get(now,r['id']));fit(r['revised'])
  for a in ledger['additions']:
   self.assertNotIn('msgid "'+a['id']+'"',base);self.assertEqual(get(now,a['id']).replace('\\n','\n'),a['text']);fit(a['text'])
 def test_sarah_report_gate(self):
  x=(ROOT/'games/tbs/src/scene/xian.c').read_text();l=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
  self.assertIn('IF_FLAG_SET(FLAG_WEYARD_SARAH_ESCORT_SHARED), EVENT(Xian_TalkRoadWatch)',x)
  f=x.split('static void Xian_TalkRoadWatch(void) {',1)[1].split('struct Trigger gXian_Triggers[]',1)[0];self.assertIn('MsgXianXianIsAPeacefulVillageBut : MsgXianThisIsXianTravelersAreWelcome',f);self.assertIn('GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH)',f)
  self.assertIn('GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH) &&\n      !GameFlag_Get(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)',l);self.assertIn('GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED)',l)
if __name__=='__main__':unittest.main()
