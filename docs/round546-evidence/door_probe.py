import sys,os,struct,json
from pathlib import Path
sys.path.insert(0,'/mnt/data/alchemy/tools/ashfall_devkit/runner')
from ashfall_runner import Run
from lighting_clock_trace import TAG
import save_patch as sp
root=Path('/mnt/data/forge-review/elder-adjacent-door');root.mkdir(exist_ok=True)
repo=Path('/mnt/data/alchemy');os.environ['ASHFALL_MGBA_HOST']='/mnt/data/build-kit/mgba-headless/mgba_host'
sav=sp.Sav(Path('/mnt/data/build-kit/qa/pass247/original.sav').read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30000);sav.store(0,buf);seed=root/'seed.sav';seed.write_bytes(sav.d)
sc={'name':'R546 elder adjacent door','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':3,'xz':[248,360],'flags':['0x96f','0x89f']},'steps':[]}
r=Run(sc,repo/'out/tbs-en/tbs-en.gba',repo/'out/tbs-en/tbs-en.elf','.',root,seed,'headless');r.s=None
try:
 r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
 def elder():
  ptr=lambda a:int.from_bytes(r.g.read(a,4),'little');p=ptr(ptr(r.sym['gFieldWork'])+0x14+4*8);return [i/65536 for i in struct.unpack('<iii',r.g.read(p+8,12))]
 for i in range(600):
  if elder()[0]==216:break
  r.s.run(1)
 print('elder',elder(),'start',r.snap(),flush=True);assert elder()[0]==216;r.shot('elder-at-endpoint')
 r.s.hold(('UP',),20);r.s.run(90);print('after up',r.snap(),flush=True);r.shot('approach')
 if r.snap()['scene']==r.scene_id('SceneId_NorthroadCaerVareth'):
  r.s.hold(('UP',),35);r.s.run(90)
 r.shot('inside');print('inside',r.snap(),flush=True);assert r.snap()['scene']==r.scene_id('SceneId_NorthroadCaerVarethIn02')
 r.s.press('DOWN',hold=.45,wait=1.5);r.s.run(60);r.shot('returned');print('returned',r.snap(),flush=True);assert r.snap()['scene']==r.scene_id('SceneId_NorthroadCaerVareth');r.rep['ok']=True
except Exception as e:
 r.rep['ok']=False;r.rep['error']=repr(e);raise
finally:
 r.write_report()
 if r.s:r.s.stop()
