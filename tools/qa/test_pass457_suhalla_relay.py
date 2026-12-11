"""Pin the earned local Aja-order relay and both original storm answers."""
import json, re, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr, validate

def entries(s):
 return {m[2]:(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',s) if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}

class SuhallaRelay(unittest.TestCase):
 def test_exact_dialogue_and_fit(self):
  p='games/tbs/text/en.po'; base=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); now=entries((ROOT/p).read_text()); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); rows={x['id']:x for x in ledger['replacements']}
  for id in ('09693','09694'):
   self.assertEqual(base[id],(rows[id]['context'],rows[id]['original'])); self.assertEqual(now[id],(rows[id]['context'],rows[id]['revised'].replace('\n',r'\n')));self.assertNotEqual(base[id],now[id]);validate(id,base[id][1],now[id][1])
  for a in ledger['additions']:
   if 'SuhallaRelay' in a['context']:
    id=a['id'];self.assertNotIn(id,base);self.assertEqual(now[id][0],a['context']);validate(id,now[id][1],now[id][1])
 def test_relay_requires_earned_revocation(self):
  s=(ROOT/'games/tbs/src/scene/suhalla.c').read_text();f=s.split('static void Suhalla_RelayAjaOrder(void) {')[1].split('\n}')[0]; self.assertEqual(s.count('GameFlag_Set(FLAG_WEYARD_AJA_SUHALLA_RELAY)'),1);self.assertNotIn('GameFlag_Clear',f);self.assertNotIn('GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)',f)
  later=s.split('struct Trigger gSuhallaTriggersLater[]')[1]; rows=[l for l in later.splitlines() if 'TRIGGER_TALK, ACTOR_MAN_NEVER_TRUSTING_ANGARA,' in l]; self.assertIn('IF_FLAG_SET(FLAG_WEYARD_AJA_SUHALLA_RELAY)',rows[0]);self.assertIn('IF_FLAG_SET(FLAG_WEYARD_LALIVERO_ORDER_REVOKED), EVENT(Suhalla_RelayAjaOrder)',rows[1]); self.assertIn('CONDITION_ALWAYS',rows[-1]);self.assertIn('ACTOR_MAN_NEVER_TRUSTING_ANGARA, IF_FLAG_SET(FLAG_WEYARD_AJA_SUHALLA_RELAY), MSGNO(MsgWeyardAjaSuhallaRelayThought)',later)
 def test_storm_choices_unchanged(self):
  s=(ROOT/'games/tbs/src/scene/suhalla.c').read_text().split('static void Suhalla_AskIfBroughtBySandstorm(s32 actorId) {')[1].split('\n}')[0]; self.assertIn('Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0',s);self.assertIn('firstMessage + 1',s);self.assertIn('firstMessage + 2',s)
if __name__=='__main__':unittest.main()
