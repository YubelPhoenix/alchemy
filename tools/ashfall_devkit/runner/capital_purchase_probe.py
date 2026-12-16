#!/usr/bin/env python3
"""Ordinary shop purchase via controller; compare native bag and coins with Progressionforge."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
from tools.ashfall_devkit.progressionforge import load
from tools.ashfall_devkit.progression_route import route, native_inventory_checkpoint

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--cancel',action='store_true');p.add_argument('--save-reload',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);off=sp.SAVEBLOCK_OFF+0x2c0+0xd8;struct.pack_into('<15H',buf,off,0xb4|(2<<11),*([0]*14));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'capital-shop-purchase-cancel' if a.cancel else 'capital-shop-purchase','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVarethIn07','entrance':1,'xz':[136,104],'coins':100,'flags':['0x96f','0x89f']},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def observe(label):
  st=r.snap();slots=struct.unpack('<15H',r.g.read(r.sym['gSaveBlock']+0x2c0+0xd8,30));row=dict(label=label,frame=r.s.frames,coins=st['coins'],slots=list(slots),menu_work=int.from_bytes(r.g.read(r.sym['gMenuWork'],4),'little'),talk_actor=st['talk_actor'],scene=st['scene'],x=st['x'],z=st['z']);rows.append(row);r.shot(label);return row
 def press(key,label,wait=1.5,hold=.1):r.s.press(key,wait=wait,hold=hold);return observe(label)
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');assert before['coins']==100 and before['slots']==[0x10b4]+[0]*14
  press('UP','face',.3,.04);press('A','shop',2.5);press('A','buy-command',2.5);press('A','choose-item',2.5);press('A','recipient',2.5);offer=press('RIGHT','quantity-two',.5)
  assert offer['menu_work'] and offer['talk_actor']==8 and offer['coins']==before['coins'] and offer['slots']==before['slots'],'shop quantity selection not entered'
  after=press('B' if a.cancel else 'A','decision',3.0)
  data=load();plan={'name':sc['name'],'roster':['Isaac'],'coins':before['coins'],'initial':{'Isaac':{'xp':0,'bag':[{'item':0xb4,'quantity':3,'equipped':False}]}},'stages':[{'id':'purchase','requires':[],'steps':[{'shop':38,'item':0xb4,'quantity':2,'recipient':'Isaac'}],'checkpoints':[]}]};model=route(data,plan);assert not model['problems'];expected=model['initial'] if a.cancel else model['final'];expected_slots=[0xb4|((expected['bags']['Isaac'][0]['quantity']-1)<<11)]+[0]*14
  rep['model']={'plan':plan,'result':model,'scope':'selected unit bag and coin delta only; XP placeholder not compared'}
  assert after['coins']==expected['coins'] and after['slots']==expected_slots,(after,expected)
  for i in range(6):
   row=press('B',f'leave-{i}',2)
   if not row['menu_work'] and row['talk_actor'] is None:break
  end=observe('after');assert not end['menu_work'] and end['talk_actor'] is None,'shop did not exit';assert end['coins']==after['coins'] and end['slots']==after['slots']
  rep['checkpoints']={'shop_exit':native_inventory_checkpoint(data,expected,'Isaac',end['coins'],end['slots'])};assert rep['checkpoints']['shop_exit']['ok']
  if a.save_reload:
   r.step(100,{'native_save':{}});saved=sp.Sav(r.saved.read_bytes()).buffer(0)
   saved_coins=int.from_bytes(saved[sp.SAVEBLOCK_OFF+16:sp.SAVEBLOCK_OFF+20],'little');saved_slots=struct.unpack_from('<15H',saved,off)
   rep['checkpoints']['cartridge']=native_inventory_checkpoint(data,expected,'Isaac',saved_coins,saved_slots);assert rep['checkpoints']['cartridge']['ok'],rep['checkpoints']['cartridge']
   r.step(101,{'reload':True});r.s.run(60);continued=observe('continued');rep['checkpoints']['continued']=native_inventory_checkpoint(data,expected,'Isaac',continued['coins'],continued['slots']);assert rep['checkpoints']['continued']['ok'] and continued['scene']==end['scene'],rep['checkpoints']['continued']
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','rom_sha256','elf_sha256')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
