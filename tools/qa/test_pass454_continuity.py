"""Pin genuine vanilla replacements and preserved gameplay source."""
from pathlib import Path
import sys, subprocess, re, json, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr
BASE='5faf2222ef'
def old(p,rev=BASE):return subprocess.check_output(['git','show',rev+':'+p],cwd=ROOT,text=True)
class Pass454(unittest.TestCase):
 def test_vanilla(self):
  p='games/tbs/text/en.po';base=old(p);vanilla=old(p,'09c1b067e4');now=(ROOT/p).read_text();ledger=json.loads((ROOT/'docs/ashfall-pass454-vanilla-revisions.json').read_text())
  def get(t,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',t) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  self.assertEqual(len(ledger['replacements']),8);self.assertEqual(ledger['additions'],[])
  for r in ledger['replacements']:
   self.assertEqual(get(vanilla,r['id']),get(base,r['id']));self.assertEqual(get(base,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(base,r['id']),get(now,r['id']))
   for page in r['revised'].split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','Sheba',page.replace('{end_wait}','')).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
  self.assertEqual(re.findall(r'^msgid "\d+"$',base,re.M),re.findall(r'^msgid "\d+"$',now,re.M))
 def test_unchanged_sources(self):
  for p in ['games/tbs/src/scene/suhalla_desert.c','games/tbs/src/game/enemies.c','games/tbs/src/battle/battle/boss_ai.c','games/tbs/src/overworld/encounter_zones.c','games/tbs/src/overworld/encounter_rules.s','games/tbs/src/map/map_182/map.s','games/tbs/src/scene/world_map.c']:
   self.assertEqual((ROOT/p).read_text(),old(p),p)
 def test_isolation_only(self):
  p=ROOT/'tools/ashfall_devkit/runner/scenarios';a=json.loads((p/'pass450/maze-circuits-bypass.json').read_text());b=json.loads((p/'pass454/maze-collision-isolation.json').read_text());self.assertEqual(a['steps'],b['steps']);self.assertEqual(b['start']['flags'],a['start']['flags']+['0x160'])
if __name__=='__main__':unittest.main()
