#!/usr/bin/env python3
"""Read-only Suhalla Ash Jenna AI trace (diagnostic stat fixture, no balance claim)."""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor
import save_patch as sp
HERE=Path(__file__).resolve().parent
BITS={226:0x20,223:0x40,52:0x10,50:0x10,53:0x10,422:0x10}

def trace(rom,elf,base,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
    for i in range(4):
        u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
        # Diagnostic only: sufficient HP/defense to watch several rounds.
        for off,val in ((0x1a,700),(0x3e,700),(0x10,1500),(0x34,1500),(0x14,0x4000),(0x38,1500)):
            struct.pack_into('<H',buf,u+off,val)
    sav.store(0,buf);fixture=out/'rhythm-fixture.sav';fixture.write_bytes(sav.d)
    sc=json.loads((HERE/'scenarios/pass457/ash-gate-testimony-earned.json').read_text());sc['name']='Suhalla Ash Jenna native rhythm trace'
    r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
    r.rep.update(status='running',fixture_scope='diagnostic copied four-member save: HP 1500/defense 700, not representative balance; native menus and read-only battle memory after boot',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),trace_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),actions=[],rounds=[]);r.write_report()
    def party_unit(u):return r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*u,0x14c)
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=387 or [e['enemy_id'] for e in b['enemies']]!=[8]:raise Fail('wrong formation/enemy')
        r.rep['initial_battle']=b;last=None
        for i in range(2400):
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:raise Fail('battle closed before rhythm check')
            if menu_actor(r)==-1:
                if len(r.rep['rounds'])>=5:break
                r.s._cmd('keys 0');r.s.run(24);eligible=[]
                for u in b['party']:
                    if u['hp']<=0:continue
                    data=party_unit(u['unit']);status=list(data[0x139:0x13d]);n=data[0x43]
                    if not any(status):eligible.extend([u['unit']]*n)
                if not eligible:raise Fail('no available party')
                # Guard three members, let Mia attack normally. This leaves an
                # unguarded candidate without modifying the live action queue.
                r.s.press('A',wait=.35,hold=.06);records=[]
                for u in eligible:
                    if menu_actor(r)!=u:raise Fail(f'expected {u}, got {menu_actor(r)}')
                    if u==3:
                        r.s.press('A',wait=.25,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=0
                    else:
                        r.s.press('LEFT',wait=.15,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=3
                    w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];data=r.g.read(w+0x2ec,20*16)
                    if not any(a[0]==u and a[3]==cmd for a in (struct.unpack_from('<8h',data,j*16) for j in range(20))):raise Fail(f'command not confirmed for {u}')
                    records.append({'member':u,'command':cmd})
                r.rep['rounds'].append(records);r.write_report()
            r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:continue
            w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
            ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];memory=struct.unpack('<I',r.g.read(ep+0x120,4))[0]
            sig=(len(r.rep['rounds']),u,a,tuple(targets),b['playback_phase'],memory)
            if u==128 and a and sig!=last and b['playback_phase']==10:
                rec=dict(round=len(r.rep['rounds']),frame=r.s.frames,ability=a,targets=targets,memory=memory,party=b['party'],guards={str(p['unit']):party_unit(p['unit'])[0x12b] for p in b['party']},haunt={str(p['unit']):party_unit(p['unit'])[0x140] for p in b['party']})
                # A stage may span several samples or memory updates; retain
                # one observation for each distinct cast/target in a round.
                if not any((x['round'],x['ability'],x['targets'])==(rec['round'],a,targets) for x in r.rep['actions']):
                    rec['shot']=r.shot(f'round-{rec["round"]}-ability-{a}-frame-{rec["frame"]}');r.rep['actions'].append(rec)
                if a in BITS and memory&BITS[a]:
                    raise Fail(f'budgeted ability {a} already marked spent before phase 10')
            last=sig
            if i%60==0:r.write_report()
        # Readback proves sampled native actions, not every RNG branch.
        actions=r.rep['actions'];rounds={x['round'] for x in actions};used=[x for x in actions if x['ability'] in BITS]
        if len(rounds)<3 or not used:raise Fail('insufficient staged actions for rhythm evidence')
        for rnd in rounds:
            masks=[BITS[x['ability']] for x in used if x['round']==rnd]
            if len(masks)!=len(set(masks)):raise Fail(f'repeated budgeted category in round {rnd}')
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
