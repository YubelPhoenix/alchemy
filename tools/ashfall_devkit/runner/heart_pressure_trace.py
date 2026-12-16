#!/usr/bin/env python3
"""Read-only battle trace after a separately prepared diagnostic fixture.

Boosted defense isolates the targeting/cycle rule from deaths. No balance
claim. All inputs after boot are controller inputs; no RAM writes.
"""
import argparse,json,struct,hashlib
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
import save_patch as sp
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out,wounded):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
    for i in range(4):
        u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
        struct.pack_into('<H',buf,u+0x1a,700) # baseDefense
        struct.pack_into('<h',buf,u+0x3e,700) # cached defense (recalculated at battle entry)
        hpmax=1500
        struct.pack_into('<h',buf,u+0x10,hpmax) # baseHp
        struct.pack_into('<h',buf,u+0x34,hpmax) # cached hpMax
        gauge=0x1300 if i==0 and wounded else 0x4000
        struct.pack_into('<h',buf,u+0x14,gauge)
        struct.pack_into('<h',buf,u+0x38,hpmax*gauge//0x4000)
    sav.store(0,buf);fixture=out/'pressure-fixture.sav';fixture.write_bytes(sav.d)
    sc=json.loads((HERE/'scenarios/pass392/heart-suhalla-entry.json').read_text());sc['name']='Heart critical HP response '+('wounded' if wounded else 'healthy')
    sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
    r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
    r.rep.update(status='running',fixture_scope='diagnostic copied fixture, base HP 1500 and base defense 700, full HP except wounded Isaac at 0x1300 gauge; no balance claim',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),actions=[],guard_rounds=[]);r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=393 or [x['enemy_id'] for x in b['enemies']]!=[177]:raise Fail('not campaign Heart')
        r.rep['initial_battle']=b;last=None;start=r.s.frames
        for i in range(2200):
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:raise Fail('battle closed before pressure check')
            if menu_actor(r)==-1 and len(r.rep['guard_rounds'])<5:
                r.rep['guard_rounds'].append(guard_round(r,len(r.rep['guard_rounds'])+1,[u['unit'] for u in b['party'] if u['hp']>0]));r.write_report()
            r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:continue
            work=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(work+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
            ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];nextslot=(struct.unpack('<I',r.g.read(ep+0x120,4))[0]>>1)&7
            isaac=next(x for x in b['party'] if x['unit']==0);sig=(u,a,tuple(targets),nextslot)
            if u==128 and a and sig!=last:
                rec=dict(frame=r.s.frames-start,ability=a,targets=targets,nextslot=nextslot,isaac_hp=isaac['hp'],isaac_max=isaac['hp_max']);r.rep['actions'].append(rec)
                rec['shot']=r.shot(f'heart-{rec["frame"]}-ability-{a}-next-{nextslot}')
                if nextslot in (6,0) and ((wounded and 0<isaac['hp']*3<=isaac['hp_max'] and a==1 and targets==[0]) or (not wounded and isaac['hp']*3>isaac['hp_max'] and a==429)):
                    # Reject transient action/target values while a new turn is being staged.
                    r.s.run(18)
                    t2=r.g.read(work+0x654,0x64)
                    if (t2[0],struct.unpack_from('<I',t2,0x4c)[0],list(t2[2:2+min(t2[1],7)]))!=(u,a,targets):
                        last=sig;continue
                    r.rep['observed']=rec;break
            last=sig
            if i%60==0:r.write_report()
        if 'observed' not in r.rep:raise Fail('expected late slot behavior not observed')
        r.rep.update(ok=True,status='passed')
    except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    p.add_argument('--wounded',action='store_true');a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out,a.wounded);print(json.dumps({k:r.get(k) for k in ('status','error','observed','actions')}));raise SystemExit(0 if r['ok'] else 1)
