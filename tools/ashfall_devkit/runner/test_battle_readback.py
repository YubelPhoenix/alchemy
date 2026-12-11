import unittest,struct
from battle_readback import read_battle_snapshot,UNIT_SIZE
class Memory:
 def __init__(self):self.mem={};self.halted=False
 def halt(self):self.halted=True
 def resume(self):self.halted=False
 def put(self,a,b):self.mem.update({a+i:v for i,v in enumerate(b)})
 def read(self,a,n):assert self.halted;return bytes(self.mem.get(a+i,0) for i in range(n))
class BattleReadback(unittest.TestCase):
 def setUp(self):
  self.g=Memory();self.s={'gSaveBlock':0x02000000,'gBattleWork':0x03000000,'gEnemyUnits':0x03000004};self.work=0x02008000;self.enemy=0x02010000
  self.g.put(self.s['gSaveBlock']+448,struct.pack('<H',510));self.g.put(self.s['gBattleWork'],struct.pack('<I',self.work));self.g.put(self.s['gEnemyUnits'],struct.pack('<I',self.enemy));self.g.put(self.work,struct.pack('<i',390));self.g.put(self.work+0x58,struct.pack('<7h',0,1,2,3,255,0,0));self.g.put(self.work+0x66,struct.pack('<7h',128,255,0,0,0,0,0));self.g.put(self.enemy+0x34,struct.pack('<hhhhHHH',9000,999,7200,900,580,150,260));self.g.put(self.enemy+0xf,bytes([46]));self.g.put(self.enemy+0x128,bytes([174]));self.g.put(self.enemy+0x14a,struct.pack('<H',999))
 def test_live(self):
  d=read_battle_snapshot(self.g,self.s);self.assertEqual(d['formation'],390);self.assertEqual(len(d['party']),4);self.assertEqual(d['enemies'][0]['hp'],7200);self.assertEqual(d['enemies'][0]['level'],46);self.assertEqual(d['enemies'][0]['enemy_id'],174);self.assertFalse(self.g.halted)
 def test_inventory_quantity_and_flags(self):
  self.g.put(self.enemy+0xd8,struct.pack('<15H',0xe2,0xb4|0x800,0xb4|0x200,*([0]*12)))
  d=read_battle_snapshot(self.g,self.s);self.assertEqual(d['enemies'][0]['inventory'],{'226':1,'180':3})
  self.assertFalse(self.g.halted)
 def test_no_stale_outside_battle(self):
  self.g.put(self.s['gSaveBlock']+448,struct.pack('<H',44));self.assertFalse(read_battle_snapshot(self.g,self.s)['active']);self.assertFalse(self.g.halted)
 def test_removed_slots_preserve_surviving_units(self):
  self.g.put(self.work+0x66,struct.pack('<7h',128,254,130,255,0,0,0));d=read_battle_snapshot(self.g,self.s);self.assertEqual([u['unit'] for u in d['enemies']],[128,130]);self.assertFalse(self.g.halted)
 def test_no_live_enemies(self):
  self.g.put(self.work+0x66,struct.pack('<7h',254,254,255,0,0,0,0));self.assertEqual(read_battle_snapshot(self.g,self.s)['enemies'],[])
 def test_malformed_list(self):
  self.g.put(self.work+0x66,struct.pack('<7h',128,128,255,0,0,0,0));self.assertRaises(ValueError,read_battle_snapshot,self.g,self.s);self.assertFalse(self.g.halted)
if __name__=='__main__':unittest.main()
