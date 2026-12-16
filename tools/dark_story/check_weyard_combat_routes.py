#!/usr/bin/env python3
"""Read-only source check of existing Ashfall scripted encounter routes.
No proof of battle balance, gameplay, victory, defeat, or save acceptance.
"""
import json, re
from pathlib import Path
root = Path(__file__).resolve().parents[2] / 'games/tbs'
def read(p): return (root/p).read_text()
def array(p, symbol):
    s = re.sub(r'//[^\n]*|/\*.*?\*/', '', read(p), flags=re.S)
    s = re.search(r'\b'+symbol+r'\s*\[[^]]*\]\s*=\s*\{',s)
    # Read again to retain the actual contents after the match.
    t = re.sub(r'//[^\n]*|/\*.*?\*/', '', read(p), flags=re.S)[s.end():]
    rows=[]; depth=0; start=None
    for i,c in enumerate(t):
        if c=='{':
            if depth==0: start=i
            depth+=1
        elif c=='}':
            if depth==0: break
            depth-=1
            if depth==0: rows.append(t[start:i+1])
    return rows
def field(row,name):
    m=re.search(r'\.'+name+r'\s*=\s*\{([^}]+)\}',row)
    assert m, name
    return [v.strip() for v in m.group(1).split(',') if v.strip()]
def scalar(row,name):
    m=re.search(r'\.'+name+r'\s*=\s*(\d+)\b',row)
    assert m,name
    return int(m.group(1))
# Resolve only literal constants from the authoritative campaign header.
constants = {name: int(value) for name,value in re.findall(r'^#define\s+((?:ENEMY_ROW|FORMATION)_\w+)\s+(\d+)\s*$', read('include/heart_campaign.h'), re.M)}
constants['ENEMY_ROW_AJA'] = 168 # separately declared in the native Aja header
def number(value):
    return int(value) if value.isdecimal() else constants[value]
zones=array('src/overworld/encounter_zones.c','gEncounterZones')
formations=array('src/battle/formations.c','gFormations')
enemies=array('src/game/enemies.c','gEnemy_Definitions')
# Zone indices are fixed by the native enum. Test the actual slot -> formation -> enemy row.
assert field(zones[105],'enemies')==['382','383','FORMATION_KEGARE_CAMPAIGN','FORMATION_HEART_CAMPAIGN','386','387','FORMATION_MYSTERY_CAMPAIGN','389']
assert field(formations[384],'memberIds')==['104']
assert field(formations[394],'memberIds')==['ENEMY_ROW_KEGARE_CAMPAIGN']
assert field(formations[385],'memberIds')==['101']
assert field(formations[388],'memberIds')==['164']
assert field(formations[395],'memberIds')==['ENEMY_ROW_MYSTERY_CAMPAIGN']
assert field(formations[393],'memberIds')==['ENEMY_ROW_HEART_CAMPAIGN']
assert field(formations[389],'memberIds')==['152','165']
assert field(zones[109],'enemies')==['392']
assert scalar(enemies[168],'hp')>0
routes=[('Sarah','kalay.c',105,1,383,[135]),('Kegare (Lalivero campaign)','lalivero.c',105,2,394,[170]),('Heart (Suhalla campaign)','suhalla_desert.c',105,3,393,[169]),('Ash Jenna (Vale)','vale.c',105,4,386,[92]),('Ash Jenna (Suhalla Gate)','suhalla_gate.c',105,5,387,[0]),('???','venus_lighthouse.c',105,6,395,[171]),('??? and ??? Heart','umbral_rift.c',105,7,389,[152,165]),('Aja','alderwatch_events.inc',109,0,392,[168]),('Ash Jenna hirelings','bilibin.c',111,0,397,[111,112])]
# Golem exists in native tables but is NOT a linked playable encounter.
assert field(zones[110],'enemies')==['FORMATION_SURVEY_GOLEM']
assert field(formations[396],'memberIds')==['ENEMY_ROW_SURVEY_GOLEM']
report=[]
for label,scene,z,slot,formation,rows in routes:
    table=field(zones[z],'enemies'); assert number(table[slot])==formation
    members=[number(x) for x in field(formations[formation],'memberIds')]
    assert rows==members, (label,rows,members)
    enum={109:'ENCOUNTER_ZONE_ALDERWATCH_AJA',111:'ENCOUNTER_ZONE_ASH_BARRICADE_AMBUSH',105:'ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI'}[z]
    assert re.search(r'Field_RequestBattleFromEncounterTable\(\s*'+enum+r'\s*,\s*'+str(slot)+r'\s*\)',(read('include/sarah_fight.h') if label=='Sarah' else read('src/scene/'+scene))),scene
    report.append(dict(name=label,source=scene,zone=z,slot=slot,formation=formation,enemies=[dict(row=r,**{k:scalar(enemies[r],k) for k in ('level','hp','atk','def','agi','turns')}) for r in rows]))
for stage,scene in [(0,'vault'),(1,'kalay'),(2,'tolbi'),(3,'lalivero')]:
    assert re.search(r'SARAH_START_BATTLE\('+str(stage)+r'\s*,',read('src/scene/'+scene+'.c'))
assert 'SARAH_FORMATION 383' in read('include/sarah_fight.h')
assert field(formations[383],'memberIds')==['135']
stages=array('include/sarah_stage.h','gSarahStages')
assert len(stages)==4
stats=[]
for i,row in enumerate(stages):
    nums=re.match(r'\{\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,',row)
    assert nums
    stats.append(dict(stage=i,**dict(zip(('level','turns','hp','atk','def','agi','luck','coins','experience'),map(int,nums.groups())))))
assert all(a['hp']<b['hp'] for a,b in zip(stats,stats[1:]))
print(json.dumps(dict(scope='Source-only encounter routing and base stat inventory; Sarah stages replace row 135 stats at runtime. No balance or native gameplay acceptance.',routes=report,sarahStages=stats,detachedGolem=dict(zone=110,slot=0,formation=396,row=172,**{k:scalar(enemies[172],k) for k in ('level','hp','atk','def','agi','turns')})),indent=2))
