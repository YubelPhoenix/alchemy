"""Pin reviewed catalogue rows and earned-state branches without new rewards."""
import json, subprocess, unittest
from test_pass457_xian_aftercare import ROOT, entries, validate

class OssuaryConsequences(unittest.TestCase):
 def test_exact_vanilla_replacements_and_new_ids(self):
  p='games/tbs/text/en.po'
  base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True))
  now=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
  for i in ('05982','05983'):
   self.assertEqual(base[i],(rows[i]['context'],rows[i]['original']));self.assertEqual(now[i],(rows[i]['context'],rows[i]['revised'].replace('\n',r'\n')));self.assertNotEqual(base[i],now[i]);validate(i,base[i][1],now[i][1])
  for i in ('12705','12706'):
   self.assertNotIn(i,base);self.assertIn(i,{r['id'] for r in ledger['additions']});validate(i,now[i][1],now[i][1])
 def test_reported_impressions_required(self):
  s=(ROOT/'games/tbs/src/scene/gaol.c').read_text(); trigger='PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,'
  new=trigger+'IF_FLAG_SET(FLAG_OSSUARY_IMPRESSIONS_SHARED),MSGNO(MsgWeyardBlackmereImpressionsThought)'
  old=trigger+'CONDITION_ALWAYS,MSGNO(MsgWeyardBlackmereWitnessThought)'
  self.assertLess(s.index(new),s.index(old));self.assertEqual(s.count('GameFlag_Set(FLAG_OSSUARY_IMPRESSIONS_SHARED)'),1)
 def test_repeat_register_only_after_comparison(self):
  s=(ROOT/'games/tbs/src/scene/ossuary.inc').read_text().split('static void OssuaryRegister(void) {')[1].split('static void OssuaryGuardian(void)')[0]
  self.assertIn('else if (GameFlag_Get(FLAG_OSSUARY_IMPRESSIONS_COMPARED))\n   FieldMessage_Show(MsgWeyardOssuaryRegisterCompared,1);',s)
  self.assertEqual(s.count('GameFlag_Set('),1);self.assertNotIn('PartyInventory',s)
 def test_palace_story_phase(self):
  s=(ROOT/'games/tbs/src/scene/mccoy_palace.c').read_text();
  for actor,early,later in [('ACTOR_VILLAGER_FOLLOW_RED_CARPET','MsgBilibinHowManyTimesDoIHave','MsgBilibinIFeelSorryForTheWarriors'),('ACTOR_VILLAGER_DO_NOT_OFFEND_MCCOY','MsgBilibinTheyShouldNeverHaveLetSuch','MsgBilibinIWonderWhatKindOfTreasure')]:
   self.assertLess(s.index(f'{actor}, FLAG_MCCOY_PALACE_REWARD_TAKEN, MSGNO({early})'),s.index(f'{actor}, CONDITION_ALWAYS, MSGNO({later})'))
if __name__=='__main__':unittest.main()
