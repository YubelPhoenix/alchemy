"""Pin rescue-specific dialogue and the earned road-watch private thought."""
import json, re, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr, validate

def entries(s):
 return {m[2]:(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',s) if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}

class XianAftercare(unittest.TestCase):
 def test_baseline_and_exact_revisions(self):
  p='games/tbs/text/en.po'; base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); now=entries((ROOT/p).read_text()); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); rows={x['id']:x for x in ledger['replacements']}
  for id in ('06761','06767'):
   self.assertEqual(base[id],(rows[id]['context'],rows[id]['original'])); self.assertEqual(now[id],(rows[id]['context'],rows[id]['revised'].replace('\n',r'\n')));self.assertNotEqual(base[id],now[id]);validate(id,base[id][1],now[id][1])
  self.assertNotIn('12704',base); self.assertEqual(now['12704'][0],'MsgSarahXianWatchThought');validate('12704',now['12704'][1],now['12704'][1]);self.assertIn('12704',{a['id'] for a in ledger['additions']})
 def test_rescue_thought_branch_preserved(self):
  s=(ROOT/'games/tbs/src/scene/lacquer_rooms_b.c').read_text().split('struct Trigger gLacquerRoomsB_SchoolRoomTriggers[]')[1]
  self.assertLess(s.index('ACTOR_HSU, FLAG_HSU_RESCUED_WITHOUT_PARTY, MSGNO(MsgXianInteriorsIKnewHelpWouldComeWhen)'),s.index('ACTOR_HSU, CONDITION_ALWAYS, MSGNO(MsgXianInteriorsIKnewHelpWouldComeWhenI)'))
 def test_road_watch_not_credited_before_witness(self):
  s=(ROOT/'games/tbs/src/scene/xian.c').read_text();rows=[l.strip() for l in s.splitlines() if 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ), ACTOR_YOUNG_MAN_WELCOMING_TRAVELERS,' in l]
  self.assertEqual(len(rows),3);self.assertIn('IF_FLAG_SET(FLAG_WEYARD_SARAH_XIAN_WATCH), MSGNO(MsgSarahXianWatchThought)',rows[0]);self.assertIn('FLAG_XIAN_HEARD_HSU_TRAPPED, MSGNO(MsgXianTheseChildrenMustHaveComeTo)',rows[1]);self.assertIn('CONDITION_ALWAYS, MSGNO(MsgXianHsuWasCaughtUnderABoulder)',rows[2]);self.assertEqual(s.count('GameFlag_Set(FLAG_WEYARD_SARAH_XIAN_WATCH)'),1)
if __name__=='__main__':unittest.main()
