import sys,tempfile,unittest
from pathlib import Path
import flag_registry as f
class Flags(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.src=self.root/'games/tbs/src';self.src.mkdir(parents=True);self.h=self.root/'games/tbs/include/flags.h';self.h.parent.mkdir();self.h.write_text('#define FLAG_EXISTING 0xa0d\n')
 def tearDown(self):self.tmp.cleanup()
 def test_scene_and_inc(self):
  (self.src/'test.inc').write_text('''// GameFlag_Set(0xa1f);
struct Trigger t[] = {
 {TRIGGER_TALK, 1, IF_FLAG_SET(0xa0e), MSGNO(0xb00)},
 {PSYNERGY_ON_ACTOR(ABILITY_MOVE), 9, 0xa0f, EVENT(test)},
 {TRIGGER_TALK, 1, 0x1a10, MSGNO(0xb01)},
 {TRIGGERS_END},
};
struct ActorTemplate a[] = {
 {SPRITE_MAN, 0xa11, MOVEMENT_TYPE_STAND, PIXELS(0xb02), 0, 0},
};
void f(void) { GameFlag_Set(0xa12); GameFlag_Get(0xa0d); }
''');self.assertEqual(f.numeric_uses(self.root),set(range(0xa0d,0xa13)));self.assertEqual(f.allocate(self.root,'FLAG_NEW'),[0xa13]);self.assertFalse(any(x.get('id')==0xa0d for x in f.check(self.root)))
 def test_wrap_and_retired(self):
  (self.src/'x.c').write_text('void f(){ GameFlag_Set(0x2000); GameFlag_Clear(0xa03); }');self.assertEqual({x['rule'] for x in f.check(self.root) if x['severity']=='error'},{'FLAG_BARE_WRAPS','FLAG_RETIRED_BARE_USED'})
 def test_retired_watcher(self):
  for bit in (0x884,0x885,0x886):
   self.assertFalse(any(a<=bit<=b for a,b in f.scan(self.root)['free_runs']))
  self.h.write_text('#define FLAG_BAD_WATCHER 0x884\n')
  (self.src/'x.c').write_text('void f(){ GameFlag_Set(0x885); }')
  self.assertEqual({x['rule'] for x in f.check(self.root) if x['severity']=='error'}, {'FLAG_RETIRED_SLOT_USED','FLAG_RETIRED_BARE_USED'})
 def test_registry_reservation(self):
  reg={'allocations':{'0xa0e':{'name':'FLAG_RESERVED'}}}; self.assertEqual(f.allocate(self.root,'FLAG_NEW',registry=reg),[0xa0f]);self.assertFalse(any(a<=0xa0e<=b for a,b in f.scan(self.root,reg)['free_runs']));(self.src/'x.inc').write_text('void f(){ GameFlag_Set(0xa0e); }');self.assertIn('REGISTRY_BARE_ID_TAKEN',[x['rule'] for x in f.check(self.root,reg)])
 def test_other_branch_literal(self):
  other=self.root/'other'; p=other/'games/tbs/src';p.mkdir(parents=True);h=other/'games/tbs/include';h.mkdir();(h/'flags.h').write_text('');(p/'x.inc').write_text('void f(){GameFlag_Set(0xa0e);}');self.assertEqual(f.allocate(self.root,'FLAG_NEW',others=[other]),[0xa0f])
 def test_bad_count(self):
  with self.assertRaises(ValueError):f.allocate(self.root,'FLAG_NEW',count=0)
if __name__=='__main__':unittest.main()
