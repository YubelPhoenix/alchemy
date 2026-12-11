"""Pass455: preserve vanilla identity, map behaviors, and source boundaries."""
from pathlib import Path
import sys, subprocess, re, json, unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr
BASE='b1aab8b888'
def old(p,rev=BASE):return subprocess.check_output(['git','show',rev+':'+p],cwd=ROOT,text=True)
class Pass455(unittest.TestCase):
 def test_vanilla(self):
  p='games/tbs/text/en.po';base=old(p);vanilla=old(p,'09c1b067e4');now=(ROOT/p).read_text();ledger=json.loads((ROOT/'docs/ashfall-pass455-vanilla-revisions.json').read_text())
  def get(t,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',t) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  self.assertEqual(len(ledger['replacements']),6);self.assertEqual(ledger['additions'],[])
  for r in ledger['replacements']:
   self.assertEqual(get(vanilla,r['id']),get(base,r['id']));self.assertEqual(get(base,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(base,r['id']),get(now,r['id']))
   for page in r['revised'].split('{page_break}'):
    lines=re.sub(r'\{actor_name:1\}','Isaac',page);lines=re.sub(r'\{[^}]+\}','',lines).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
  self.assertEqual(re.findall(r'^msgid "\d+"$',base,re.M),re.findall(r'^msgid "\d+"$',now,re.M))
 def test_unchanged_sources(self):
  for p in ['games/tbs/src/scene/kalay_tolbi_docks.c','games/tbs/src/scene/tolbi_ship_deck.c','games/tbs/src/game/enemies.c','games/tbs/src/map/map_182/map.s','games/tbs/src/scene/world_map.c','games/tbs/src/map/map_191/shapes.tsv']:
   self.assertEqual((ROOT/p).read_text(),old(p),p)
 def test_collision(self):
  p='games/tbs/src/map/map_191/map.txt'
  def behavior(text):
   rows=[]
   for line in text.splitlines():
    if line.startswith('grid:'):
     prefix,fill=line.split('fill:');a,b,c=map(lambda x:int(x,16),fill.split(':'));rows.append((prefix,a&0xf000,b,c))
    elif line.strip():
     rows.append([(int(a,16)&0xf000,int(b,16),int(c,16)) for a,b,c in (t.split(':') for t in line.split())])
   return rows
  self.assertEqual(behavior(old(p)),behavior((ROOT/p).read_text()))
 def test_resource_append(self):
  p='games/tbs/src/system/resource/directory.s';b=old(p);n=(ROOT/p).read_text()
  for l in 'ABCD':n=n.replace(f'\tresource UmbralCrossComposite{l}, Tileset_UmbralCrossComposite{l}\n','')
  self.assertEqual(b,n)
  p='games/tbs/src/field/maps.c';self.assertEqual((ROOT/p).read_text(),old(p).replace('{{697, 698, 256, 257, 258, 259}}','{{697, 698, 910, 911, 912, 913}}'))
if __name__=='__main__':unittest.main()
