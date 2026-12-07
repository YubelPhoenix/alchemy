"""Provenance guard tests, not emulator acceptance."""
import tempfile,unittest,json
from pathlib import Path
from campaign_chain import ChainError,load_plan,validate_report,handoff,sha,scenario_hash,RUNNER
class TestCampaignChain(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name)
  self.a={'name':'a','start':{'mode':'natural','scene':'SceneId_Vale','boot_inputs':['A']},'steps':[{'native_save':{'flags':['0x1']}}]}
  self.b={'name':'b','start':{'mode':'existing-save','scene':'SceneId_Vale','boot_inputs':['A']},'steps':[{'expect':{'scene':'SceneId_Vale'}}]}
 def tearDown(self):self.t.cleanup()
 def plan(self):
  for n,s in [('a',self.a),('b',self.b)]: (self.p/(n+'.json')).write_text(json.dumps(s))
  p=self.p/'plan.json';p.write_text(json.dumps({'segments':[{'scenario':'a.json','handoff_flags':{'0x1':1}},{'scenario':'b.json'}]}));return p
 def report(self,s):return {'status':'passed','ok':True,'rom_sha256':'r','elf_sha256':'e','runner_sha256':sha(RUNNER),'scenario_sha256':scenario_hash(s),'start':s['start'],'steps':[{'i':i,'step':v} for i,v in enumerate(s['steps'])]}
 def test_valid(self):self.assertEqual(len(load_plan(self.plan())[1]),2)
 def test_reject_diagnostic(self):
  self.b['start']['mode']='diagnostic';self.assertRaises(ChainError,load_plan,self.plan())
 def test_reject_missing_save(self):
  self.a['steps']=[{'expect':{'scene':'SceneId_Vale'}}];self.assertRaises(ChainError,load_plan,self.plan())
 def test_reject_patch(self):
  self.b['start']['flags']=['0x1'];self.assertRaises(ChainError,load_plan,self.plan())
 def test_reject_savestate(self):
  self.a['steps'].insert(0,{'checkpoint':'fake'});self.assertRaises(ChainError,load_plan,self.plan())
 def test_verify_native_report(self):
  r=self.report(self.a);validate_report(r,self.a,'r','e');r['diagnostic_build_stamp']={};self.assertRaises(ChainError,validate_report,r,self.a,'r','e')
 def test_save_link(self):
  r=self.report(self.b);r.update(source_save_sha256='s',boot_state={'scene':7});validate_report(r,self.b,'r','e','s',7);self.assertRaises(ChainError,validate_report,r,self.b,'r','e','other',7);self.assertRaises(ChainError,validate_report,r,self.b,'r','e','s',8)
 def test_native_save_readback(self):
  r=self.report(self.a);r['steps'][0]['saved_file']={'scene':7,'flags':{'0x1':1}};r['evidence']={'save':'NATIVE save through the game'};path=self.p/'native-save-0.sav';path.write_bytes(bytes(65536));self.assertEqual(handoff(r,self.a,self.p,{'0x1':1})[1],sha(path));self.assertRaises(ChainError,handoff,r,self.a,self.p,{'0x1':0})
if __name__=='__main__':unittest.main()
