#!/usr/bin/env python3
"""Seeded native Healing Ring repair, cancel and insufficient-funds checks."""
import argparse, json, struct, subprocess, sys
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
from tools.ashfall_devkit.progressionforge import load


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('accept','cancel','poor'),required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 data=load();item=data['items'][265];assert item['use_type']=='ITEM_USE_MAY_BREAK' and item['price']==800
 # Equipped ring avoids the optional subsequent equip prompt. Seeded only.
 entry=265|0x400|0x200;coins=199 if a.case=='poor' else 500
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);off=sp.SAVEBLOCK_OFF+0x2c0+0xd8;struct.pack_into('<15H',buf,off,entry,*([0]*14));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'r464-repair-'+a.case,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVarethIn07','entrance':1,'xz':[136,104],'coins':coins,'flags':['0x96f','0x89f']},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
 def observe(label):
  st=r.snap();slots=struct.unpack('<15H',r.g.read(r.sym['gSaveBlock']+0x2c0+0xd8,30));stock=list(r.g.read(r.sym['gRareItemStock'],128));row=dict(label=label,frame=r.s.frames,coins=st['coins'],slots=list(slots),stock=stock,menu_work=int.from_bytes(r.g.read(r.sym['gMenuWork'],4),'little'),talk_actor=st['talk_actor'],scene=st['scene']);rows.append(row);r.shot(label);return row
 def press(key,label,wait=1.5,hold=.1):r.s.press(key,wait=wait,hold=hold);return observe(label)
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');assert before['coins']==coins and before['slots']==[entry]+[0]*14
  press('UP','face',.3,.04);press('A','shop',2.5)
  for i in range(3):press('RIGHT',f'command-{i}',.5,.04)
  press('A','choose-member',2.5);press('A','choose-item',1.5);offer=press('A','offer',2.5)
  assert offer['menu_work'] and offer['talk_actor']==8 and offer['coins']==coins and offer['slots']==before['slots'],'repair offer not entered'
  if a.case=='poor':
   refusal=press('A','refused',2.5);assert refusal['coins']==coins and refusal['slots']==before['slots']
  else:
   prompt=press('A','yes-no',2.5);assert prompt['coins']==coins and prompt['slots']==before['slots']
   if a.case=='accept':
    press('A','decision',1.0)
    for i in range(9):r.s.run(60);observe(f'work-{i}')
    # Shop text may need to be advanced before hammer work begins.
    press('A','advance-work',8.0)
   else:press('B','decision',3.0)
  contract=dict(schema=1,mode='repair_transactions',transactions=[dict(entry=entry,coins=coins,accept=a.case!='cancel')]);cp=a.out/'contract.json';mp=a.out/'model.json';cp.write_text(json.dumps(contract));subprocess.run([sys.executable,'tools/ashfall_devkit/progressionforge.py',str(cp),'--out',str(mp)],check=True);model=json.loads(mp.read_text())['transactions'][0];rep['model']=model
  for i in range(10):
   row=press('B',f'leave-{i}',2)
   if not row['menu_work'] and row['talk_actor'] is None:break
  end=observe('after');assert not end['menu_work'] and end['talk_actor'] is None,'shop did not exit'
  assert (end['coins'],end['slots'],end['stock'])==(model['coins_after'],[model['entry_after']]+[0]*14,before['stock']),(end,model)
  r.step(100,{'native_save':{}});saved=sp.Sav(r.saved.read_bytes()).buffer(0)
  saved_coins=int.from_bytes(saved[sp.SAVEBLOCK_OFF+16:sp.SAVEBLOCK_OFF+20],'little');saved_slots=list(struct.unpack_from('<15H',saved,off))
  assert (saved_coins,saved_slots)==(end['coins'],end['slots']),'cartridge mismatch'
  r.step(101,{'reload':True});r.s.run(60);continued=observe('continued')
  assert (continued['coins'],continued['slots'],continued['stock'],continued['scene'])==(end['coins'],end['slots'],end['stock'],end['scene']),'Continue mismatch'
  rep['persistence']={'cartridge_coins':saved_coins,'cartridge_slots':saved_slots,'continued_stock_exact':True}
  rep['ok']=True
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc()
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','model','rom_sha256')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
