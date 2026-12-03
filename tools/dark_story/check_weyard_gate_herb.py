#!/usr/bin/env python3
"""Pass25 host execution of the actual guard event with mocked native UI/inventory.
Does not establish real save persistence, emulator presentation, or natural progression.
"""
import re, subprocess, tempfile
from pathlib import Path
from check_story_contract import ROOT, function, scene
from check_weyard_altin_supplies import ordered

def verify():
    gate=scene('suhalla_gate.c'); body=function(gate,'SuhallaGate_TalkToEastGuard')
    ordered(body,'FLAG_SUHALLA_GATE_ATTACK_SEEN','MsgSuhallaPityColossoVictor','FLAG_WEYARD_GATE_HERB_GIVEN','MsgWeyardGateHerbRepeat','MsgWeyardAshGateMedicineAfter','PartyInventory_FindMember(ITEM_HERB)','MsgWeyardGateHerbAsk','FieldMessage_ShowAtActor','Event_AskYesNoWithActorAnimation','PartyInventory_FindMember(ITEM_HERB)','PartyInventory_Remove(ITEM_HERB)','GameFlag_Set(FLAG_WEYARD_GATE_HERB_GIVEN)','MsgWeyardGateHerbThanks','MsgWeyardGateHerbDecline','MsgWeyardGateHerbAbsent','MsgSuhallaWantGoBabi','Event_End();')
    assert body.count('PartyInventory_Remove(ITEM_HERB)')==1
    assert not any(x in body for x in ('Field_RequestBattle','MapGrid_Copy','Event_SetExitRequest','Actor_WalkTo'))
    ordered(gate,'ACTOR_EAST_GUARD, FLAG_SUHALLA_GATE_ATTACK_SEEN, MSGNO(MsgSuhallaSeeColossoNextYear)','ACTOR_EAST_GUARD, IF_FLAG_SET(FLAG_WEYARD_GATE_HERB_GIVEN), MSGNO(MsgWeyardGateHerbThought)','ACTOR_EAST_GUARD, CONDITION_ALWAYS, MSGNO(MsgSuhallaSurvivedAttack)')
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert re.findall(r'^#define\s+(\w+)\s+0x[aA]28\b',flags,re.M)==['FLAG_WEYARD_GATE_HERB_GIVEN']
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('Ask','Thanks','Decline','Absent','Repeat','Thought'),11538):
        m=re.search(r'msgctxt "MsgWeyardGateHerb'+n+r'"\s+msgid "'+str(i)+r'"\s+msgstr "([^"\n]+)"',po);assert m,n
        assert len(re.findall(r'msgid "'+str(i)+r'"',po))==1
        assert m[1].endswith('{end_now}' if n=='Ask' else '{end_wait}')
    # Execute exact C function, including preattack fallback. Host mock mirrors
    # native yes=0 and PartyInventory_Remove's one-item contract; no actual GBA.
    ids=sorted(set(re.findall(r'\bMsg\w+',body)))
    defs='\n'.join(f'#define {m} {i+10}' for i,m in enumerate(ids))
    code=r'''
#include <stdio.h>
#include <stdlib.h>
#define FLAG_SUHALLA_GATE_ATTACK_SEEN 0
#define FLAG_WEYARD_GATE_HERB_GIVEN 1
#define ACTOR_EAST_GUARD 1
#define ACTOR_PARTY_LEADER 0
#define ITEM_HERB 1
#define ANIM_SHAKE_HEAD 4
typedef int s32;
int attack,given,herbs,answer,asks,removes,starts,ends;
struct { int message; } field,*gFieldWork=&field;
int GameFlag_Get(int f){return f==0?attack:given;}
void GameFlag_Set(int f){if(f!=1)abort();given=1;}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Event_SetMessageId(int m){field.message=m;}
void Event_ShowMessageAndWait(int a,int b){printf("%d,",field.message);field.message++;}
void FieldMessage_ShowAtActor(int a,int b){printf("%d,",field.message);}
int Event_AskYesNoWithActorAnimation(int a,int b){asks++;return answer;}
void Actor_SetAnimationAndWait(int a,int b){}
int PartyInventory_FindMember(int i){return herbs>0?0:-1;}
int PartyInventory_Remove(int i){if(herbs<=0)abort();herbs--;removes++;return 0;}
'''+defs+'\nvoid event(void){'+body+'}\n'+r'''
int main(int argc,char**argv){attack=atoi(argv[1]);given=atoi(argv[2]);herbs=atoi(argv[3]);answer=atoi(argv[4]);event();printf("|%d,%d,%d,%d,%d,%d\n",given,herbs,asks,removes,starts,ends);return 0;}
'''
    cases=0
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'event.c';p.write_text(code);exe=p.with_suffix('');subprocess.run(['cc','-std=c99',str(p),'-o',str(exe)],check=True)
        for attack in (0,1):
            for given in (0,1):
                for herbs in (0,1,3):
                    for ans in (0,1):
                        out=subprocess.check_output([str(exe),str(attack),str(given),str(herbs),str(ans)],text=True);msgs,result=out.split('|');actual=tuple(map(int,result.strip().split(',')))
                        donate=int(attack and not given and herbs>0 and ans==0);ask=int(not attack or (not given and herbs>0));assert actual==(given or donate,herbs-donate,ask,donate,1,1),(attack,given,herbs,ans,actual)
                        if attack:
                            expected='Repeat' if given else 'Absent' if herbs==0 else 'Thanks' if donate else 'Decline'; assert ids.index('MsgWeyardGateHerb'+expected)+10 in map(int,msgs.strip(',').split(','))
                        cases+=1
    print(f'Pass25: {cases} host-executed guard branch cases; one-item donation, refusal, no-stock, repeat, preattack route, event closure, six message bindings and static Mind Read priority verified. GBA UI and persistence remain pending.')
if __name__=='__main__':verify()
