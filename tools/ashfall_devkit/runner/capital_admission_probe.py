#!/usr/bin/env python3
"""Read exact native pools and admission counters at ordinary field holds.
Seeded coordinates and clock only. No in-session RAM writes or artificial stress.
"""
import argparse,hashlib,itertools,json,struct
from pathlib import Path
from ashfall_runner import Run,nm
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

EFFECTS=(285,222,24,136)
CASES={'garden':([520,392],90000,(0,3)), 'chimney':([648,248],30000,(1,3)), 'fountain':([416,120],30000,(2,3))}

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','overlay','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=CASES,required=True);p.add_argument('--stress',action='store_true',help='Only for separately built allocator-pressure diagnostic ROM');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 coords,initial,expected=CASES[a.case];syms=nm(a.overlay)
 counters={k:syms['sCaerAdmission'+k] for k in ('Attempts','Deferrals')}
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'capital-admission-'+a.case,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':coords,'flags':['0x96f','0x89f']},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def ram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
 def sample(label,field=True):
  st=r.snap();row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'])
  row.update({k.lower():list(struct.unpack('<4H',r.g.read(v,8))) for k,v in counters.items()})
  if field:
   assert st['scene']==r.scene_id('SceneId_NorthroadCaerVareth')
   pools={};effects=[0]*4
   for sym,size,offset in [('gActors',0x70,0),('gSprites',0x38,0x20),('gSpriteAnims',0x18,4)]:
    address=ptr(r.sym[sym]);assert ram(address,64*size),(sym,hex(address));raw=r.g.read(address,64*size)
    width=4 if sym=='gActors' else 1
    pools[sym]=sum(not int.from_bytes(raw[i*size+offset:i*size+offset+width],'little') for i in range(64))
    if sym=='gActors':
     for i in range(64):
      b=raw[i*size:(i+1)*size]
      if not int.from_bytes(b[:4],'little'):continue
      sprite=struct.unpack_from('<I',b,0x50)[0]
      if not ram(sprite,0x38):continue
      anim=ptr(sprite+0x28)
      if not ram(anim,0x18):continue
      ident=int.from_bytes(r.g.read(anim,2),'little')
      if ident in EFFECTS:effects[EFFECTS.index(ident)]+=1
   owners=r.g.read(r.sym['gVramCacheBlockOwners'],512)
   entries=list(struct.iter_unpack('<HH',r.g.read(r.sym['gVramCacheEntries'],384)))
   row.update(free_actors=pools['gActors'],free_sprites=pools['gSprites'],free_animations=pools['gSpriteAnims'],free_entries=sum(off==0xffff for size,off in entries),free_blocks=owners.count(255),longest_free_run=max((len(list(g)) for k,g in itertools.groupby(owners) if k==255),default=0),affine_matrix_counter=r.g.read(r.sym['gOamMatrixCount'],1)[0],effect_counts=effects)
  rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=sample('before');r.shot('before')
  for i in range(1,601):
   r.s.run(1);row=sample(f'hold-{i}')
   if i%60==0:r.shot(f'hold-{i}')
  after=rows[-1];assert after['engine']-before['engine']==elapsed(before['phase'],after['phase'])==600
  held=rows.copy();r.s.press('START',wait=1.5);assert r.flag(0x106);menu=sample('menu',False);r.s.run(120);paused=sample('menu-held',False)
  assert menu['attempts']==paused['attempts'] and menu['deferrals']==paused['deferrals'] and elapsed(menu['phase'],paused['phase'])==0
  r.s.press('B',wait=1.5);assert not r.flag(0x106);sample('resumed');r.shot('resumed')
  delta=lambda k:[(b-a)&65535 for a,b in zip(before[k],after[k])]
  attempts=delta('attempts');deferred=delta('deferrals');peak=[max(row['effect_counts'][i] for row in held) for i in range(4)]
  # Cat already exists after boot; expect live occupancy but not a second admission.
  assert attempts[expected[0]]>0 and peak[expected[0]]==1 and peak[3]==1,(attempts,peak)
  if a.stress:
   assert a.case=='garden' and deferred[0]>=3 and attempts[0]>deferred[0],(attempts,deferred)
   denied=[row for i,row in enumerate(held[1:],1) if row['deferrals'][0]!=held[i-1]['deferrals'][0]]
   assert denied and all(row['effect_counts'][0]==0 and 136<=row['free_blocks']<153 for row in denied),denied
   assert any(row['effect_counts'][0]==1 and row['free_blocks']>=153 for row in held if row['frame']>denied[-1]['frame']),'effect never recovered'
   assert peak[3]==1 and deferred[1:]==[0,0,0]
   rep['denied_samples']=[{k:row[k] for k in ('label','frame','free_blocks','free_entries','effect_counts')} for row in denied]
  else:assert all(x==0 for x in deferred),(attempts,deferred)
  keys=('free_actors','free_sprites','free_animations','free_entries','free_blocks','longest_free_run')
  minima={k:min(row[k] for row in held) for k in keys}
  assert minima['free_actors']>=10 and minima['free_sprites']>=10 and minima['free_animations']>=10 and minima['free_entries']>=8 and minima['free_blocks']>=136
  rep.update(ok=True,engine=600,clock=600,menu_clock=0,attempts=attempts,deferrals=deferred,effect_peak=peak,minimum_resources=minima,sampled_affine_matrix_counter_max=max(row['affine_matrix_counter'] for row in held),stress_diagnostic=a.stress,overlay_sha256=hashlib.sha256(a.overlay.read_bytes()).hexdigest())
 except Exception as e:
  import traceback;traceback.print_exc();rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('status','error','attempts','deferrals','effect_peak','minimum_resources','sampled_affine_matrix_counter_max','engine','clock','menu_clock')},indent=2));return int(not rep['ok'])
if __name__=='__main__':raise SystemExit(main())
