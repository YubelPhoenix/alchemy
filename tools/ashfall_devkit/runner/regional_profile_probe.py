#!/usr/bin/env python3
"""Read exact native 20-slot task table across regional entries and reciprocal transfers."""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run,nm
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','control-rom','control-elf','capital-overlay','observatory-overlay','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 syms={**nm(a.capital_overlay),**nm(a.observatory_overlay)}
 callbacks={s.removeprefix('Atmosphere_Run_'):v for s,v in syms.items() if s.startswith('Atmosphere_Run_')}
 assert set(callbacks)=={'NorthroadCaerVareth','ObservatoryExterior','ObservatoryHall','ObservatorySummit'},callbacks
 results={}
 for version,rom,elf in [('control',a.control_rom,a.control_elf),('candidate',a.rom,a.elf)]:
  for case in ('capital','hall','exterior','summit'):
   folder=a.out/(version+'-'+case);folder.mkdir();root=Path(__file__).parent/'scenarios'
   if case=='hall':sc=json.loads((root/'pass459/round208/aligned.json').read_text())
   elif case=='summit':sc=json.loads((root/'pass459/round174-observatory-summit-record.json').read_text())
   else:sc={'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth' if case=='capital' else 'SceneId_ObservatoryExterior','entrance':1,'xz':[520,392] if case=='capital' else [296,520],'flags':['0x96f','0x89f'] if case=='capital' else []}}
   sc['name']=version+'-regional-'+case;sc['steps']=[]
   sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|(90000 if case=='capital' else 30000));sav.store(0,buf);seed=folder/'seed.sav';seed.write_bytes(sav.d)
   r=Run(sc,rom,elf,'.',folder,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
   def observe(label,scene,expected):
    st=r.snap();assert st['scene']==r.scene_id('SceneId_'+scene),st
    tasks=[dict(callback=c,priority=pr,flags=f) for c,pr,f,_ in struct.iter_unpack('<IHBB',r.g.read(r.sym['gTasks'],20*8)) if c]
    ids=[k for k,v in callbacks.items() if any((t['callback']|1)==(v|1) for t in tasks)]
    row=dict(label=label,scene=scene,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),clock=phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little')),tasks=tasks,occupied=len(tasks),free=20-len(tasks),regional_callbacks=ids,x=st['x'],z=st['z']);rows.append(row);r.shot(label)
    if version=='candidate':
     assert ids==expected,(scene,ids,expected,tasks)
     if expected:assert sum((t['callback']|1)==(callbacks[expected[0]]|1) and t['priority']==0xc80 for t in tasks)==1
    return row
   def walk(x,z,budget=180):
    st=r.walk(x,z,tol=4,budget=budget);assert abs(st['x']-x)<=4 and abs(st['z']-z)<=4,st
   try:
    r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
    scene=sc['start']['scene'].removeprefix('SceneId_');before=observe('before',scene,[scene]);r.s.run(600);held=observe('held',scene,[scene]);assert held['engine']-before['engine']==elapsed(before['clock'],held['clock'])==600
    if case=='capital':
     for tx,tz in ((520,328),(472,328)):walk(tx,tz)
     r.s.press('UP',hold=.45,wait=1.5);r.s.run(60);inside=observe('interior','NorthroadCaerVarethIn03',[]);r.s.run(600);inside2=observe('interior-held','NorthroadCaerVarethIn03',[]);assert inside2['engine']-inside['engine']==elapsed(inside['clock'],inside2['clock'])==600
     r.s.press('DOWN',hold=.45,wait=1.5);r.s.run(60);observe('returned',scene,[scene])
    if case=='hall':
     walk(440,280);walk(280,280);walk(280,72)
     r.step(0,{'until':{'scene':'SceneId_ObservatoryAscent','flags':{'0xcea':1}},'press':'UP','hold':0.32,'wait':0.5,'max':20});r.s.run(60);inside=observe('ascent','ObservatoryAscent',[]);r.s.run(600);inside2=observe('ascent-held','ObservatoryAscent',[]);assert inside2['engine']-inside['engine']==elapsed(inside['clock'],inside2['clock'])==600
     st=r.walk(168,296,tol=5,budget=80);assert st['scene']==r.scene_id('SceneId_ObservatoryAscent'),st
     r.step(1,{'until':{'scene':'SceneId_ObservatoryHall','flags':{'0xcea':1}},'press':'DOWN','hold':0.32,'wait':0.5,'max':20});r.s.run(60);observe('returned',scene,[scene])
    rep['ok']=True
   except Exception as e:
    import traceback;traceback.print_exc();rep['error']=repr(e)
   finally:
    if r.s:r.s.stop()
    rep['status']='passed' if rep['ok'] else 'failed';rep['observations']=rows;r.write_report()
   results[version+'-'+case]={'ok':rep['ok'],'error':rep.get('error'),'rows':[{k:q[k] for k in ('label','scene','occupied','free','regional_callbacks','engine','clock')} for q in rows]}
   print(version,case,results[version+'-'+case],flush=True)
 # Both positive and negative controls must independently succeed before comparing.
 checks={}
 for case,expected in [('capital',7),('hall',1),('exterior',0),('summit',0)]:
  c=results['candidate-'+case];b=results['control-'+case]
  if c['ok'] and b['ok']:
   deltas=[x['free']-y['free'] for x,y in zip(c['rows'],b['rows'])]
   checks[case]={'free_slot_deltas':deltas,'pass':deltas==([expected,expected,0,0,expected] if case in ('capital','hall') else [0,0])}
  else:checks[case]={'pass':False}
 report={'callbacks':callbacks,'overlay_sha256':{k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in [('capital',a.capital_overlay),('observatory',a.observatory_overlay)]},'runs':results,'checks':checks,'ok':all(x['pass'] for x in checks.values())}
 (a.out/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(checks,indent=2));return 0 if report['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
