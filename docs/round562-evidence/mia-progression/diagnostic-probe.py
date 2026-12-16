import os,sys,struct,json
from pathlib import Path
root=Path('/mnt/data/work562');sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
import save_patch as sp
case=sys.argv[1]; win=case=='victory'; out=Path(__file__).parent/case;out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba'; elf=root/'out/tbs-en/tbs-en.elf'
base=Path('/mnt/data/r562-evidence/alex-followup/kalay-door/diagnostic.sav')
r=Run({'name':'Mia level floor '+case,'start':{'mode':'existing-save','scene':'SceneId_WorldMap','boot_inputs':['START','START']+['A']*30,'boot_wait':.4}},rom,elf,'.',out,base,'headless',host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host')
sav=sp.Sav(base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;u=sb+0x2c0+3*0x14c
scene=r.sym['SceneId_WorldMap'];struct.pack_into('<hhhh',b,sb+0x1c0,scene,84,scene,84)
struct.pack_into('<i',b,sb+0x1f4,3);b[sb+0x1f8:sb+0x200]=bytes([3,0,0,0,0,0,0,0])
for f in range(8):sp.flag_put(b,f,int(f==3))
for f in [0x109,0x251,0x880,0x881,0xa05]:sp.flag_put(b,f,0)
for f in [0x96f,0x89f,0x8e2,0x160,0x889]:sp.flag_put(b,f,1)
# Extreme diagnostic fixture: no claim of normal balance.
for off,value in [(0x10,1400 if win else 1),(0x18,850 if win else 1),(0x1a,700 if win else 1),(0x14,0x4000),(0x16,0x4000)]:struct.pack_into('<H',b,u+off,value)
stamp=sp.rom_build_stamp(rom.read_bytes(),r.sym['Resource_BuildStamp']);sp.stamp_diagnostic_buffer(b,stamp^1)
sav.store(0,b);fixture=out/'diagnostic.sav';fixture.write_bytes(sav.d)
def unpack(raw):
 return {'level':raw[15],'exp':struct.unpack_from('<I',raw,0x124)[0],'base':list(struct.unpack_from('<hh',raw,0x10))+list(struct.unpack_from('<HHH',raw,0x18)),'hp':struct.unpack_from('<h',raw,0x38)[0],'psynergy':list(struct.unpack_from('<32H',raw,0x58))}
def read():
 r.g.halt()
 try:return unpack(r.g.read(r.sym['gSaveBlock']+0x2c0+3*0x14c,0x14c))
 finally:r.g.resume()
rep={'case':case,'fixture':unpack(b[u:u+0x14c]),'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'scope':'seeded extreme stats; not natural playthrough or balance evidence'}
try:
 r.start_session(fixture)
 r.dlg_raw={}
 for k in ["START","START"]+["A"]*30:
  r.s.press(k,.4)
  if r.snap()["scene"]==scene:break
 r.s.run(100);rep['before']=read();r.shot('approach')
 for i in range(80):
  st=r.snap()
  if st['scene']==510:
   snap=read_battle_snapshot(r.g,r.sym)
   if snap.get('active') and snap.get('party'):break
  if st["scene"]==scene:r.shot(f'approach-{i:02}');r.s.press('A',.5,hold=.12)
  else:r.s.run(30)
 else:raise RuntimeError('battle not reached')
 rep['battle']=snap;rep['boosted']=read();r.s.run(150);r.shot('battle-entry');assert snap['formation']==382 and snap['party'][0]['unit']==3 and rep['boosted']['level']==24
 for i in range(1000):
  st=r.snap()
  if st['scene']==scene and st['entrance']==(85 if win else 84):
   after=read()
   if after['level']<24:
    rep['returned']=after;rep['return_state']=st;r.s.run(120);r.shot('return');break
  if st['scene']==510:r.s.press('A',.22,hold=.06)
  else:r.s.run(20)
 else:raise RuntimeError('battle did not return')
 assert rep['returned']['level']<24 and rep['returned']['psynergy']==rep['before']['psynergy']
 if not win:
  assert rep['returned']['exp']==rep['before']['exp'] and rep['returned']['base']==rep['before']['base']
 else:
  assert rep['returned']['exp']==rep['before']['exp']+900 and rep['returned']['base']==rep['before']['base']
  for i in range(150):
   st=r.snap()
   if st['scene']==scene and st['entrance']==86 and not r.dialogue_open():break
   if r.dialogue_open():r.s.press('A',.6,hold=.12)
   else:r.s.run(30)
  else:raise RuntimeError('reunion not completed')
  rep['reunited']=read();r.shot('reunion');r.step(100,{'native_save':{'flags':['0x880','0x881','0xa05']}});r.step(101,{'reload':True});rep['continued']=read();r.shot('continue');assert rep['continued']['level']==rep['reunited']['level'] and rep['continued']['exp']==rep['reunited']['exp'] and rep['continued']['base']==rep['reunited']['base'];rep['native_save_steps']=r.rep['steps']
 rep['ok']=True
except Exception as e:
 rep['ok']=False;rep['error']=repr(e)
 if r.s:r.shot('failure')
finally:
 if r.s:r.s.stop()
 (out/'receipt.json').write_text(json.dumps(rep,indent=2,default=str));print(json.dumps({k:v for k,v in rep.items() if k not in ['native_save_steps']},default=str),flush=True)
