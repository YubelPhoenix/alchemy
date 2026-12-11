#!/usr/bin/env python3
"""Read-only native Aja combat/animation and BGM trace on isolated fixtures.

Ordinary controller input after boot. Sampled captures are not exhaustive
sprite integrity, balance, or audible audio verification. Verify field return
by entrance, result and both flags, never by stale sequenceResult.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot

HERE=Path(__file__).resolve().parent
MOVES={1:'Attack',0xd2:'Terra Strike',0xe8:'Cyclone Slash',0xe1:'Barrage',0x1c8:'Brute Force',0x1d4:'Onslaught',0x1d7:'Swift Strike',0x1fb:'Stand Ready'}


def classify_return(state,scene):
    if state['scene']!=scene:return None
    f=state['flags']
    if state['entrance']==9 and state['sequence_result']==1 and f.get('0xa11')==1 and f.get('0xa4d')==0:return 'victory'
    if state['entrance']==1 and state['sequence_result']==-1 and f.get('0xa11')==0 and f.get('0xa4d')==0:return 'defeat'
    return None


def read_music(g,sym):
    header,status,tracks,_,_,_,ticks=struct.unpack('<IIBBBBI',g.read(sym['gMPlayInfo_BGM'],16))
    # gMusicPlayerLastSong tracks SFX only; the engine's BGM ID is gCurrentBgm.
    song=g.read(sym['gCurrentBgm'],1)[0]
    volume=struct.unpack('<H',g.read(sym['gBgmVolume'],2))[0]
    return dict(song=song,header=hex(header),expected_header=hex(sym['mus_aja_battle']),status=hex(status),allocated_tracks=tracks,ticks=ticks,volume=volume,playing_aja=song==15 and header==sym['mus_aja_battle'] and bool(status&0xffff) and not bool(status&0x80000000))


def music_loop(r, frames=8000):
    """Keep the battle at its opening message; observe all eight actual cursors.

    This checks looping of the native sequencer, not audio waveform continuity.
    Track start/end bounds are the linked ROM's song labels, not guessed data.
    """
    starts=[r.sym[f'aja_majesty_track_{i}'] for i in range(1,9)]
    ends=starts[1:]+[r.sym['mus_aja_battle']]
    result=dict(samples=[],wraps=[[] for _ in starts],initial_frame=r.s.frames)
    last=None
    r.s._cmd('keys 0')
    for _ in range((frames+11)//12):
        r.s.run(12)
        music=read_music(r.g,r.sym)
        ptr=struct.unpack('<I',r.g.read(r.sym['gMPlayInfo_BGM']+0x2c,4))[0]
        if not 0x02000000<=ptr<=0x02040000-8*80:raise ValueError('bad music track storage')
        data=r.g.read(ptr,8*80)
        cursors=[struct.unpack_from('<I',data,i*80+0x40)[0] for i in range(8)]
        if not music['playing_aja'] or music['volume']!=256:raise ValueError(f'wrong or silent music state: {music}')
        if int(music['status'],16)&255!=255:raise ValueError(f'inactive Aja tracks: {music}')
        for i,c in enumerate(cursors):
            if not starts[i]<=c<ends[i]:raise ValueError(f'track {i+1} cursor escaped linked track: {hex(c)}')
            if last is not None and c<last[i]:result['wraps'][i].append(music['ticks'])
        last=cursors
        result['samples'].append(dict(frame=r.s.frames-result['initial_frame'],ticks=music['ticks'],status=music['status'],volume=music['volume'],cursor_offsets=[c-starts[i] for i,c in enumerate(cursors)]))
        if all(len(x)>=2 for x in result['wraps']):break
    if not all(len(x)>=2 for x in result['wraps']):raise ValueError('two loops per track not observed')
    return result


def menu_actor(r):
    ptr=struct.unpack('<I',r.g.read(r.sym['gBattleMenuWork'],4))[0]
    if not 0x02000000<=ptr<=0x02040000-0x104:return None
    return struct.unpack('<i',r.g.read(ptr+0xe0,4))[0]


def guard_round(r,round_number,party):
    # The native member menu resets to Attack and wraps left to Defend.
    # Read actor and committed action records; never inject commands.
    r.s._cmd('keys 0');r.s.run(24)
    if menu_actor(r)!=-1:raise ValueError('party menu not ready for guard')
    r.shot(f'guard-{round_number}-party-menu')
    # Battle_BuildUnitActions skips sleeping/confused/charmed/stunned members,
    # and repeats units with two actions. Derive the same command eligibility
    # from actual live data, not from assumptions about a four-person party.
    eligible=[];skipped=[]
    for u in party:
        data=r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*u,0x14c)
        status=list(data[0x139:0x13d]);actions=data[0x43]
        if actions>2:raise ValueError(f'bad actionsPerRound for {u}: {actions}')
        if any(status):skipped.append(dict(member=u,actions=actions,confusion_charm_stun_sleep=status))
        else:eligible.extend([u]*actions)
    if not eligible:raise ValueError('no eligible guard commands')
    r.s.press('A',wait=.35,hold=.06)
    records=[]
    for index,u in enumerate(eligible):
        if menu_actor(r)!=u:raise ValueError(f'expected guard member {u}, got {menu_actor(r)}')
        r.s.press('LEFT',wait=.15,hold=.06)
        r.shot(f'guard-{round_number}-member-{u}')
        r.s.press('A',wait=.25,hold=.06)
        # For the final member the whole list may already be sorted by agility.
        w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0]
        data=r.g.read(w+0x2ec,20*16)
        actions=[struct.unpack_from('<8h',data,i*16) for i in range(20)]
        if not any(a[0]==u and a[3]==3 for a in actions):raise ValueError(f'guard not committed for member {u}: {actions[:5]}')
        records.append(dict(member=u,command='defend',confirmed=True))
    return dict(commands=records,skipped=skipped)


def trace(rom,elf,base,out,max_frames=18000,interval=6,guard_rounds=0,loop=False):
    if interval not in (2,4,6,8,12):raise ValueError('unsupported frame interval')
    if not 120<=max_frames<=36000:raise ValueError('bounded frame budget required')
    out=Path(out)
    if out.exists():raise FileExistsError(out)
    sc=json.loads((HERE/'scenarios/pass434/aja-native-entry.json').read_text());sc['name']='aja-combat-trace'
    r=Run(sc,rom,elf,'.',out,base,'headless')
    r.rep['source_save_sha256']=hashlib.sha256(Path(base).read_bytes()).hexdigest()
    r.rep['trace_tool_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    r.rep.update(trace=[],status='running',capture_interval=interval,guard_rounds=[],notes='Ordinary controller inputs after field approach; no post-boot memory writes. Sampled animation captures, not exhaustive.')
    r.s=None;r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,step in enumerate(sc['steps']):r.step(i,step)
        initial=read_battle_snapshot(r.g,r.sym)
        assert initial['active'] and initial['formation']==392 and [e['enemy_id'] for e in initial['enemies']]==[176],initial
        r.rep['initial_battle']=initial;r.rep['entry_music']=read_music(r.g,r.sym)
        if loop:
            r.rep['music_loop']=music_loop(r);r.shot('music-loop-complete');r.write_report()
        start=r.s.frames;end=start+max_frames;last=None
        shots=out/'frames';shots.mkdir()
        while r.s.frames<end:
            if len(r.rep['guard_rounds'])<guard_rounds and menu_actor(r)==-1:
                current=read_battle_snapshot(r.g,r.sym)
                if current['active']:
                    commands=guard_round(r,len(r.rep['guard_rounds'])+1,[u['unit'] for u in current['party'] if u['hp']>0])
                    r.rep['guard_rounds'].append(commands);r.write_report()
            r.s._cmd('keys '+str(1 if (r.s.frames-start)%24<8 else 0));r.s.run(interval)
            b=read_battle_snapshot(r.g,r.sym)
            if not b['active']:
                state=r.state([0xa11,0xa4d]);state.pop('_flag',None)
                result=classify_return(state,r.scene_id('SceneId_Alderwatch'))
                if result:
                    r.rep['return']=state;r.rep['outcome']=result;r.shot('field-return');break
                continue
            w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0]
            turn=r.g.read(w+0x654,0x64);u=turn[0];a=struct.unpack_from('<I',turn,0x4c)[0]
            e=dict(frame=r.s.frames-start,unit=u,command=struct.unpack_from('<h',turn,0x48)[0],menu_actor=menu_actor(r),ability=a,targets=list(turn[2:2+min(turn[1],7)]),phase=b['playback_phase'],party=b['party'],enemies=b['enemies'],music=read_music(r.g,r.sym))
            r.rep['trace'].append(e);sig=(u,a,b['playback_phase'])
            if (u in (3,128) and a!=0) or sig!=last:
                path=shots/f'{e["frame"]:05d}-u{u}-a{a:x}.png';r.s.frame(path);e['shot']=str(path.relative_to(out))
            last=sig
            if len(r.rep['trace'])%60==0:r.write_report()
        else:raise RuntimeError('frame budget exhausted before verified return')
        if len(r.rep['guard_rounds'])!=guard_rounds:raise ValueError('guard-round target not completed')
        r.rep.update(status='passed',ok=True)
    except Exception as exc:r.rep.update(status='failed',error=repr(exc))
    finally:
        if r.s:r.s._cmd('keys 0');r.s.stop()
        r.write_report()
    return r.rep


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    p.add_argument('--max-frames',type=int,default=18000);p.add_argument('--interval',type=int,default=6)
    p.add_argument('--guard-rounds',type=int,default=0,choices=range(0,17));p.add_argument('--music-loop',action='store_true')
    a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out,a.max_frames,a.interval,a.guard_rounds,a.music_loop)
    print(json.dumps({k:r.get(k) for k in ('status','outcome','error','initial_battle','entry_music')}));return 0 if r['ok'] else 1

if __name__=='__main__':raise SystemExit(main())
