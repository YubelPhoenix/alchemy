#!/usr/bin/env python3
"""Read-only native sound-player activity, not an audio recording or subjective audition."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('day','night','far','control','interior'),required=True);p.add_argument('--walk',action='store_true');p.add_argument('--boundary',choices=('inside','outside'),help='At 72px south of the fountain, expected native sound eligibility');a=p.parse_args();
 if a.boundary and (a.case not in ('day','night') or a.walk):p.error('boundary requires stationary day/night case')
 a.out.mkdir(parents=True,exist_ok=False)
 target=a.case in ('day','night');initial=90000 if a.case=='night' else 30000
 scene='SceneId_NorthroadCaerVarethIn03' if a.case=='interior' else 'SceneId_NorthroadCaerVareth'
 start=[280,328] if a.case=='far' else [416,120] if a.case!='interior' else [120,120]
 if a.boundary:start=[416,144];target=a.boundary=='inside'
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'capital-soundscape-'+a.case,'start':{'mode':'diagnostic','scene':scene,'entrance':1,'xz':start,'flags':['0x96f','0x89f']},'steps':[]}
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def observe(label):
  # The ROM's actual native player table gives the eight player work addresses.
  raw=r.g.read(r.sym['gMPlayTable'],8*12);last=struct.unpack('<8H',r.g.read(r.sym['gMusicPlayerLastSong'],16));players=[]
  for i in range(8):
   addr=struct.unpack_from('<I',raw,i*12)[0];data=r.g.read(addr,16);header,status=struct.unpack_from('<II',data);ticks=struct.unpack_from('<I',data,12)[0];players.append(dict(header=header,status=status&65535,ticks=ticks,last=last[i]))
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),counter=ptr(r.sym['gFrameCount']),bgm=r.g.read(r.sym['gCurrentBgm'],1)[0],players=players,drip=[i for i,b in enumerate(players) if i>=4 and b['last']==106 and b['status']]);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');snap=r.snap();r.shot('before');assert snap['scene']==r.scene_id(scene)
  if a.boundary:assert abs(snap['x']-416)<1 and abs(snap['z']-144)<1,snap
  rep['boundary_expectation']=a.boundary
  for i in range(1,601):
   r.s.run(1);row=observe('hold-%03d'%i)
   if i%120==0 or row['drip'] and not rows[-2]['drip']:r.shot(row['label'])
  held=rows[:];end=held[-1];starts=[(q,prev) for prev,q in zip(held,held[1:]) if q['drip'] and not prev['drip']];stops=[q for prev,q in zip(held,held[1:]) if prev['drip'] and not q['drip']];positive=sum(bool(q['drip']) for q in held)
  rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['clock'],end['clock']),drip_starts=[dict(frame=q['frame'],counter=q['counter'],player=q['drip']) for q,prev in starts],drip_stops=[q['frame'] for q in stops],positive_samples=positive,bgm_ids=sorted({q['bgm'] for q in held}),bgm_headers=sorted({q['players'][1]['header'] for q in held}),start_previous_non_bgm_idle=all(all(not b['status'] for i,b in enumerate(prev['players']) if i!=1) for q,prev in starts))
  assert rep['held_engine_frames']==600 and rep['held_clock_ticks']==600,rep
  assert len(rep['bgm_ids'])==len(rep['bgm_headers'])==1 and all(q['players'][1]['status'] for q in held)
  if target:
   assert len(starts)>=2 and len(stops)>=1 and positive and rep['start_previous_non_bgm_idle'],rep
   assert all(q['drip']==[7] for q in held if q['drip']);assert all((q['counter']-1)%256==0 or q['counter']%256==0 or (q['counter']-2)%256==0 for q,prev in starts),rep
   assert all(256<=q['frame']-p['frame'] for (p,_),(q,_) in zip(starts,starts[1:])),rep
  else:assert not positive,rep
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106)
  for i in range(1,301):r.s.run(1);observe('menu-%03d'%i)
  paused=rows[-1];menu_rows=rows[len(held):];r.shot('menu');rep['menu_clock_ticks']=elapsed(menu['clock'],paused['clock']);rep['menu_drip_samples']=sum(bool(q['drip']) for q in menu_rows);assert rep['menu_clock_ticks']==0 and rep['menu_drip_samples']==0
  r.s.press('B',wait=1.5);assert not r.flag(0x106)
  if a.walk:
   assert a.case=='day'
   for name,z,expect in [('walk-away',208,False),('walk-return',120,True)]:
    reached=r.walk(416,z,tol=4,budget=180);assert reached['scene']==r.scene_id(scene) and abs(reached['x']-416)<=4 and abs(reached['z']-z)<=4,reached
    r.s.run(30);first=observe(name+'-start');r.shot(name);subset=[]
    for i in range(1,601):
     r.s.run(1);subset.append(observe(name+'-%03d'%i))
    last=subset[-1];assert last['engine']-first['engine']==elapsed(first['clock'],last['clock'])==600
    active=sum(bool(q['drip']) for q in subset);assert bool(active)==expect,(name,active)
    rep.setdefault('walk',{})[name]=dict(x=reached['x'],z=reached['z'],active_samples=active,engine_frames=600,clock_ticks=600)
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','held_engine_frames','held_clock_ticks','drip_starts','drip_stops','positive_samples','bgm_ids','bgm_headers','start_previous_non_bgm_idle','menu_clock_ticks','menu_drip_samples')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
