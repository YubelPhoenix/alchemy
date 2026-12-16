"""Compare matched diagnostic native tactical outcomes, not simulated difficulty.
Reports are caller-supplied evidence; matching hashes are identity checks, not signatures.
"""
import hashlib
import json
import re
import battleforge as bf
import reward_feedback as rf
import tactics


def require(ok, message):
    if not ok:
        raise ValueError(message)


def review(contract, data=None):
    require(isinstance(contract, dict) and set(contract)=={'schema','cases'} and contract['schema']==1, 'explicit comparison contract required')
    cases=contract['cases']; require(isinstance(cases,list) and 2<=len(cases)<=8,'2..8 matched cases required')
    data=bf.load() if data is None else data
    progression=rf.pf.load(); _, abilities, _=tactics.native_tables()
    reference=None; names=set(); plans=set(); results=[]
    for case in cases:
        require(isinstance(case,dict) and set(case)=={'label','report'},'invalid case')
        label=case['label']; require(isinstance(label,str) and label.strip() and label not in names,'duplicate/empty label'); names.add(label)
        r=case['report']; f=r['finish']; start=r['finish_start']; a=f['initial']; end=f['final']
        for k in ('rom_sha256','elf_sha256','difficulty_fixture_sha256','runner_sha256','scenario_sha256'):
            require(isinstance(r[k],str) and re.fullmatch('[0-9a-f]{64}',r[k]),f'invalid {k}')
        require(r['ok'] is True and r['reward_ok'] is True and r['settled_ok'] is True and r['finish_ok'] is True and r['status']=='passed','failed native case cannot calibrate victory')
        require(r['reward_native_policy']=={'battle_type':0,'monster_flag':0},'unsupported reward policy')
        require(f['ending']=='victory' and f['return_scene']==2 and f['strategy']=='tactical-probe' and f['sequence_result']>0,'ordinary world-map victory required')
        require(start['menu']=='party' and start['battle']==a and a['active'] is True and end['active'] is True and a['formation']==end['formation']==f['formation'],'missing matched battle boundary')
        identity={k:r[k] for k in ('rom_sha256','elf_sha256','difficulty_fixture_sha256','runner_sha256','scenario_sha256','reward_before','reward_enemy_ids','finish_start')}
        if reference is None: reference=identity
        require(identity==reference,'cases differ in build, fixture, initial state or timing')
        plan=f['plan']; require(isinstance(plan,list) and len(plan)==4 and all(isinstance(x,str) and re.fullmatch(r'attack|defend|psy:\d+',x) for x in plan),'invalid tactical plan')
        require(tuple(plan) not in plans,'duplicate plan'); plans.add(tuple(plan))
        def units(snap,side):
            v=snap[side]; d={x['unit']:x for x in v}
            require(len(d)==len(v) and bool(d),'invalid unit roster')
            for x in v:
                require(all(type(x[k]) is int for k in ('unit','hp','hp_max','pp','pp_max')) and 0<=x['hp']<=x['hp_max'] and 0<=x['pp']<=x['pp_max'],'invalid observed HP/PP')
            return d
        initial=units(a,'party'); final=units(end,'party'); enemies=units(a,'enemies'); dead=units(end,'enemies')
        require(set(initial)==set(final) and set(enemies)==set(dead) and all(0<=u<4 for u in initial) and all(x['hp']==0 for x in dead.values()),'native identity or defeat mismatch')
        commands=f['commands']; require(isinstance(commands,list) and 1<=len(commands)<=512,'bounded native commands required')
        seen=set(); last_round=0; requested={u:0 for u in initial}; round_starts={}; selected=[]
        for cmd in commands:
            u=cmd['unit']; n=cmd['round']; kind=cmd['kind']; ability=cmd['ability']; action=cmd['requested']
            require(type(n) is int and 1<=n<=last_round+1 and n>=last_round and u in initial and (n,u) not in seen,'invalid round or actor')
            require(cmd['queued'] is True and plan[u]==action and kind==({'attack':0,'defend':3}.get(action,1)),'command does not match plan')
            before=cmd['before']; after=cmd['after']; require(before['formation']==after['formation']==a['formation'] and units(before,'party')[u]['hp']>0,'invalid command boundary')
            require(any(q['unit']==u and q['kind']==kind and (kind!=1 or q['parameter']==ability) for q in cmd['actions']),'missing native queued action')
            if kind==1:
                require(type(ability) is int and 0<ability<len(abilities),'unknown source ability')
                cost=abilities[ability]['fields'].get('ppCost',0); require(type(cost) is int and cost>=0,'invalid source PP cost'); requested[u]+=cost
                selected.append(dict(round=n,unit=u,ability=ability,source_name=abilities[ability]['comment'],requested_pp=cost))
            else: require(ability is None,'non-Psynergy command has ability')
            if n not in round_starts: round_starts[n]=dict(round=n,enemy_hp=sum(x['hp'] for x in units(before,'enemies').values()),party_hp={str(k):v['hp'] for k,v in units(before,'party').items()})
            seen.add((n,u));last_round=n
        require(last_round>0,'missing rounds')
        survivors=sorted(u for u,x in final.items() if x['hp']>0)
        before=r['reward_before']; after=r['reward_after']; reward_contract=dict(schema=1,formation=f['formation'],enemy_ids=r['reward_enemy_ids'],party=[{k:v for k,v in x.items() if k!='hp'} for x in before['party']],survivors=survivors,coins=before['coins'],outcome='victory',reward_policy='ordinary_no_djinn_bonus')
        model=rf.review(reward_contract,data,progression)
        recorded=r['reward_model'];now=json.loads(json.dumps(model));tail=lambda v:{k[k.index('games/'):] if 'games/' in k else k:h for k,h in v.get('inputs',{}).items()}
        changed=sorted(k for k in set(tail(now))|set(tail(recorded)) if tail(now).get(k)!=tail(recorded).get(k))       # sources edited since the fight was recorded: said, not hidden
        require({k:v for k,v in now.items() if k!='inputs'}=={k:v for k,v in recorded.items() if k!='inputs'} and model['coins']==after['coins'] and model['party']==[{k:v for k,v in x.items() if k!='hp'} for x in after['party']] and model['defeated']==f['sequence_result'],'source reward mismatch')
        resources=[]
        for u in sorted(initial):
            x,y=initial[u],final[u]; resources.append(dict(unit=u,hp_start=x['hp'],hp_end=y['hp'],hp_max_start=x['hp_max'],hp_max_end=y['hp_max'],pp_start=x['pp'],pp_end=y['pp'],pp_deficit_change=(y['pp_max']-y['pp'])-(x['pp_max']-x['pp']),requested_pp=requested[u],survived=u in survivors))
        results.append(dict(label=label,sources_changed_since=changed,plan=plan,additional_rounds=last_round,queued_commands=len(commands),survivors=survivors,resources=resources,round_starts=list(round_starts.values()),selected_psynergy=selected,coins_gained=after['coins']-before['coins'],party_xp_gained={str(x['unit']):x['xp']-next(p['xp'] for p in before['party'] if p['unit']==x['unit']) for x in after['party']},game_seconds=f['game_seconds'],report_sha256=hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
    historical_sources = any(result['sources_changed_since'] for result in results)
    native_status = ('historical_diagnostic_reports_sources_changed' if historical_sources
                     else 'matched_supplied_diagnostic_reports')
    return dict(status='static_pass',native_status=native_status,current_build_native_verified=False,balance_acceptance='not_evaluated',identity=reference,results=results,inputs={**model['inputs'],str(tactics.ABILITY.relative_to(bf.ROOT)):hashlib.sha256(tactics.ABILITY.read_bytes()).hexdigest()},limitations='Matched single-seed observed follow-up tactics after summon; queued actions are not executed actions. PP deficit change is net, not gross expenditure; HP maxima may change. These caller-supplied receipts do not verify the current ROM. Changed reward sources are historical evidence only. Not independent RNG, natural progression, general difficulty, timing acceptance or a balance recommendation.')
