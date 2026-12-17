import sys,json,hashlib,traceback
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/runner')
from ashfall_runner import Run
root=Path('/mnt/data/r584-native-final');root.mkdir(exist_ok=True)
rom=Path('out/tbs-en/tbs-en.gba');elf=Path('out/tbs-en/tbs-en.elf');base=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav')
F=['0xea0','0xea1','0xea2','0xea3','0xea4','0xb13','0xb14','0xb15']
r=Run(dict(name='R584 lower-world arrival native save and power-cycle',start=dict(mode='existing-save',scene='SceneId_TunnelRuinsGreatStatue',boot_inputs=['START','START']+['A']*30)),rom,elf,Path('/tmp'),root/'run',base,'headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
r.rep['observations']=[]
def state(label):
 st=r.snap([int(f,0) for f in F]);st['label']=label;r.rep['observations'].append(st);r.s.shot(root/(label+'.png'));r.write_report();print(label,st,flush=True);return st
try:
 r.make_save();r.start_session(r.save);r.continue_game();r.s.run(60);a=state('01-tunnel')
 assert a['scene']==r.scene_id('SceneId_TunnelRuinsGreatStatue')
 for i in range(10):
  r.s.hold(['UP'],12);r.s.run(140)
  if r.snap()['scene']==r.scene_id('SceneId_LowerWorld'):break
 r.s.run(120);a=state('02-arrival');assert a['scene']==r.scene_id('SceneId_LowerWorld');assert r.flag(0xea0)==r.flag(0xea1)==r.flag(0xea4)==1
 r.s.press('R',2);r.s.shot(root/'03-navigation.png');r.s.press('B',1)
 r.step(4,{'native_save':{'flags':F}});r.step(5,{'reload':True});r.s.run(60);b=state('04-continued')
 assert a['scene']==b['scene'] and a['flags']==b['flags'] and max(abs(a[k]-b[k]) for k in ('x','z'))<=2,(a,b)
 r.s.press('R',2);r.s.shot(root/'05-navigation-continued.png');r.s.press('B',1)
 # Walk back to the entrance at PASSAGE_Z, 28 pixels north of arrival.
 r.s.hold(['UP'],40);r.s.run(160);c=state('06-return');assert c['scene']==r.scene_id('SceneId_TunnelRuinsGreatStatue'),c
 assert c['flags']['0xea0']==0 and c['flags']['0xea1']==1,c
 r.rep.update(ok=True,status='passed')
except Exception as e:
 r.rep.update(ok=False,status='failed',error=repr(e));traceback.print_exc()
finally:
 r.write_report();
 if hasattr(r,'s'):r.s.stop()
