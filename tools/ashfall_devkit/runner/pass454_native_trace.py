#!/usr/bin/env python3
"""Read-only native diagnostic: Heart battle outcome or Maze encounter recovery.
Ordinary controller presses after diagnostic boot; never patches a live battle.
Preserves encountered battle and prior collision assertion failure independently.
"""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor
HERE=Path(__file__).resolve().parent

def music(r):
    g=r.g;g.halt()
    try:
        h,status,tracks,_,_,_,ticks=struct.unpack('<IIBBBBI',g.read(r.sym['gMPlayInfo_BGM'],16))
        return dict(song=g.read(r.sym['gCurrentBgm'],1)[0],header=hex(h),status=hex(status),ticks=ticks,tracks=tracks)
    finally:g.resume()

def play(r,case):
    b=read_battle_snapshot(r.g,r.sym)
    if not b['active']:raise Fail('expected initialized native battle')
    r.rep['initial_battle']=b;r.rep['battle_music']=music(r);r.shot('battle-start')
    if case=='heart' and (b['formation']!=393 or [e['enemy_id'] for e in b['enemies']]!=[177]):raise Fail('not campaign Heart')
    if case=='maze' and b['formation'] not in (334,333,339,331,342,343,337,323):raise Fail('not Rift random encounter')
    r.rep['actions']=[];r.rep['battle_samples']=[];last=None;start=r.s.frames;flee_tries=0
    for _ in range(1600):
        b=read_battle_snapshot(r.g,r.sym)
        if not b['active'] and b.get('scene')!=510:
            r.s._cmd('keys 0');r.s.run(120)
            r.rep['battle_return']=r.snap([0xa00,0xa01]);r.rep['return_music']=music(r);r.shot('battle-return');r.write_report();return
        if b['active']:
            w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0]
            turn=r.g.read(w+0x654,0x64);u=turn[0];a=struct.unpack_from('<I',turn,0x4c)[0]
            sig=(u,a,b['playback_phase'],tuple(turn[2:2+min(turn[1],7)]))
            if sig!=last and u==128 and a:
                rec=dict(frame=r.s.frames-start,unit=u,ability=a,phase=b['playback_phase'],targets=list(sig[3]),party=b['party'],enemies=b['enemies'])
                rec['shot']=r.shot('enemy-%05d-%x'%(rec['frame'],a));r.rep['actions'].append(rec)
            last=sig
            if len(r.rep['battle_samples'])<100 and _%12==0:r.rep['battle_samples'].append(dict(frame=r.s.frames-start,**b))
            if case=='maze' and menu_actor(r)==-1 and flee_tries<6:
                r.s.press('RIGHT',wait=.2,hold=.1);r.s.press('A',wait=.6,hold=.1);flee_tries+=1;r.rep['flee_attempts']=flee_tries;r.shot('run-attempt-%d'%flee_tries)
                continue
        # Ordinary A presses, alternating down/up to advance menus/messages.
        r.s._cmd('keys '+str(1 if _%3==0 else 0));r.s.run(12)
        if _%60==0:r.write_report()
    raise Fail('bounded battle did not return to field')

def trace(case,rom,elf,base,out):
    src=HERE/'scenarios'/('pass392/heart-suhalla-entry.json' if case=='heart' else 'pass450/maze-circuits-bypass.json')
    sc=json.loads(src.read_text());sc['name']='pass454-'+case+'-battle-return'
    if case=='heart':sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
    r=Run(sc,rom,elf,'.',out,base,'headless');r.s=None;r.rep['status']='running';r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        g=r.g;g.halt()
        try: restart=struct.unpack('<hh',g.read(r.sym['gSaveBlock']+452,4))
        finally:g.resume()
        r.rep['restart']=list(restart)
        if case=='maze':
            for i,s in enumerate(sc['steps'][:18]):r.step(i,s)
            # Preserve strict original failure in original scenario and separate evidence.
            # This diagnostic intentionally expects a battle interrupt on this exact route.
            step=dict(sc['steps'][18],expect_scene=510);r.step(18,step)
            r.s.run(180)
        else:
            for i,s in enumerate(sc['steps']):r.step(i,s)
        play(r,case);st=r.rep['battle_return'];suh=r.scene_id('SceneId_SuhallaDesertSouth')
        if case=='heart':
            if st['scene']==suh and st['entrance']==5 and st['sequence_result']==1:
                for n in range(36):
                    if r.flag(0xa01)==1 and r.flag(0xa00)==0:break
                    r.s.press('A',wait=.45,hold=.1)
                else:raise Fail('Heart aftermath flags not committed')
                r.rep['outcome']='victory';r.rep['aftermath']=r.snap([0xa00,0xa01]);r.shot('heart-aftermath')
            elif st['scene']==restart[0] and st['entrance']==restart[1] and st['sequence_result']==-1 and st['flags']['0xa01']==0 and st['flags']['0xa00']==0:r.rep['outcome']='defeat-at-restart'
            else:raise Fail(f'unverified Heart return: {st}')
        else:
            if st['scene']!=r.scene_id('SceneId_UmbralMaze') or st['sequence_result'] not in (999,len(r.rep['initial_battle']['enemies'])):raise Fail(f'not a verified Maze return: {st}')
            r.rep['outcome']='fled' if st['sequence_result']==999 else 'victory'
            for i,s in enumerate(sc['steps'][18:],18):r.step(i+100,s)
        r.rep.update(ok=True,status='passed')
    except Exception as exc:r.rep.update(ok=False,status='failed',error=repr(exc))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',choices=['heart','maze'])
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=trace(a.case,a.rom,a.elf,a.base_save,a.out);print(json.dumps({k:r.get(k) for k in ('status','outcome','error','battle_return','return_music')}));raise SystemExit(0 if r['ok'] else 1)
