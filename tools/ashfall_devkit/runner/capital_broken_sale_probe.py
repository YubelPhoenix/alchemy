#!/usr/bin/env python3
"""Native seeded broken Healing Ring resale/cancel, including artifact stock."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
from tools.ashfall_devkit.progressionforge import load
from tools.ashfall_devkit.progression_route import sale_transaction


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--cancel',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 data=load();item=data['items'][265];assert item['use_type']=='ITEM_USE_MAY_BREAK' and item['artifact_counter']==96
 entry=item['id']|0x400;counter=item['artifact_counter']-1
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);off=sp.SAVEBLOCK_OFF+0x2c0+0xd8;struct.pack_into('<15H',buf,off,entry,*([0]*14));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'r454-broken-ring-cancel' if a.cancel else 'r454-broken-ring-sale','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVarethIn07','entrance':1,'xz':[136,104],'coins':100,'flags':['0x96f','0x89f']},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
 def observe(label):
  st=r.snap();slots=struct.unpack('<15H',r.g.read(r.sym['gSaveBlock']+0x2c0+0xd8,30));stock=list(r.g.read(r.sym['gRareItemStock'],128));row=dict(label=label,frame=r.s.frames,coins=st['coins'],slots=list(slots),stock=stock,menu_work=int.from_bytes(r.g.read(r.sym['gMenuWork'],4),'little'),talk_actor=st['talk_actor'],scene=st['scene']);rows.append(row);r.shot(label);return row
 def press(key,label,wait=1.5,hold=.1):r.s.press(key,wait=wait,hold=hold);return observe(label)
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');assert before['coins']==100 and before['slots']==[entry]+[0]*14 and before['stock'][counter]<99
  press('UP','face',.3,.04);press('A','shop',2.5);press('RIGHT','sell-command',.5);press('A','choose-member',2.5);press('A','choose-item',1.5);offer=press('A','offer',2.5);assert offer['menu_work'] and offer['talk_actor']==8 and offer['coins']==before['coins'] and offer['slots']==before['slots'],'shop offer not entered'
  prompt=press('A','yes-no',2.5);assert prompt['coins']==before['coins'] and prompt['slots']==before['slots']
  after=press('B' if a.cancel else 'A','decision',3.0)
  contract=dict(entry=entry,quantity=1,coins=before['coins'],stock_before=before['stock'][counter],accept=not a.cancel);model=sale_transaction(data,**contract);rep['model']=model;rep['contract']=contract
  expected_slots=[model['entry_after']]+[0]*14;expected_stock=before['stock'][:];expected_stock[counter]=model['artifact_stock_after']
  assert (after['coins'],after['slots'],after['stock'])==(model['coins_after'],expected_slots,expected_stock),(after,model)
  for i in range(6):
   row=press('B',f'leave-{i}',2)
   if not row['menu_work'] and row['talk_actor'] is None:break
  end=observe('after');assert not end['menu_work'] and end['talk_actor'] is None;assert (end['coins'],end['slots'],end['stock'])==(model['coins_after'],expected_slots,expected_stock);rep['ok']=True
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc()
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','model','rom_sha256')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
