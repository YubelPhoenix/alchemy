"""Guard existing event priority and evidence requirements for town aftermath."""
import unittest
from test_pass295_continuity import section

class TownConsequences(unittest.TestCase):
 def test_altin_witness(self):
  s=section('altin.c','static void Altin_TalkToWomanAfterDrain(void)','static void Altin_KegareSupplies(void)')
  self.assertIn('if (!GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_WITNESSED))',s)
  self.assertIn('GameFlag_Get(FLAG_WEYARD_ALTIN_SHOP_CLEARED) ?\n          MsgWeyardAltinWitnessCorrection : MsgWeyardAltinDoubleRepeat',s)
  self.assertIn('else if (GameFlag_Get(FLAG_WEYARD_KEGARE_ALTIN_WITNESSED) &&\n             GameFlag_Get(FLAG_WEYARD_ALTIN_SHOP_CLEARED))',s)
  self.assertLess(s.rindex('MsgWeyardAltinWitnessCorrection'),s.index('Altin_FoodDonor()'))
  self.assertIn('Altin_FoodMedicineReward();',s)
 def test_suhalla_priority(self):
  s=section('suhalla.c','struct Trigger gSuhallaTriggersLater[]','// clang-format on')
  rows=[l for l in s.splitlines() if 'TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA,' in l]
  self.assertEqual(len(rows),4)
  for line,flag in zip(rows,['FLAG_WEYARD_AJA_EXECUTION_WITNESSED','FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED','FLAG_WEYARD_GATE_HERB_GIVEN','CONDITION_ALWAYS']):self.assertIn(flag,line)
  self.assertIn('IF_FLAG_SET(FLAG_WEYARD_GATE_HERB_GIVEN), MSGNO(MsgWeyardSuhallaHerbWitnessThought)',s)
if __name__=='__main__':unittest.main()
