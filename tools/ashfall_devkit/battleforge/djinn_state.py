"""Source-backed ordinary Ashfall Djinn command state (not damage/class math)."""
import hashlib,re
from summon_state import TBS,djinn_names,integer,TURN,END,IDS,DJINN_NAMES
TABLE=TBS/'src/game/djinn_table.c'
ABILITIES=TBS/'src/game/abilities.c'
DJINN=TBS/'src/game/game/djinn.c'

def catalogue():
    rows=[r for r in re.findall(r'\{([^{}]+)\}',TABLE.read_text()) if '.abilityId' in r]
    names=djinn_names()
    if len(rows)!=80:raise ValueError('native table changed')
    first=int(re.search(r'ABILITY_DJINNI_FIRST\s*=\s*(0x[0-9a-fA-F]+)',IDS.read_text())[1],16)
    abilities=top_rows(ABILITIES)
    if len(abilities)<=max(first,540):raise ValueError('native ability table is short')   # new abilities are appended; the ids below them do not move
    out=[]
    for i,r in enumerate(rows):
        fields=dict(re.findall(r'\.(\w+)\s*=\s*(\w+)',r));a=fields.pop('abilityId');ability=first if a=='ABILITY_DJINNI_FIRST' else int(a,0)
        if set(fields)-{'hp','pp','atk','def','agi','luck'}:raise ValueError('unknown bonus')
        if names[i] not in ('=',''):out.append(dict(element=i//20,index=i%20,name=names[i],ability=ability,ability_fields=dict(re.findall(r'\.(\w+)\s*=\s*([^,\n]+)',abilities[ability])),bonuses={k:int(fields.get(k,0)) for k in ('hp','pp','atk','def','agi','luck')}))
    return out

def review(c):
    if set(c)!={'schema','unit','element','index','held','set','recovery','target_ok'} or c['schema']!=1:raise ValueError('ordinary command contract required')
    u=integer(c['unit'],0,7);e=integer(c['element'],0,3);i=integer(c['index'],0,19)
    row=next((x for x in catalogue() if (x['element'],x['index'])==(e,i)),None)
    if row is None:raise ValueError('unnamed slot')
    held=integer(c['held'],0,(1<<20)-1);active=integer(c['set'],0,(1<<20)-1);bit=1<<i
    if active&~held or held.bit_count()>10 or not held&bit or type(c['target_ok']) is not bool:raise ValueError('invalid ownership or target result')
    entries=[];seen=set()
    if not isinstance(c['recovery'],list) or len(c['recovery'])>64:raise ValueError('invalid table')
    for x in c['recovery']:
        if set(x)!={'element','index','unit','turns'}:raise ValueError('invalid entry')
        key=(integer(x['element'],0,3),integer(x['index'],0,19));integer(x['unit'],0,7);integer(x['turns'],-2,62)
        if key in seen:raise ValueError('duplicate entry')
        seen.add(key);entries.append(dict(x))
    entry=next((x for x in entries if (x['element'],x['index'])==(e,i)),None)
    if entry and entry['unit']!=u or active&bit and entry:raise ValueError('inconsistent recovery')
    if 'Djinn_PutOnStandbyFar(unitId' not in END.read_text() or 'DjinnRecovery_AddStandbyFar(request->unitId' not in TURN.read_text() or 'Unit_UpdateClass(unitId)' not in DJINN.read_text():raise ValueError('native policy changed')
    after=active;result='reported';expected=entries.copy()
    if active&bit:
        if c['target_ok']:
            if len(entries)==64:raise ValueError('table full')
            result='unleash';after&=~bit;expected.append(dict(element=e,index=i,unit=u,turns=-1))
    elif entry is None or entry['turns'] in (-1,0):
        result='set';after|=bit;expected=[x for x in entries if x is not entry]
    return dict(status='static_pass',scope='ordinary command state at turn end; explicit target result; no damage or class prediction',djinn=row,result=result,set_after=after,count_after=after.bit_count(),recovery_after=expected,sources={str(p.relative_to(TBS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (TABLE,ABILITIES,DJINN,TURN,END,IDS,DJINN_NAMES)})

CLASSES=TBS/'src/game/classes.c'
ELEMENTS=TBS/'src/game/element_table.c'
CHARACTERS=TBS/'src/game/chars.c'
CLASS_RUNTIME=TBS/'src/game/game/classes.c'

def top_rows(p):
    raw=re.sub(r'/\*.*?\*/|//[^\n]*','',p.read_text(),flags=re.S)
    raw=raw[raw.index('[] = {')+5:];depth=0;rows=[]
    for i,c in enumerate(raw):
        if c=='{':
            if depth==1:start=i
            depth+=1
        elif c=='}':
            depth-=1
            if depth==1:rows.append(raw[start:i+1])
            if depth==0:return rows
    raise ValueError('unterminated native table')

def class_for(character,counts,childhood=False):
    character=integer(character,0,7)
    if not isinstance(counts,list) or len(counts)!=4:raise ValueError('four set counts required')
    for n in counts:integer(n,0,10)
    if type(childhood) is not bool:raise ValueError('explicit childhood flag required')
    chars=top_rows(CHARACTERS);rows=top_rows(CLASSES)
    if len(chars)!=8 or len(rows)!=203:raise ValueError('native table count changed')
    def vector(raw,key):
        m=re.search(r'\.'+key+r'\s*=\s*\{([\d,\s]+)\}',raw);v=[int(x) for x in m[1].split(',') if x.strip()] if m else []
        if len(v)>4:raise ValueError('invalid element vector')
        return v+[0]*(4-len(v))
    levels=[b+10*n for b,n in zip(vector(chars[character],'elementBonus'),counts)]
    series_values=[int(x) for x in re.search(r'gClass_SeriesByElements\[\]\s*=\s*\{([\d,\s]+)\}',ELEMENTS.read_text())[1].split(',') if x.strip()]
    if len(series_values)!=16 or 'for (i = 202; i >= 0; i--)' not in CLASS_RUNTIME.read_text():raise ValueError('native class policy changed')
    primary=max(range(4),key=levels.__getitem__);secondary=max((i for i in range(4) if i!=primary),key=levels.__getitem__)
    series=series_values[primary*4+(secondary if levels[secondary]>9 else primary)]
    result=0
    for i in range(202,-1,-1):
        m=re.search(r'\.series\s*=\s*(\d+)',rows[i]);s=int(m[1]) if m else 0
        if s==series and all(a>=10*b for a,b in zip(levels,vector(rows[i],'required'))):result=i;break
    if childhood and character in (0,1):result=200+character
    if character==5:result=202
    return dict(class_id=result,levels=levels,series=series,sources={str(p.relative_to(TBS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (CLASSES,ELEMENTS,CHARACTERS,CLASS_RUNTIME)})
