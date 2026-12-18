"""Join a declared ordinary Battleforge formation outcome to source-backed Progressionforge rewards.
No runtime edits, reward RNG prediction, or natural route claims. Refuses unsupported outcomes.
"""
from collections import Counter
from pathlib import Path
import hashlib
import sys
import battleforge as bf
sys.path.insert(0,str(bf.ROOT/'tools/ashfall_devkit'))
import progressionforge as pf


def require(ok,msg):
    if not ok: raise ValueError(msg)


def review(contract, data=None, progression=None):
    require(isinstance(contract,dict) and set(contract)=={'schema','formation','enemy_ids','party','survivors','coins','outcome','reward_policy'} and contract['schema']==1, 'explicit outcome contract required')
    require(contract['outcome']=='victory' and contract['reward_policy']=='ordinary_no_djinn_bonus', 'only ordinary victory without Djinn bonus supported')
    data=bf.load() if data is None else data
    progression=pf.load() if progression is None else progression
    fid=pf.integer(contract['formation'],0,len(data['formations'])-1,'formation')
    f=data['formations'][fid]['fields']; base=data['defines']['ENEMY_ID_FIRST']
    members=f.get('memberIds',[]); lo=f.get('minimumCounts',[]); hi=f.get('maximumCounts',[])
    require(len(members)==len(lo)==len(hi) and len(members)==len(set(members)), 'unsupported formation layout')
    enemies=contract['enemy_ids']; require(isinstance(enemies,list) and 1<=len(enemies)<=6,'bounded enemy identity list required')
    rows=Counter(pf.integer(e,base,base+len(data['enemies'])-1,'enemy id')-base for e in enemies)
    require(set(rows)<=set(members) and all(a<=rows[m]<=b for m,a,b in zip(members,lo,hi)),'enemy identities/counts disagree with formation source')
    require(progression['sarah'] not in rows,'Sarah stage requires separate policy')
    require(all(progression['enemies'][r]['coins']==data['enemies'][r]['fields'].get('coins',0) and progression['enemies'][r]['xp']==data['enemies'][r]['fields'].get('experience',0) for r in rows),'forge source mismatch')
    party=contract['party']; survivors=contract['survivors']; require(isinstance(party,list) and 1<=len(party)<=4 and isinstance(survivors,list) and survivors and len(survivors)==len(set(survivors)),'explicit survivors required')
    initial={}
    for p in party:
        require(isinstance(p,dict) and set(p)=={'unit','xp','level'},'invalid party entry')
        u=pf.integer(p['unit'],0,7,'party unit'); require(u not in initial,'duplicate party unit')
        name=pf.CHARACTERS[u]; xp=pf.integer(p['xp'],0,0xfffffffe,'experience'); level=pf.integer(p['level'],1,99,'level')
        # Do not silently normalize stale diagnostic levels.
        from bisect import bisect_right
        require(bisect_right(progression['exp'][name],xp)==level,'initial XP/level disagreement')
        initial[u]=dict(unit=u,xp=xp,level=level)
    require(all(type(u) is int and u in initial for u in survivors),'unknown survivor')
    budget=pf.budget(progression,dict(name=f'formation-{fid}-ordinary-victory',party={pf.CHARACTERS[u]:initial[u]['xp'] for u in survivors},coins=contract['coins'],steps=[dict(enemy=r,count=n) for r,n in sorted(rows.items())]))
    final=budget['ledger'][-1]['levels']; expected=[dict(unit=u,xp=budget['party_xp'][pf.CHARACTERS[u]],level=final[pf.CHARACTERS[u]]) if u in survivors else initial[u] for u in sorted(initial)]
    return dict(status='static_pass',formation=fid,enemy_rows=dict(rows),defeated=len(enemies),coins=budget['coins'],party=expected,ledger=budget['ledger'],inputs={**progression['inputs'],str(bf.FORMATIONS.relative_to(bf.ROOT)):hashlib.sha256(bf.FORMATIONS.read_bytes()).hexdigest()},limitations='Conditional ordinary victory, no Djinn bonus or Sarah/monster policy; no drop, damage, difficulty or acquisition prediction.')
