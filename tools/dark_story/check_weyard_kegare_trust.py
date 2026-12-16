#!/usr/bin/env python3
"""Execute the candidate's actual optional scene and proximity logic with mocked APIs."""
import re,subprocess,tempfile,itertools
from pathlib import Path
from check_story_contract import ROOT,function,scene
from check_weyard_altin_supplies import ordered
from check_weyard_payoff import run,block

def verify():
    lal=scene('lalivero.c');code=function(lal,'Lalivero_OldManAfterVenus');near=re.search(r'static s32 Lalivero_KegareNear\(.*?\n}',lal,re.S).group()
    ids=sorted(set(re.findall(r'\bMsg\w+',code)));flags=['FLAG_WEYARD_KEGARE_LALIVERO_TRUST','FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED','FLAG_COLOSSO_OVER','FLAG_MIA_JOINED_PARTY','FLAG_DARK_KEGARE_MET','FLAG_DARK_KEGARE_BEATEN','FLAG_DARK_KEGARE_PENDING','FLAG_DARK_KEGARE_WON','FLAG_WEYARD_KEGARE_NAME_SHARED','MIA','IVAN'];defs='\n'.join(f'#define {m} {i+1}' for i,m in enumerate(ids))+'\n'+'\n'.join(f'#define {f} {i}' for i,f in enumerate(flags))
    c='''#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
typedef int s32;
struct Coord { struct { int pixel; } part; };
struct Actor { struct Coord x,z; int layer,groundHeight; };
#define ACTOR_KEGARE_AFTER_VENUS 9
#define ACTOR_OLD_MAN_RUMBLING_WARNING 4
#define ACTOR_PARTY_LEADER 0
#define ACTOR_MIA 1
#define ACTOR_IVAN 2
#define EMOTE_IN_FRONT 1
#define EMOTE_QUESTION 2
#define FACING_SOUTH 0
#define FLAG_IN_PARTY(member) (member)
int flags,mode,starts,ends,msg,writes;
struct Actor actors[10];
int GameFlag_Get(int f){return (flags>>f)&1;}
void GameFlag_Set(int f){assert(f==0||f==8);flags|=1<<f;writes++;}
struct Actor *Actor_GetById(int a){if(mode==1 && a==9)return NULL;if(mode==6 && a==4)return NULL;if(mode==7 && a==0)return NULL;return &actors[a];}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Actor_FaceActor(int a,int b,int c){assert(mode==0||mode==8);}
void Actor_FaceDirection(int a,int b,int c){assert(mode==0||mode==8);}
void Actor_ShowEmote(int a,int b,int c){assert(a==4);}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){printf("%d:%d,",msg,a);}
'''+defs+'\n'+near+'\nvoid event(void){'+code+'''\n}
int main(int argc,char**argv){flags=atoi(argv[1]);mode=atoi(argv[2]);actors[9].x.part.pixel=392;actors[9].z.part.pixel=312;actors[4]=actors[9];actors[4].x.part.pixel+=48;actors[0]=actors[4];
if(mode==2)actors[4].x.part.pixel+=25;
if(mode==3)actors[0].z.part.pixel+=49;
if(mode==4)actors[4].layer=1;
if(mode==5)actors[0].groundHeight=1;
if(mode==8){actors[4].x.part.pixel+=24;actors[0].z.part.pixel-=48;}
event();printf("|%d:%d:%d:%d|",flags,writes,starts,ends);event();printf("|%d:%d:%d:%d",flags,writes,starts,ends);return 0;}
'''
    base=[('MsgLaliveroThePeninsulaBehindVenusLighthouseIs',4)];extra=[('MsgWeyardKegareTrust'+k,a) for k,a in [('Man',4),('Claim',9),('Mia',1),('Doubt',4),('Answer',9),('Ivan',2),('Refusal',9)]];n=0
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'test.c';p.write_text(c);exe=p.with_suffix('');subprocess.run(['cc','-std=c99',str(p),'-o',str(exe)],check=True)
        # Sweep all original flag permutations with both party members present,
        # then explicitly exercise missing members and remembered-name paths.
        cases={(bits|1536,mode) for bits in range(256) for mode in range(9)}
        cases.update((bits,mode) for bits in (14,14|512,14|1024,143,143|512,143|1024,143|1536,143|256|1536,1|256) for mode in range(9))
        for bits,mode in sorted(cases):
            out=subprocess.check_output([str(exe),str(bits),str(mode)],text=True).split('|')
            def parse(s):return [(ids[int(x.split(':')[0])-1],int(x.split(':')[1])) for x in s.strip(',').split(',')]
            def expected(b):
                if b&1:
                    if b&256:return [('MsgWeyardKegareNameRemembered',4)],b,0
                    lines=[('MsgWeyardKegareTrustAfterWin' if b&128 else 'MsgWeyardKegareTrustRepeat',4)]
                    if b&128 and b&8 and b&512:
                        return lines+[('MsgWeyardKegareNameMia',1),('MsgWeyardKegareNameMan',4)],b|256,1
                    return lines,b,0
                if b&255==14 and b&1536==1536 and mode in (0,8):return extra,b|1,1
                return [],b,0
            lines,new,w=expected(bits)
            assert parse(out[0])==base+lines,(bits,mode,out)
            assert out[1]==f'{new}:{w}:1:1'
            lines,final,w2=expected(new)
            assert parse(out[2])==base+lines,(bits,mode,out)
            assert out[3]==f'{final}:{w+w2}:2:2';n+=2
    k=function(lal,'Lalivero_TalkToKegare');intro=block(k,'  if (GameFlag_Get(FLAG_WEYARD_KEGARE_EARLY))','    // The earlier disguise was witnessed');r=run(intro,['FLAG_WEYARD_KEGARE_EARLY','FLAG_WEYARD_KEGARE_LALIVERO_TRUST'],lambda early,trust:['MsgWeyardKegareReunionOpening','MsgWeyardKegareReunionForest'] if early else ['MsgWeyardKegareTrustBattle'] if trust else ['MsgDarkKegareRise','MsgDarkKegareIsaac'])
    assert 'Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI, 2)' in k and 'Field_RequestBattle' not in code
    assert lal.count('EVENT(Lalivero_OldManAfterVenus)')==1 and lal.index('MSGNO(MsgWeyardKegareTrustThought)')<lal.index('MSGNO(MsgLaliveroTheOceanIsSoRoughSince)')
    po=(ROOT/'games/tbs/text/en.po').read_text();names=('Man','Claim','Mia','Doubt','Answer','Ivan','Refusal','Repeat','AfterWin','Thought','Battle')
    for i,name in enumerate(names,11566):assert len(re.findall(r'msgctxt "MsgWeyardKegareTrust'+name+r'"\s+msgid "'+str(i)+'"',po))==1 and len(re.findall(r'msgid "'+str(i)+'"',po))==1
    assert len(re.findall(r'^#define FLAG_\w+ 0xa2b\b',(ROOT/'games/tbs/include/flags.h').read_text(),re.M))==1
    print(f'Pass29: {n} host-executed talk/repeat cases across flag and proximity permutations; {r} battle-introduction branches; 11 message bindings and Mind Read priority verified. Native UI/movement not tested.')
if __name__=='__main__':verify()
