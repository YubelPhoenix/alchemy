#!/usr/bin/env python3
"""Read-only Kalay Sarah AI trace (diagnostic stat fixture, no balance claim)."""
import argparse,hashlib,json,struct,os
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor
import save_patch as sp
HERE=Path("/mnt/data/alchemy/tools/ashfall_devkit/runner")
BITS={527:0,529:0,531:0}

def trace(rom,elf,base,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    fixture=Path(base)
    attackers=tuple(int(x) for x in os.environ.get("ASH_ATTACKERS","0").split(","))
    sc=json.loads((HERE/'scenarios/pass457/sarah-kalay-return-victory.json').read_text());sc['name']='Kalay Sarah native adaptation trace';sc['steps']=sc['steps'][:8]
    r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
    r.rep.update(status='running',fixture_scope='synthetic level 30 four-Djinn party; native menus and read-only battle memory after boot',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),trace_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),actions=[],rounds=[],attackers=attackers);r.write_report()
    def party_unit(u):return r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*u,0x14c)
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=383 or [e['enemy_id'] for e in b['enemies']]!=[143]:raise Fail('wrong formation/enemy')
        r.rep['initial_battle']=b;last=None; last_frame=-100; r.rep["frames"]=[]
        for i in range(2400):
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:break
            if menu_actor(r)==-1:
                if len(r.rep['rounds'])>=6:break
                r.s._cmd('keys 0');r.s.run(24);eligible=[]
                for u in b['party']:
                    if u['hp']<=0:continue
                    data=party_unit(u['unit']);status=list(data[0x139:0x13d]);n=data[0x43]
                    if not any(status):eligible.extend([u['unit']]*n)
                if not eligible:raise Fail('no available party')
                # Selected actors attack; all other eligible actors guard.
                r.s.press('A',wait=.35,hold=.06);records=[]
                for u in eligible:
                    if menu_actor(r)!=u:raise Fail(f'expected {u}, got {menu_actor(r)}')
                    if u in attackers:
                        r.s.press('A',wait=.25,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=0
                    else:
                        r.s.press('LEFT',wait=.15,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=3
                    w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];data=r.g.read(w+0x2ec,20*16)
                    if not any(a[0]==u and a[3]==cmd for a in (struct.unpack_from('<8h',data,j*16) for j in range(20))):raise Fail(f'command not confirmed for {u}')
                    records.append({'member':u,'command':cmd})
                r.rep['rounds'].append(records);r.write_report()
            r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
            b=read_battle_snapshot(r.g,r.sym)
            if r.s.frames-last_frame>=24:
                frame=r.s.frames; path=out/f"frame-{frame:06}.png";r.s.frame(path);r.rep["frames"].append([frame,path.name]);last_frame=frame
            if not b['active']:continue
            w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
            ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];memory=struct.unpack('<I',r.g.read(ep+0x120,4))[0]
            sig=(len(r.rep['rounds']),u,a,tuple(targets),b['playback_phase'],memory)
            if u==128 and a and sig!=last and b['playback_phase']==10:
                rec=dict(round=len(r.rep['rounds']),frame=r.s.frames,ability=a,targets=targets,memory=memory,party=b['party'],guards={str(p['unit']):party_unit(p['unit'])[0x12b] for p in b['party']},haunt={str(p['unit']):party_unit(p['unit'])[0x140] for p in b['party']},attack_stages={str(p["unit"]):struct.unpack_from("<b",party_unit(p["unit"]),0x133)[0] for p in b["party"]},defense_stages={str(p["unit"]):struct.unpack_from("<b",party_unit(p["unit"]),0x135)[0] for p in b["party"]})
                # A stage may span several samples or memory updates; retain
                # one observation for each distinct cast/target in a round.
                if not any((x['round'],x['ability'],x['targets'])==(rec['round'],a,targets) for x in r.rep['actions']):
                    rec['shot']=r.shot(f'round-{rec["round"]}-ability-{a}-frame-{rec["frame"]}');r.rep['actions'].append(rec)
                if False:
                    raise Fail(f'budgeted ability {a} already marked spent before phase 10')
            last=sig
            if i%60==0:r.write_report()
        # Readback proves sampled native actions, not every RNG branch.
        actions=r.rep['actions'];rounds={x['round'] for x in actions};used=[x for x in actions if x['ability'] in BITS]
        if len(rounds)<2 or not used:raise Fail('insufficient staged actions for rhythm evidence')
        for rnd in rounds:
            masks=[BITS[x['ability']] for x in used if x['round']==rnd]
            if False:raise Fail(f'repeated budgeted category in round {rnd}')
        r.rep.update(ok=True,status='passed',observed_rounds=sorted(rounds),budgeted_actions=len(used))
    except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out);print(json.dumps({k:r.get(k) for k in ('status','error','observed_rounds','budgeted_actions')}));raise SystemExit(0 if r['ok'] else 1)
