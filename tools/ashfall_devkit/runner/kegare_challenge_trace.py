"""Read-only native diagnostic trace of campaign Kegare, no live state writes."""
import argparse,json,struct,hashlib
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out):
    sc=json.loads((HERE/'scenarios/pass457-kegare-challenge-accept.json').read_text());sc['name']='Kegare campaign seal follow-through, defended native diagnostic'
    r=Run(sc,rom,elf,'.',out,base,'headless');r.s=None;r.rep.update(status='running',actions=[],guard_rounds=[],trace_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest());r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=394 or [x['enemy_id'] for x in b['enemies']]!=[178]:raise Fail('not campaign Kegare')
        start=r.s.frames;last=None;sealed_attack=None
        # 0x13d is Unit.psySeal, immediately after sleep and before regenerate.
        for i in range(1600):
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:
                raise Fail('battle closed before seal follow-through observed')
            if menu_actor(r)==-1 and len(r.rep['guard_rounds'])<4:
                r.rep['guard_rounds'].append(guard_round(r,len(r.rep['guard_rounds'])+1,[u['unit'] for u in b['party'] if u['hp']>0]));r.write_report()
            r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:continue
            w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)]);seal=r.g.read(r.sym['gSaveBlock']+0x2c0+3*0x14c+0x13d,1)[0];sig=(u,a,tuple(targets),b['playback_phase'],seal)
            if u==128 and a and sig!=last:
                rec=dict(frame=r.s.frames-start,ability=a,targets=targets,phase=b['playback_phase'],mia_seal=seal,party=b['party']);r.rep['actions'].append(rec)
                if a in (1,121,126):rec['shot']=r.shot(f'kegare-{rec["frame"]}-{a}-seal-{seal}')
                if a==1 and seal and targets==[3]:sealed_attack=rec;break
            last=sig
            if i%60==0:r.write_report()
        r.rep['observed_sealed_attack']=sealed_attack
        if not sealed_attack:raise Fail('no live sealed-Mia direct Attack observed within bounded sample')
        if not any(x['ability']==121 and 3 in x['targets'] for x in r.rep['actions']):raise Fail('Bind targeting not observed in trace')
        r.rep.update(ok=True,status='passed')
    except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out);print(json.dumps({k:r.get(k) for k in ('status','error','observed_sealed_attack')}));raise SystemExit(0 if r['ok'] else 1)
