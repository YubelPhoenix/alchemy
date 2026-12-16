import sys,struct,json
from pathlib import Path
root=Path('/mnt/data/work562');sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
import save_patch as sp
out=Path(__file__).parent/'saturos-earned';out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba';elf=root/'out/tbs-en/tbs-en.elf'
base=Path('/mnt/data/r562-evidence/alex-followup/kalay-door/diagnostic.sav')
r=Run({'name':'R562 Saturos victory to Alex disclosure','start':{'mode':'existing-save','scene':'SceneId_MercuryLighthouseAerie','boot_inputs':['START','START']+['A']*30,'boot_wait':.4}},rom,elf,'.',out,base,'headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
sav=sp.Sav(base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;scene=r.sym['SceneId_MercuryLighthouseAerie'];struct.pack_into('<hhhh',b,sb+0x1c0,scene,27,scene,27)
for f in [0x109,0x251,0x880,0x881,0xbe7]:sp.flag_put(b,f,0)
for f in range(4):sp.flag_put(b,f,1)
struct.pack_into('<i',b,sb+0x1f4,0);b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,0,0,0,0])
for u in range(3):
 for off,v in [(0x10,1400),(0x18,850),(0x1a,700),(0x38,1400)]:struct.pack_into('<H',b,sb+0x2c0+u*0x14c+off,v)
stamp=sp.rom_build_stamp(rom.read_bytes(),r.sym['Resource_BuildStamp']);sp.stamp_diagnostic_buffer(b,stamp^1);sav.store(0,b);fixture=out/'diagnostic.sav';fixture.write_bytes(sav.d)
rep={'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'scope':'seeded extreme party stats, real Saturos battle result and transition; not balance or natural progression'}
try:
 r.start_session(fixture);r.dlg_raw={}
 for k in ['START','START']+['A']*30:
  r.s.press(k,.4)
  if r.snap()['scene']==scene:break
 r.s.run(100)
 for i in range(80):
  st=r.snap()
  if st['scene']==510:
   snap=read_battle_snapshot(r.g,r.sym)
   if snap.get('active') and snap.get('party'):break
  r.s.press('A',.5,hold=.12)
 else:raise RuntimeError('no battle')
 rep['battle']=snap;assert snap['formation']==108 and [p['unit'] for p in snap['party']]==[0,1,2]
 r.s.run(120);r.shot('battle')
 for i in range(1000):
  st=r.snap()
  if st['scene']==scene and st['entrance']==2:break
  if st['scene']==510:r.s.press('A',.22,hold=.06)
  else:r.s.run(20)
 else:raise RuntimeError('no battle return')
 rep['return']=st;rows=[]
 for i in range(80):
  st=r.snap();rows.append(st)
  if st['scene']==r.sym['SceneId_WorldMap'] and st['entrance']==84:break
  if st['scene']==scene:r.shot(f'post-{i:02}');r.s.press('A',.65,hold=.12)
  else:r.s.run(30)
 else:raise RuntimeError('no Mia transition')
 r.s.run(45);rep['end']=r.snap([0,1,2,3]);r.shot('mia-road');rep['rows']=rows;assert rep['end']['flags']=={'0x0':0,'0x1':0,'0x2':0,'0x3':1};rep['ok']=True
except Exception as e:rep['ok']=False;rep['error']=repr(e);r.shot('failure')
finally:
 if r.s:r.s.stop()
 (out/'receipt.json').write_text(json.dumps(rep,indent=2,default=str));print({k:v for k,v in rep.items() if k!='rows'})
