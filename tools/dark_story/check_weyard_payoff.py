#!/usr/bin/env python3
"""Pass26: execute actual conditional dialogue blocks on host, with mocked message APIs."""
import re,subprocess,tempfile,itertools
from pathlib import Path
from check_story_contract import ROOT,function,scene
from check_weyard_altin_supplies import ordered

def block(s,start,end):
    a=s.index(start);b=s.index(end,a);return s[a:b]

def run(code,flags,expected):
    ids=sorted(set(re.findall(r'\bMsg\w+',code)));defs='\n'.join(f'#define {m} {i+1}' for i,m in enumerate(ids));fdefs='\n'.join(f'#define {f} {i}' for i,f in enumerate(flags))
    src='''#include <stdio.h>
#include <stdlib.h>
int bits;
int GameFlag_Get(int f){return (bits>>f)&1;}
#define ACTOR_PARTY_LEADER 0
#define ACTOR_LALIVERO_ASH_JENNA 1
#define ACTOR_MIA 2
int actor=3;
void Event_SetMessageId(int m){printf("%d,",m);}
void Event_ShowMessageThenWait(int a,int b,int c){}
/* Round 63 (642a638676) frames Kegare's lines; this harness checks message order only, so the speaker passes through. */
int framed;
int Lalivero_KegareSpeaker(int speaker,int f){return speaker;}
void BabiLighthouse_MysterySays(void){}
void BabiLighthouse_IsaacAnswers(void){}
'''+defs+'\n'+fdefs+'\nint main(int argc,char**argv){bits=atoi(argv[1]);'+code+'\nreturn 0;}\n'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'test.c';p.write_text(src);exe=p.with_suffix('');subprocess.run(['cc','-std=c99',str(p),'-o',str(exe)],check=True)
        for b in itertools.product((False,True),repeat=len(flags)):
            val=sum(v<<i for i,v in enumerate(b));out=subprocess.check_output([str(exe),str(val)],text=True);actual=[ids[int(n)-1] for n in out.strip(',').split(',') if n];assert actual==expected(*b),(b,actual,expected(*b))
    return 2**len(flags)

def verify():
    lal=scene('lalivero.c');ash=function(lal,'Lalivero_TalkToAshJenna');keg=function(lal,'Lalivero_TalkToKegare');m=function(scene('babi_lighthouse.c'),'BabiLighthouse_TalkToMysteryLeader')
    ac=block(ash,'  if (GameFlag_Get(FLAG_DARK_ASH_GATE_FOUGHT))','  Event_SetMessageId(MsgDarkLaliveroAshJenna);')
    kc=block(keg,'  if (GameFlag_Get(FLAG_WEYARD_MIA_DOUBLE_WITNESSED))','    Event_SetMessageId((GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY) ||')
    mc=block(m,'  if (GameFlag_Get(FLAG_DARK_HEART_MET)','  Event_SetMessageId(MsgDarkMystery07);')
    sc=block(m,'  if (GameFlag_Get(FLAG_WEYARD_TUNNEL_SURVEY))','  othersKnown =')
    cases=run(ac,['FLAG_DARK_ASH_GATE_FOUGHT','FLAG_WEYARD_GATE_HERB_GIVEN'],lambda fought,given:(['MsgWeyardAshIsaacMedicine','MsgWeyardAshMedicineAnswer'] if fought else [])+(['MsgWeyardAshReliefIsaac','MsgWeyardAshReliefJenna','MsgWeyardAshReliefAnswer'] if given else []))
    cases+=run(kc,['FLAG_WEYARD_MIA_DOUBLE_WITNESSED','FLAG_WEYARD_KEGARE_ALTIN_WITNESSED','FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES'],lambda kal,alt,med:(['MsgWeyardKegareLaliveroRecall'] if kal else [])+(['MsgWeyardKegareAltinMia','MsgWeyardKegareAltinAnswer'] if alt else [])+(['MsgWeyardKegareMedicineMia','MsgWeyardKegareMedicineAnswer'] if med else []))
    cases+=run(mc,['FLAG_DARK_HEART_MET','FLAG_DARK_HEART_BEATEN','FLAG_WEYARD_PAIR_EARLY'],lambda met,beat,early:['MsgDarkMystery04'] if met or beat else ['MsgWeyardMysteryHeartEarly','MsgWeyardMysteryIsaacEarly','MsgWeyardMysteryHeartExplain'] if early else ['MsgDarkMysteryHeartUnknown','MsgDarkMysteryMatthewUnknown','MsgDarkMysteryHeartExplains'])
    cases+=run(sc,['FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_FRAGMENT_WITNESSED'],lambda survey,fragment:(['MsgWeyardMysterySurveyIsaac','MsgWeyardMysterySurveyAnswer']+(['MsgWeyardFragmentRecall','MsgWeyardFragmentResult'] if fragment else [])) if survey else [])
    ordered(ash,'MsgDarkLaliveroAshStrangers','FLAG_DARK_ASH_GATE_FOUGHT','FLAG_WEYARD_GATE_HERB_GIVEN','MsgDarkLaliveroAshJenna','AshWarp_Out','GameFlag_Set(FLAG_DARK_ASH_JENNA_LALIVERO)','Event_End();')
    ordered(keg,'FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES','MsgDarkKegareMiaRefutes','FLAG_DARK_KEGARE_PENDING','Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 2)','Event_End();')
    ordered(m,'MsgDarkMystery07','FLAG_WEYARD_TUNNEL_SURVEY','othersKnown =','MsgDarkMystery12','MsgDarkMysteryGaretBound','Party_RemoveMember(GARET)','Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 6)')
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,n in enumerate(('AshReliefIsaac','AshReliefJenna','AshReliefAnswer','KegareMedicineMia','KegareMedicineAnswer','MysteryHeartEarly','MysteryIsaacEarly','MysteryHeartExplain','MysterySurveyIsaac','MysterySurveyAnswer'),11544):
        assert len(re.findall(r'msgctxt "MsgWeyard'+n+r'"\s+msgid "'+str(i)+r'"',po))==1 and len(re.findall(r'msgid "'+str(i)+r'"',po))==1,n
    print(f'Pass26: {cases} host-executed callback/recognition cases, ten message bindings and original scene closure/battle order checked. Native runtime and visual acceptance pending.')
if __name__=='__main__':verify()
