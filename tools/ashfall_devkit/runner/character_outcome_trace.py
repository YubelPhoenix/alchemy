#!/usr/bin/env python3
"""Bounded native character-outcome diagnostics; no live game-state writes.
Offline fixture strength is deliberately extreme, not balance evidence.
"""
import argparse, json, struct, hashlib
from pathlib import Path
from ashfall_runner import Run, Fail
from battle_readback import read_battle_snapshot
import save_patch as sp
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out,case):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
    win=case=='kegare-victory'
    hp,atk,defense=(1500,700,700) if win else (1,1,1)
    for i in range(4):
        u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
        for off,value in [(0x10,hp),(0x14,0x4000),(0x18,atk),(0x1a,defense),(0x34,hp),(0x38,hp),(0x3c,atk),(0x3e,defense)]:struct.pack_into('<H',buf,u+off,value)
    restart,entrance=struct.unpack_from('<hh',buf,sp.SAVEBLOCK_OFF+452)
    sav.store(0,buf);fixture=out/'outcome-fixture.sav';fixture.write_bytes(sav.d)
    scenario='pass457-kegare-challenge-accept.json' if win else 'pass392/heart-suhalla-entry.json'
    sc=json.loads((HERE/'scenarios'/scenario).read_text());sc['name']=case+' native diagnostic'
    sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
    r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
    r.rep.update(status='running',fixture_scope=f'offline diagnostic HP={hp}, attack={atk}, defense={defense}; not representative balance or natural arrival',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),restart_scene=restart,restart_entrance=entrance);r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if b['formation']!=(394 if win else 393) or [x['enemy_id'] for x in b['enemies']]!=[178 if win else 177]:raise Fail('wrong formation')
        r.rep['initial_battle']=b;r.shot('battle-entry')
        want={'scene':'SceneId_Lalivero','entrance':92,'sequence_result':1,'flags':{'0x8b7':1,'0x8e9':1,'0x8ea':0,'0xa0f':1},'dialogue':'closed'} if win else {'scene':restart,'flags':{'0xa01':0,'0xa0e':1},'dialogue':'closed'}
        # Stop battle inputs as soon as the return scene is entered. In
        # aftermath, advance only an actual message; do not open field menus.
        for i in range(1800):
            state=r.observe(want)
            if state['scene']==r.scene_id(want['scene']):
                if 'aftermath' not in r.rep:r.rep['aftermath']=r.shot('aftermath-entry')
                if r.flag(0x106):raise Fail('unexpected field menu during aftermath')
                bad=r.check(want,state)
                if not bad:break
                if r.dialogue_open():r.s.press('A',wait=.75,hold=.12)
                else:r.s.run(30)
            elif state['scene']==510:r.s.press('A',wait=.2,hold=.06)
            else:r.s.run(30)
            if i%40==0:
                r.rep['progress']=dict(presses=i,state=state,unmet=r.check(want,state));r.write_report()
                if state['scene']!=510:r.shot(f'field-progress-{i}')
        else:raise Fail('native outcome did not complete')
        r.s.run(120);r.rep['return']=r.observe(want);r.rep['return_music']={'song':r.g.read(r.sym['gCurrentBgm'],1)[0],'pcm':r.g.read(r.sym['gSoundInfo']+6,1)[0]}
        if r.rep['return_music']['song']==13 or r.rep['return_music']['pcm']!=8:raise Fail('custom BGM/PCM did not return to stock')
        r.shot('field-return')
        if win:
            if r.actor_xz(28)!=[-64,-64]:raise Fail('Kegare actor not removed after farewell')
            r.step(100,{'native_save':{'flags':['0x8b7','0x8e9','0x8ea','0xa0f']}});r.step(101,{'reload':True});r.step(102,{'expect':{'scene':'SceneId_Lalivero','flags':want['flags']}});r.shot('after-continue')
        else:
            if r.rep['return']['sequence_result']==1:raise Fail('defeat returned with a victory sequence result')
            if r.rep['return']['hp']<=0:raise Fail('restart did not revive party leader')
        r.rep.update(ok=True,status='passed')
    except Exception as e:
        r.rep.update(ok=False,status='failed',error=repr(e))
        if r.s:r.shot('failure-final')
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    p.add_argument('--case',choices=['kegare-victory','heart-defeat'],required=True);a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out,a.case);print(json.dumps({k:r.get(k) for k in ('status','error','progress','return','return_music')}));raise SystemExit(0 if r['ok'] else 1)
