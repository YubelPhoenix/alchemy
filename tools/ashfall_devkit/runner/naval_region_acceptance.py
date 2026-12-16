#!/usr/bin/env python3
"""Controller-only regional voyage acceptance, using an externally reviewed route.
No terrain edits or coordinate guesses. The plan must pin the actual candidate
ROM, ELF and source cartridge. A diagnostic dock start is not a natural acquisition playthrough.
"""
import argparse
import hashlib
import json
from pathlib import Path
from ashfall_runner import Run, Fail
import save_patch as sp

TRIAL, OWNED, EAST, BEACH = 0xb13, 0xb14, 0xb15, 0xb40
FLAGS = (TRIAL, OWNED, EAST, BEACH, *range(0xb48, 0xb60))
KEYS = {'LEFT', 'RIGHT', 'UP', 'DOWN'}


def require(ok, message):
    if not ok:
        raise Fail(message)


def coord(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and 0 <= n < 12288 for n in value)


def validate_plan(plan):
    require(isinstance(plan, dict) and set(plan) == {'name','rom_sha256','elf_sha256','base_save_sha256','start','steps'}, 'invalid route schema')
    require(isinstance(plan['name'], str) and bool(plan['name']), 'missing route name')
    for key in ('rom_sha256','elf_sha256','base_save_sha256'):
        require(isinstance(plan[key], str) and len(plan[key]) == 64 and all(c in '0123456789abcdef' for c in plan[key]), 'invalid build hash')
    start = plan['start']
    require(isinstance(start, dict) and set(start) == {'entrance','land','east'} and coord(start['land']) and type(start['entrance']) is int and 0 <= start['entrance'] < 256 and type(start['east']) is bool, 'invalid registered dock fixture')
    mode, previous = 0, start['land']; landed = walked = saved = sailed = False
    require(isinstance(plan['steps'],list) and 0 < len(plan['steps']) <= 2000, 'invalid step count')
    for step in plan['steps']:
        require(isinstance(step, dict) and 'action' in step and coord(step.get('end')), 'invalid step/end')
        action = step['action']; allowed = {'action','end'}
        if 'expected_flags' in step:
            allowed.add('expected_flags')
            flags = step['expected_flags']
            require(isinstance(flags, dict) and all(k in {hex(n) for n in FLAGS} and type(v) is int and v in (0,1) for k,v in flags.items()), 'invalid expected ship flags')
        if action in ('sail','walk'):
            allowed |= {'key','frames'}
            require(mode == (3 if action == 'sail' else 0), 'movement in wrong mode')
            require(step.get('key') in KEYS and type(step.get('frames')) is int and 1 <= step['frames'] <= 2000, 'invalid input')
            dx, dz = (step['end'][0]-previous[0],step['end'][1]-previous[1])
            require((dx>0 and dz==0 if step['key']=='RIGHT' else dx<0 and dz==0 if step['key']=='LEFT' else dz>0 and dx==0 if step['key']=='DOWN' else dz<0 and dx==0), 'movement must reach a distinct cardinal endpoint')
            require(abs(dx)+abs(dz) >= 4, 'movement endpoint must be at least one collision cell away')
            if action == 'walk' and landed: walked = True
            if action == 'sail': sailed = True
        elif action == 'board':
            require(mode == 0 and previous != step['end'], 'invalid boarding'); mode = 3; landed = walked = saved = sailed = False
        elif action == 'land':
            require(mode == 3 and sailed and previous != step['end'], 'invalid landing or no intervening sail leg'); mode = 0; landed = True; walked = saved = False
        elif action == 'save_continue':
            require(previous == step['end'], 'save must preserve position')
            if mode == 0 and landed and walked: saved = True
        else:
            raise Fail('unknown route action: '+str(action))
        require(set(step)==allowed, 'unexpected route fields')
        previous = step['end']
    require(sailed and landed and walked and saved and mode == 0, 'route must include landing, inland walking, save/Continue and finish ashore')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out','plan'): p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args(); plan=json.loads(a.plan.read_text()); validate_plan(plan)
    require(not a.out.exists(), 'fresh evidence directory required')
    for k in ('rom','elf','base_save'):
        require(hashlib.sha256(getattr(a,k).read_bytes()).hexdigest()==plan[k+'_sha256'],k+' hash mismatch')
    st=plan['start']; flags=[0x161,0x111,0x845,0x847,0x89e,0x96f,0x89f,0x8e2,0x9a7,0x9ba,TRIAL,OWNED]+([EAST] if st['east'] else [])
    clear=[BEACH,*range(0xb48,0xb60)]+([] if st['east'] else [EAST])
    r=Run({'name':plan['name'],'start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':st['entrance'],'xz':st['land'],'flags':[hex(n) for n in flags],'clear':[hex(n) for n in clear]}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    r.rep.update(status='running',route=plan,route_sha256=hashlib.sha256(a.plan.read_bytes()).hexdigest(),source_save_sha256=plan['base_save_sha256'],observations=[],regional_runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest());r.s=None
    def state(label,end,mode,tol=0,expected_flags=None):
        state=r.snap(FLAGS);state['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];state['label']=label
        r.rep['observations'].append(state);r.s.shot(a.out/(label+'.png'));r.write_report()
        require(state['scene']==r.scene_id('SceneId_WorldMap') and state['mode']==mode and max(abs(state[k]-v) for k,v in zip(('x','z'),end)) <= tol and r.flag(TRIAL) and r.flag(OWNED),f'{label}: unexpected actual state {state}')
        require(all(state['flags'][k] == v for k,v in (expected_flags or {}).items()), f'{label}: unexpected ship flag state')
        return state
    try:
        r.make_save();r.start_session(r.save);r.boot();r.s.run(60);mode=0
        previous = state('000-dock-start',st['land'],mode)
        for i,step in enumerate(plan['steps'],1):
            action=step['action']; end=step['end']; label=f'{i:03d}-{action}'
            if action in ('sail','walk'):r.s.hold([step['key']],step['frames']);r.s.run(1)
            elif action in ('board','land'):r.s.press('A',.8);mode=3 if action=='board' else 0
            else:
                before=state(label+'-before',end,mode,1 if mode == 0 else 0,step.get('expected_flags'))
                r.step(i*2,{'native_save':{'flags':[hex(n) for n in FLAGS]}})
                buf=sp.Sav(r.saved.read_bytes()).buffer(0)
                require([sp.sb_get(buf,k)/65536 for k in ('x','z')]==[before['x'],before['z']] and buf[sp.SAVEBLOCK_OFF+0x1f2]==mode,'cartridge position/mode changed')
                require(all(sp.flag_get(buf,n)==before['flags'][hex(n)] for n in FLAGS),'cartridge ship flags changed')
                r.step(i*2+1,{'reload':True});r.s.run(60)
                after=state(label+'-after',end,mode,1 if mode == 0 else 0,step.get('expected_flags'))
                require([after[k] for k in ('x','z')]==[before[k] for k in ('x','z')],'Continue position changed')
                require(after['flags']==before['flags'],'Continue ship flags changed');previous=after;continue
            observed = state(label,end,mode,1 if action == 'walk' else 0,step.get('expected_flags'))
            if action in ('walk','sail'):
                dx,dz = observed['x']-previous['x'],observed['z']-previous['z']
                forward,cross = {'RIGHT':(dx,dz),'LEFT':(-dx,dz),'DOWN':(dz,dx),'UP':(-dz,dx)}[step['key']]
                require(forward >= 2 and abs(cross) <= 1, f'{label}: actual movement did not follow requested direction')
            previous = observed
        require(hashlib.sha256(a.base_save.read_bytes()).hexdigest()==plan['base_save_sha256'], 'source cartridge changed')
        r.rep.update(ok=True,status='passed')
    except Exception as e:
        r.rep.update(ok=False,status='failed',error=repr(e));print(repr(e),flush=True)
        if r.s:r.s.shot(a.out/'failure.png')
    finally:
        r.write_report()
        if r.s:r.s.stop()
    return int(not r.rep['ok'])

if __name__=='__main__':raise SystemExit(main())
