"""Pin Parish redevelopment and contextual vanilla revisions."""
from pathlib import Path
import sys, subprocess, re, json, unittest
from collections import deque
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools')]
import mapfab
from dark_story_rewrite import decode_msgstr
BASE='9a6b39b293'
DELIVERED='f884b3c1df'
def before(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def delivered(p):return subprocess.check_output(['git','show',DELIVERED+':'+p],cwd=ROOT,text=True)
class Pass452(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.m=mapfab.Source.get('map_editor_parishexterior');cls.rel='games/tbs/src/map/map_editor_parishexterior/map.txt';cls.old=mapfab.viewer.grid(before(cls.rel))[1];cls.c=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
 def test_exact_collision_and_existing_art_preserved(self):
  # This is the historical Pass452 artwork contract. Subsequent intentional
  # Pass457/459 edits have separate exact-grid and live reachability tests.
  now=mapfab.viewer.grid(delivered(self.rel))[1];self.assertEqual(len(now),len(self.old))
  changes=[i for i,(a,b) in enumerate(zip(self.old,now)) if a!=b];self.assertEqual(len(changes),79)
  for i in changes:
   x,y=i%128,i//128;self.assertTrue(x<36 and y<32);self.assertEqual(now[i][1:],self.old[i][1:]);self.assertIn(now[i][0],(0x419e,0x4337,0x833a,0x831b,0x8359))
  for f in ('map.s','metatiles.tsv'):
   p='games/tbs/src/map/map_editor_parishexterior/'+f;self.assertEqual(delivered(p),before(p))
 def test_all_entrances_reachable_with_residents(self):
  m=self.m;blocked={(12,16),(27,14),(8,16),(11,23)};start=(17,29);seen={start};q=deque([start])
  while q:
   x,y=q.popleft()
   for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
    n=(x+dx,y+dy)
    if n in seen or n in blocked or not (0<=n[0]<m.W and 0<=n[1]<m.H):continue
    if m.cell(0,*n)[1]==0:seen.add(n);q.append(n)
  for n in ((17,10),(7,11),(27,12),(6,25),(28,25),(8,17),(11,24),(12,17)):
   self.assertIn(n,seen)
 def test_hearing_and_resident_flags_unchanged(self):
  for function in ('ParishWitness','ParishPetitioner','ParishKeeper'):
   def body(t):return t.split('static void '+function+'(void)',1)[1].split('static void ',1)[0]
   self.assertEqual(body(delivered('games/tbs/src/scene/gaol.c')),body(before('games/tbs/src/scene/gaol.c')))
   if function!='ParishWitness':self.assertEqual(body(self.c),body(delivered('games/tbs/src/scene/gaol.c')))
   else:self.assertIn('else Witness(FLAG_PARISH_WITNESS,MsgWeyardParishWitness);',body(self.c))
  for function in ('ParishCourtResident','ParishAssemblyResident'):
   b=self.c.split('static void '+function+'(void)',1)[1].split('\n}',1)[0];self.assertIn('GameFlag_Get(FLAG_PARISH_HEARING)',b);self.assertNotIn('GameFlag_Set',b);self.assertNotIn('PartyInventory_',b)
 def test_vanilla_ledger(self):
  p='games/tbs/text/en.po';old=subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True);base=before(p);now=(ROOT/p).read_text();ledger=json.loads((ROOT/'docs/ashfall-pass452-vanilla-revisions.json').read_text());self.assertEqual(len(ledger['replacements']),5);self.assertEqual(len(ledger['additions']),6)
  def get(t,id):return decode_msgstr(next(b for b in re.split(r'\n\s*\n',t) if re.search(r'^msgid "'+id+r'"$',b,re.M)))
  def fit(t):
   for page in t.split('{page_break}'):
    lines=re.sub(r'\{[^}]+\}','',page).splitlines();self.assertLessEqual(len(lines),3);self.assertLessEqual(max(map(len,lines)),27)
  for r in ledger['replacements']:
   self.assertEqual(get(old,r['id']),get(base,r['id']));self.assertEqual(get(old,r['id']),r['original']);self.assertEqual(get(now,r['id']).replace('\\n','\n'),r['revised']);self.assertNotEqual(get(old,r['id']),get(now,r['id']));fit(r['revised'])
  for a in ledger['additions']:
   self.assertNotIn('msgid "'+a['id']+'"',base);self.assertEqual(get(now,a['id']).replace('\\n','\n'),a['text']);fit(a['text'])
if __name__=='__main__':unittest.main()
