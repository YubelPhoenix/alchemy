#!/usr/bin/env python3
"""Native ordinary Venus or Ramses summon, controller only; copied diagnostic save.
Compare the actually queued action and observed recovery state to Battleforge.
"""
import argparse, json, struct, hashlib
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from tactical_probe import menu, actions, tap
from battleforge import summon_state
from lighting_clock_trace import TAG, phase, elapsed
from atmosphere.profile import phase_grade
import save_patch as sp


def recovery(raw):
    if len(raw)!=260: raise ValueError('recovery table size')
    count=struct.unpack_from('<i',raw,256)[0]
    if not 0<=count<=64: raise ValueError('recovery count')
    return [dict(element=e,index=i,unit=u,turns=t) for e,i,u,t in struct.iter_unpack('<BBBb',raw[:count*4])]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base','out'): p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--summon',type=int,choices=(0,4),default=0);p.add_argument('--phase',choices=('dusk','night'),default='dusk');p.add_argument('--finish',action='store_true')
    p.add_argument('--reward-feedback',action='store_true'); p.add_argument('--finish-plan',nargs=4,default=['attack','attack','psy:0','psy:0']); a=p.parse_args();assert not a.reward_feedback or a.finish; a.out.mkdir(parents=True,exist_ok=False)
    sav=sp.Sav(a.base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF
    struct.pack_into('<I',b,sb+8,TAG|(71200 if a.phase=='dusk' else 90000))
    b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255])
    # Original fixture Isaac owns Mire (Venus index zero). Place on standby.
    u=sb+0x2c0
    assert struct.unpack_from('<I',b,u+0xf8)[0]==1 and b[u+0x118]==1
    struct.pack_into('<I',b,u+0x108,0);b[u+0x11c]=0
    assert recovery(bytes(b[sb+20:sb+280]))==[]
    count=1 if a.summon==0 else 2
    assert summon_state.djinn_names()[:2]==['Mire','Blight'], 'Ashfall diagnostic roster changed'
    if count==2:
        struct.pack_into('<I',b,u+0xf8,3);b[u+0x118]=2
    for i in range(count):struct.pack_into('<BBBb',b,sb+20+i*4,0,i,0,-1)
    struct.pack_into('<i',b,sb+276,count)
    sav.store(0,b);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
    sc=json.loads((Path(__file__).parent/'scenarios/pass457/blackmere-first-visit-theft.json').read_text());sc['name']=f'r448-native-summon-{a.summon}-{a.phase}';sc['steps']=[];sc['start']['flags']+=['0x3','0x873'];sc['start']['clear']+=['0x160','0x161','0x162','0x163','0x15f']
    r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rep['difficulty_fixture_sha256']=hashlib.sha256(seed.read_bytes()).hexdigest();rows=[]
    try:
        r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
        for i in range(120):
            if reader.scene()==510:break
            assert reader.scene()==r.scene_id('SceneId_WorldMap')
            r.s.press('DOWN' if i%2==0 else 'UP',hold=.45,wait=.10)
        assert reader.scene()==510
        def observe(label):
            live=reader.snapshot();m=menu(reader);addr=r.sym['gSaveBlock'];raw=r.g.read(addr+20,260)
            row=dict(label=label,frame=r.s.frames,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=phase(int.from_bytes(r.g.read(addr+8,4),'little')),menu=m['phase'],actor=m['actor'],recovery=recovery(raw),battle=live,actions=actions(reader),mask=int.from_bytes(r.g.read(addr+12,4),'little'))
            if live.get('active'):
                unit=addr+0x2c0
                row['boost']=list(struct.unpack('<4b',r.g.read(unit+0x12c,4)))
                row['held']=[sum(r.g.read(addr+0x2c0+x['unit']*0x14c+0x118,4)[i] for x in live['party']) for i in range(4)]
                w=int.from_bytes(r.g.read(r.sym['gBattleWork'],4),'little');v=int.from_bytes(r.g.read(r.sym['gBattleBackgroundWork'],4),'little')
                view=struct.unpack('<8i',r.g.read(v,32));pal=r.g.read(0x05000000,1024)
                row['lighting']=dict(busy=view[4],resource=view[6],grade=view[7],backdrop=int.from_bytes(r.g.read(w+0x648,2),'little'),brightness=int.from_bytes(r.g.read(w+0x644,4),'little'),source_matches=pal[192:448]==r.g.read(w+0x544,256),bg=hashlib.sha256(pal[192:448]).hexdigest(),obj=hashlib.sha256(pal[512:]).hexdigest())
            rows.append(row);return row
        for i in range(600):
            if menu(reader)['phase']=='party':break
            tap(r.s,'A',.15)
        else:raise AssertionError('party menu not reached')
        start=observe('party');r.shot('party');
        if a.reward_feedback:
            from battle_readback import read_battle_snapshot
            def reward_state():
                sb=r.sym['gSaveBlock']; party=[]
                for i in [x['unit'] for x in start['battle']['party']]:
                    raw=r.g.read(sb+0x2c0+i*0x14c,0x14c)
                    party.append(dict(unit=i,xp=struct.unpack_from('<I',raw,0x124)[0],level=raw[15],hp=struct.unpack_from('<h',raw,0x38)[0]))
                return dict(coins=int.from_bytes(r.g.read(sb+16,4),'little'),party=party)
            reward_before=reward_state(); identities=read_battle_snapshot(r.g,r.sym);rep['reward_before']=reward_before;rep['reward_enemy_ids']=[e['enemy_id'] for e in identities['enemies']]
            rep['reward_native_policy']=dict(battle_type=r.g.read(r.sym['gSaveBlock']+0x22b,1)[0],monster_flag=r.flag(0x173))
            assert rep['reward_native_policy']==dict(battle_type=0,monster_flag=0),'not ordinary reward policy'
        assert start['recovery']==[dict(element=0,index=i,unit=0,turns=-1) for i in range(count)],start
        assert start['held']==[count,0,0,0] and start['boost']==[0,0,0,0],start
        assert summon_state.menu_order(start['mask'],[count,0,0,0])[0]==a.summon
        tap(r.s,'A',.5);m=menu(reader);assert m['phase']=='member' and m['actor']==0,m
        for _ in range(3):tap(r.s,'RIGHT',.2)
        tap(r.s,'A',.5);r.shot('summon-list');observe('summon-list')
        tap(r.s,'A',.5);r.shot('summon-target');observe('summon-target')
        for _ in range(5):
            row=observe('confirm-check')
            if any(x['unit']==0 and x['kind']==6 and x['parameter']==a.summon for x in row['actions']):break
            assert row['actor']==0,(row['menu'],row['actor']);tap(r.s,'A',.35)
        else:raise AssertionError('requested summon not queued')
        rep['queued']=row['actions'];r.shot('queued')
        # Other members defend. Stop at next party menu; never send a blind
        # confirmation into a different actor's command row.
        for _ in range(sum(x['unit']!=0 and x['hp']>0 for x in start['battle']['party'])):
            m=menu(reader);assert m['phase']=='member' and m['actor']!=0,m
            from tactical_probe import select
            select(r.s,reader,'defend',a.out,len(rows));observe('defend')
        # Sample at one-frame steps except the bounded A taps; preserve frame IDs.
        for i in range(3600):
            if reader.scene()!=510:break
            row=observe('playback')
            if i%30==0:r.shot(f'playback-{i:04}')
            if row['menu']=='party' and i>10:break
            if i%12==0:r.s.press('A',wait=0,hold=1/60)
            else:r.s.run(1)
        end=rows[-1];dispatch=[q for q in rows if any(e['turns']==-2 for e in q['recovery'])];recovered=[q for q in rows if any(e['turns']==2 for e in q['recovery'])]
        contract=dict(schema=1,mode='ordinary_party_dispatch',summon=a.summon,formation=[x['unit'] for x in start['battle']['party']],held=start['held'],recovery=start['recovery'],target_ok=True,battle_continues=reader.scene()==510,boost=start['boost']);model=summon_state.review(contract)
        (a.out/'contract.json').write_text(json.dumps(contract,indent=2));rep['model']=model;rep['dispatch_samples']=len(dispatch);rep['recovery_samples']=len(recovered)
        assert dispatch and recovered,'missing execution/recovery';assert dispatch[0]['recovery']==model['after_dispatch'];assert recovered[0]['recovery']==model['after_recovery'];assert any(q['boost']==model['boost'] for q in recovered), 'boost not observed';rep['hp_before']=start['battle']['enemies'];rep['hp_after']=end['battle']['enemies'];rep['boost_after']=end['boost'];rep['clock_delta']=end['phase']-start['phase'];rep['frame_delta']=end['frame']-start['frame'];assert rep['clock_delta']==rep['frame_delta'];r.shot('end');rep['active_engine_delta']=end['engine']-start['engine']
        # Allow palette ownership to settle after active animation, then hold
        # exactly 600 frames without sending another battle command.
        r.s.run(120);held=[]
        for i in range(601):
            q=observe('settled');held.append(q)
            if i<600:r.s.run(1)
        first,last=held[0],held[-1];rep['settled']=dict(engine=last['engine']-first['engine'],clock=elapsed(first['phase'],last['phase']),misses=sum(y['engine']-x['engine']!=1 for x,y in zip(held,held[1:])),source_matches=sum(q['lighting']['source_matches'] for q in held),grade_matches=sum(abs(q['lighting']['grade']-phase_grade(q['phase']))<=1 for q in held),resource_restored=all(q['lighting']['resource']==r.scene_id('ResourceId_GrasslandBackdrop') for q in held),obj_hashes=len({q['lighting']['obj'] for q in held}))
        rep['settled_ok']=rep['settled']==dict(engine=600,clock=600,misses=0,source_matches=601,grade_matches=601,resource_restored=True,obj_hashes=1)
        r.shot('settled');rep['ok']=rep['settled_ok']
        if a.finish:
            from tactical_probe import fight
            rep['finish_start']=observe('finish-start')
            result=fight(r.s,reader,a.out,max_seconds=180,plan=a.finish_plan);rep['finish']=result
            rep['finish_ok']=result['ending']=='victory' and result.get('return_scene')==r.scene_id('SceneId_WorldMap')
            rep['ok']=rep['ok'] and rep['finish_ok']
            if a.reward_feedback and rep['finish_ok']:
                import subprocess,sys
                reward_after=reward_state();rep['reward_after']=reward_after
                assert result.get('final') and all(x['hp']<=0 for x in result['final']['enemies']), 'no native final enemy defeat'
                survivors=[x['unit'] for x in result['final']['party'] if x['hp']>0]
                contract=dict(schema=1,formation=identities['formation'],enemy_ids=rep['reward_enemy_ids'],party=[{k:v for k,v in x.items() if k!='hp'} for x in reward_before['party']],survivors=survivors,coins=reward_before['coins'],outcome='victory',reward_policy='ordinary_no_djinn_bonus')
                (a.out/'reward-contract.json').write_text(json.dumps(contract,indent=2))
                forge=Path(__file__).resolve().parents[1]/'battleforge'/'battleforge.py'
                model=json.loads(subprocess.check_output([sys.executable,str(forge),'reward-feedback',str(a.out/'reward-contract.json')],text=True));rep['reward_model']=model
                pf_contract=dict(schema=1,mode='battle_reward_feedback',contract=contract)
                (a.out/'progression-contract.json').write_text(json.dumps(pf_contract,indent=2))
                subprocess.run([sys.executable,str(forge.parents[1]/'progressionforge.py'),str(a.out/'progression-contract.json'),'--out',str(a.out/'progression-model.json')],check=True)
                assert json.loads((a.out/'progression-model.json').read_text())==model,'forge outputs disagree'
                (a.out/'reward-model.json').write_text(json.dumps(model,indent=2))
                actual=[{k:v for k,v in x.items() if k!='hp'} for x in reward_after['party']]
                rep['reward_ok']=reward_after['coins']==model['coins'] and actual==model['party'] and result['sequence_result']==model['defeated']
                rep['ok']=rep['ok'] and rep['reward_ok'];r.shot('reward-return')
    except Exception as e:
        rep['ok']=False
        import traceback
        rep['error']=repr(e);rep['traceback']=traceback.format_exc()
    finally:
        if r.s:r.s.stop()
        rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(a.out/'trace.json').write_text(json.dumps(rows,indent=2))
    print(json.dumps({k:rep.get(k) for k in ('ok','error','dispatch_samples','recovery_samples')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
