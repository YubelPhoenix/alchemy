"""Ordinary party summon dispatch and recovery, backed by TBS source.
Inputs are explicit observed formation/recovery state. No RNG, target selection,
class recalculation, damage, special hooks or native execution inferred.
"""
import hashlib,re,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
TBS=ROOT/'games/tbs'
TABLE=TBS/'src/game/summons.c'
TURN=TBS/'src/battle/battle/turn.c'
END=TBS/'src/battle/battle/turn_end.c'
SETUP=TBS/'src/battle/battle/setup.c'
PARTY=TBS/'include/battle/battle_party.h'
IDS=TBS/'include/ability_ids.h'
DJINN_NAMES=TBS/'text/en.po'
MENU=TBS/'src/window/screens/summon_menu.c'
LEARNED=TBS/'src/game/game/party.c'

def integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:raise ValueError(f'expected integer {lo}..{hi}')
    return v

def definitions():
    rows=re.findall(r'\.abilityId\s*=\s*(ABILITY_\w+),\s*\.djinnRequired\s*=\s*\{([\d,\s]+)\}',TABLE.read_text())
    if len(rows)!=16:raise ValueError('unsupported summon table')
    out=[]
    for name,raw in rows:
        req=[int(x) for x in raw.split(',') if x.strip()]
        if not 1<=len(req)<=4 or sum(req)==0:raise ValueError('unsupported requirement')
        out.append((name,req+[0]*(4-len(req))))
    return out

def menu_order(mask,standby):
    """Native learned-mask order, affordable summons first in reverse order."""
    integer(mask,0,65535)
    if len(standby)!=4:raise ValueError('four standby counts required')
    for value in standby:integer(value,0,64)
    raw=TABLE.read_text();m=re.search(r'gSummon_OrderList\[16\]\s*=\s*\{([\d,\s]+)\}',raw)
    if not m:raise ValueError('native menu order missing')
    order=[int(x) for x in m[1].split(',') if x.strip()]
    if sorted(order)!=list(range(16)):raise ValueError('native menu order changed')
    if 'for (i = count - 1; i >= 0; i--)' not in MENU.read_text() or 'learnedSummons[i] = SUMMON_END' not in MENU.read_text() or 'if (k != SUMMON_END)' not in MENU.read_text() or '1 << value' not in LEARNED.read_text():raise ValueError('native menu ordering policy changed')
    defs=definitions();learned=[n for n in order if mask&(1<<n)]
    ready=[n for n in learned if all(a>=b for a,b in zip(standby,defs[n][1]))]
    return list(reversed(ready))+[n for n in learned if n not in ready]

def djinn_names():
    """Resolve native element/index slots against Ashfall's EN message catalogue."""
    raw=DJINN_NAMES.read_text()
    raw=raw[raw.index('msgid "01119"'):raw.index('msgid "01199"')]
    rows={int(m[1]):''.join(json.loads(q) for q in m[2].splitlines()) for m in re.finditer(r'^msgid "(\d+)"\nmsgstr ("[^\n]*"(?:\n"[^\n]*")*)',raw,re.M)}
    if not all(i in rows for i in range(1119,1199)):raise ValueError('incomplete Ashfall Djinn catalogue')
    return [rows[i] for i in range(1119,1199)]


def named_entries(entries):
    names=djinn_names()
    return [dict(e,name=names[20*e['element']+e['index']] if e['index']<20 and names[20*e['element']+e['index']] not in ('=','') else None) for e in entries]


def counts(entries,formation):
    result=[0]*4
    for e in entries:
        if e['turns']==-1 and e['unit'] in formation:result[e['element']]+=1
    return result

def recover(entries):
    used=[0]*4
    while (holder:=next((e['unit'] for e in entries if e['turns']==-2),None)) is not None:
        turn=max(2,1+max(e['turns'] for e in entries if e['unit']==holder))
        for e in entries:
            if e['unit']==holder and e['turns']==-2:
                e['turns']=turn;used[e['element']]+=1;turn+=1
    return used

def review(c):
    if set(c)!={'schema','mode','summon','formation','held','recovery','target_ok','battle_continues','boost'} or c['schema']!=1 or c['mode']!='ordinary_party_dispatch':raise ValueError('explicit ordinary party contract required')
    sid=integer(c['summon'],0,15);defs=definitions();ability,required=defs[sid]
    formation=c['formation'];held=c['held'];boost=c['boost']
    if not isinstance(formation,list) or not 1<=len(formation)<=4 or len(set(formation))!=len(formation):raise ValueError('invalid listed party')
    for u in formation:integer(u,0,7)
    for vec in (held,boost):
        if not isinstance(vec,list) or len(vec)!=4:raise ValueError('four elements required')
    for v in held:integer(v,0,64)
    for v in boost:integer(v,0,64)
    if type(c['target_ok']) is not bool or type(c['battle_continues']) is not bool:raise ValueError('explicit observed target and continuation required')
    entries=[];seen=set()
    if not isinstance(c['recovery'],list) or len(c['recovery'])>64:raise ValueError('invalid recovery table')
    for e in c['recovery']:
        if set(e)!={'unit','element','index','turns'}:raise ValueError('invalid recovery entry')
        key=(integer(e['element'],0,3),integer(e['index'],0,63));integer(e['unit'],0,7);integer(e['turns'],-1,62)
        if key in seen or e['turns']==0:raise ValueError('duplicate or inactive recovery entry')
        seen.add(key);entries.append(dict(e))
    if any(sum(e['element']==i for e in entries)>held[i] for i in range(4)):raise ValueError('recovery exceeds held total')
    standby=counts(entries,formation)
    mask=sum(1<<i for i,(_,r) in enumerate(defs) if all(h>=v for h,v in zip(held,r)))
    result='ready' if all(n>=r for n,r in zip(standby,required)) else 'insufficient_standby'
    if not c['target_ok']:result='target_reported'
    consumed=[];remaining=required.copy()
    if result=='ready':
        for e in entries:
            if e['turns']==-1 and e['unit'] in formation and remaining[e['element']]:
                e['turns']=-2;remaining[e['element']]-=1;consumed.append(dict(e))
    dispatched=[dict(e) for e in entries];used=recover(entries);nextboost=boost.copy()
    if c['battle_continues'] and max(used):
        el=used.index(max(used));nextboost[el]=max(nextboost[el],used[el])
    return dict(status='static_pass',scope='ordinary party explicit target result; dispatch and recovery scheduling only',summon=sid,ability=ability,required=required,availability_mask=mask,menu_order=menu_order(mask,standby),standby=standby,result=result,consumed=consumed,consumed_named=named_entries(consumed),after_dispatch=dispatched,after_recovery=entries,used=used,boost=nextboost,sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (TABLE,TURN,END,SETUP,PARTY,IDS,MENU,LEARNED,DJINN_NAMES)})
