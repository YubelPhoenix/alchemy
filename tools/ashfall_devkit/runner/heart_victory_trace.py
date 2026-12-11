#!/usr/bin/env python3
"""Native Heart victory/aftermath/music return on a strengthened QA fixture."""
import argparse,json,struct,hashlib
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
import save_patch as sp
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
    for i in range(4):
        u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
        for off,value in [(0x10,1500),(0x14,0x4000),(0x18,700),(0x1a,700),(0x34,1500),(0x38,1500),(0x3c,700),(0x3e,700)]:struct.pack_into('<H',buf,u+off,value)
    sav.store(0,buf);fixture=out/'victory-fixture.sav';fixture.write_bytes(sav.d)
    sc=json.loads((HERE/'scenarios/pass392/heart-suhalla-entry.json').read_text());sc['name']='Heart victory and aftermath, strengthened fixture'
    sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
    r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None;r.rep.update(status='running',fixture_scope='diagnostic copied fixture: base HP 1500, attack/defense 700, not representative balance',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest());r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=393 or [x['enemy_id'] for x in b['enemies']]!=[177]:raise Fail('wrong formation')
        r.rep['initial_battle']=b;r.shot('battle-entry')
        want={'scene':'SceneId_SuhallaDesertSouth','entrance':5,'sequence_result':1,'flags':{'0xa00':0,'0xa01':1,'0xa0e':1}}
        # Ordinary attack/advance key pulses. Stop immediately at the exact
        # scene, result and completed aftermath flag, not at a stale result.
        for i in range(1800):
            r.s.press('A',wait=.2,hold=.06)
            if i%4==0:
                state=r.observe(want);bad=r.check(want,state)
                if i%40==0:r.rep['progress']=dict(presses=i,state=state,unmet=bad);r.write_report()
                if not bad:break
                if state['scene']==r.scene_id('SceneId_SuhallaDesertSouth') and state['sequence_result']==1 and state['flags']['0xa00']==1 and 'aftermath' not in r.rep:r.rep['aftermath']=r.shot('aftermath')
        else:raise Fail('victory aftermath did not complete')
        r.s.run(120);r.rep['return']=r.observe(want);r.rep['return_music']={'song':r.g.read(r.sym['gCurrentBgm'],1)[0],'pcm':r.g.read(r.sym['gSoundInfo']+6,1)[0]}
        if r.rep['return_music']['song']==13 or r.rep['return_music']['pcm']!=8:raise Fail('custom BGM/PCM did not return to stock')
        r.shot('field-return');r.step(100,{'native_save':{'flags':['0xa00','0xa01','0xa0e']}});r.step(101,{'reload':True});r.step(102,{'expect':{'scene':'SceneId_SuhallaDesertSouth','flags':{'0xa00':0,'0xa01':1,'0xa0e':1}}});r.shot('after-continue');r.rep.update(ok=True,status='passed')
    except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out);print(json.dumps({k:r.get(k) for k in ('status','error','progress','return','return_music')}));raise SystemExit(0 if r['ok'] else 1)
