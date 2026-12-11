"""Guard Aja account and independent warning paths without changing story flags."""
import unittest
from test_pass295_continuity import section
class Caravan(unittest.TestCase):
 def test_trigger_priority(self):
  s=section('kalay.c','struct Trigger gKalay_TownTriggers[]','TRIGGERS_END')
  for trigger in ['TRIGGER_TALK','PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)']:
   rows=[l for l in s.splitlines() if trigger+', ACTOR_WOMAN_ON_HAMMETS_CARAVANS,' in l]
   conditions=['FLAG_WEYARD_AJA_ACCOUNT_RETURNED','FLAG_WEYARD_AJA_LETTER_WARNING_DELIVERED','CONDITION_ALWAYS']
   if trigger=='TRIGGER_TALK':conditions.insert(0,'FLAG_WEYARD_AJA_SUHALLA_RELAY')
   self.assertEqual(len(rows),len(conditions))
   for row,condition in zip(rows,conditions):self.assertIn(condition,row)
 def test_combined_warning_and_account(self):
  s=section('kalay.c','static void Kalay_CaravanAccountAftermath(void)','// The merchant introduction')
  self.assertIn('if (GameFlag_Get(FLAG_WEYARD_AJA_LETTER_WARNING_DELIVERED))',s)
  self.assertLess(s.index('MsgWeyardAjaLetterCaravan'),s.index('MsgWeyardAjaCaravanAccountAfter'))
  self.assertNotIn('GameFlag_Set',s)
if __name__=='__main__':unittest.main()
