#!/usr/bin/env python3
"""Seeded at-sea fixture; native input, land, walk, chart/save and reboard.
Not natural campaign acquisition. No memory writes after boot."""
import argparse
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
import struct

TRIAL,OWNED,EAST,BEACH=0xb13,0xb14,0xb15,0xb40
DATA=tuple(range(0xb48,0xb60))
DIRECTIONS=((1,0),(0,1),(-1,0),(0,-1))

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ('rom','elf','base-save','out'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--water',nargs=2,type=int,required=True);p.add_argument('--deny',action='store_true');a=p.parse_args()
 assert not a.out.exists();x,z=a.water
 flags=['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x9a7','0x9ba','0x109',hex(TRIAL),hex(OWNED)]
 r=Run({'name':f'Pass457 Varethia beach landing {x},{z}'+(' denied control' if a.deny else ''),'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':30,'xz':[x,z],'flags':flags,'clear':[hex(i) for i in [EAST,BEACH,*DATA]]}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
 r.rep['status']='running';r.rep['observations']=[];r.s=None
 def state(label):
  st=r.snap([TRIAL,OWNED,EAST,BEACH,*DATA]);st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];st['label']=label
  st['beach_data']=sum(r.flag(n)<<i for i,n in enumerate(DATA));
  # Read-only capacity diagnostics from the actual actor and sprite pools.
  for sym,size,off in (('gActors',0x70,0),('gSprites',0x38,0x20),('gSpriteAnims',0x18,4)):
   ptr=int.from_bytes(r.g.read(r.sym[sym],4),'little')
   if 0x02000000<=ptr<0x02040000:
    raw=r.g.read(ptr,size*64);st[sym+'_used']=sum(bool(int.from_bytes(raw[i*size+off:i*size+off+(4 if sym=='gActors' else 1)],'little')) for i in range(64))
  r.rep['observations'].append(st);r.s.shot(a.out/(label+'.png'));r.write_report();assert st['scene']==r.scene_id('SceneId_WorldMap'),st;return st
 def xy(st):return st['x'],st['z']
 def chart(label,wx,wz):
  r.s.press('R',2);r.s.shot(a.out/(label+'.png'))
  idx=struct.unpack('<H',r.g.read(r.sym['gMapGridCellBuffer'],2))[0];assert idx<128
  tile=(struct.unpack('<H',r.g.read(r.sym['gVramCacheEntries']+4*idx+2,2))[0]>>5)+4
  expected=struct.pack('<8I',0x00001000,0x0001f100,0x001ff100,0x01fff100,0x11111111,0x1ffffff1,0x01111110,0)
  assert r.g.read(0x06010000+tile*32,32)==expected
  entries=[struct.unpack_from('<HHH',r.g.read(0x07000000,1024),i) for i in range(0,1024,8)]
  hits=[(a1&511,a0&255) for a0,a1,a2 in entries if a2&1023==tile and (a0&0x300)!=0x200 and not(a0&0xc00)]
  want=[((18+wx*216//12288-4)&511,(2+wz*136//12288-4)&255)];assert hits==want,(hits,want)
  r.rep['chart_marker']={'actual':hits,'expected':want};r.s.press('B',2)
 try:
  r.make_save();sv=sp.Sav(r.save.read_bytes());b=sv.buffer(0);b[sp.SAVEBLOCK_OFF+0x1f2]=3;sv.store(0,b);r.save.write_bytes(sv.d);r.rep['evidence']['start']+='; initial sailing mode seeded; no in-session writes'
  r.start_session(r.save);r.boot();r.s.run(60)
  st=state('01-aboard');assert st['mode']==3 and xy(st)==(x,z),st
  r.s.press('A',.8);st=state('02-landing-result')
  if a.deny:
   assert st['mode']==3 and r.flag(BEACH)==0 and xy(st)==(x,z),st
  else:
   assert st['mode']==0 and r.flag(BEACH)==1 and r.flag(EAST)==0,st
   d=st['beach_data'];wx=7648+4*(d&511);wz=3296+4*((d>>9)&511);dx,dz=DIRECTIONS[(d>>18)&3];lx,lz=wx+24*dx,wz+24*dz
   assert (wx,wz)==(x,z) and xy(st)==(lx,lz),st
   chart('03-moored-chart',wx,wz)
   key=('RIGHT','DOWN','LEFT','UP')[(d>>18)&3]
   r.s.hold([key],8);r.s.run(1);before=state('04-before-save');assert (before['x']-lx)*dx+(before['z']-lz)*dz>2,before
   chart('04-inland-chart',wx,wz);before=state('04-inland')
   r.step(90,{'native_save':{'flags':[hex(TRIAL),hex(OWNED),hex(BEACH)]}})
   buf=sp.Sav(r.saved.read_bytes()).buffer(0);assert sum(sp.flag_get(buf,n)<<i for i,n in enumerate(DATA))==d
   r.step(91,{'reload':True});r.s.run(60);st=state('05-continued');assert st['mode']==0 and xy(st)==xy(before) and st['beach_data']==d,st
   chart('06-continued-chart',wx,wz)
   r.walk(lx,lz,tol=1,budget=60);st=state('06-returned-to-ship');assert max(abs(st['x']-lx),abs(st['z']-lz))<=2,st
   r.s.press('A',.8);st=state('07-reboarded');assert st['mode']==3 and xy(st)==(wx,wz),st
  r.rep['status']='passed';r.rep['ok']=True
 except Exception as e:
  r.rep['status']='failed';r.rep['error']=repr(e);print(repr(e),flush=True)
 finally:
  r.write_report()
  if r.s:r.s.stop()
 return int(not r.rep['ok'])
if __name__=='__main__':raise SystemExit(main())
