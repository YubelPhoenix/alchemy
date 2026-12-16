#!/usr/bin/env python3
"""Host execution of optional Tolbi event, not GBA acceptance."""
import re, subprocess, tempfile
from pathlib import Path
from check_story_contract import ROOT, function, scene

def verify():
    tol=scene('tolbi.c');code=function(tol,'Tolbi_ExcitedManAfterColosso');near=re.search(r'static s32 Tolbi_AshLeadNear\(.*?\n}',tol,re.S).group()
    ids=sorted(set(re.findall(r'\bMsg\w+',code)))
    flags=['FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD','FLAG_COLOSSO_OVER','FLAG_DARK_FINALE_DONE','FLAG_DARK_ASH_JENNA_TOLBI']
    defs='\n'.join(f'#define {m} {i+1}' for i,m in enumerate(ids))+'\n'+'\n'.join(f'#define {f} {i}' for i,f in enumerate(flags))
    c='''#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
typedef int s32;
struct Coord { struct { int pixel; } part; };
struct Actor { struct Coord x,z; int layer,groundHeight; };
#define ACTOR_TOLBI_ASH_JENNA 9
#define ACTOR_TOLBI_EXCITED_YOUNG_MAN 4
#define ACTOR_PARTY_LEADER 0
#define ACTOR_GARET 1
#define FACING_SOUTH 0
#define PIXELS(n) ((n) * 65536)
int flags,mode,starts,ends,msg,writes;
struct Actor actors[10];
int GameFlag_Get(int f){return (flags>>f)&1;}
void GameFlag_Set(int f){assert(f==0);flags|=1<<f;writes++;}
struct Actor *Actor_GetById(int a){if(mode==1 && a==9)return NULL;if(mode==6 && a==4)return NULL;if(mode==7 && a==0)return NULL;return &actors[a];}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Actor_FaceActor(int a,int b,int c){assert(mode==0||mode==8||mode==9||mode==11);}
void Actor_FaceDirection(int a,int b,int c){assert(mode==0||mode==8||mode==9||mode==11);}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){printf("%d:%d,",msg,a);}
'''+defs+'\n'+near+'\nvoid event(void){'+code+'''
}
int main(int argc,char**argv){flags=atoi(argv[1]);mode=atoi(argv[2]);actors[9].x.part.pixel=232;actors[9].z.part.pixel=256;actors[9].groundHeight=PIXELS(8);actors[4]=actors[9];actors[4].x.part.pixel+=32;actors[4].z.part.pixel+=8;actors[4].groundHeight=0;actors[0]=actors[4];actors[0].x.part.pixel=248;
if(mode==2)actors[4].x.part.pixel+=33;
if(mode==3)actors[0].z.part.pixel+=41;
if(mode==4)actors[4].layer=1;
if(mode==5)actors[0].groundHeight=-1;
if(mode==8){actors[4].x.part.pixel+=32;actors[0].z.part.pixel-=56;}
if(mode==9){actors[4].groundHeight=PIXELS(16);actors[0].groundHeight=PIXELS(8);}
if(mode==10)actors[4].groundHeight=PIXELS(16)+1;
if(mode==11){actors[9].groundHeight=0;actors[4].groundHeight=PIXELS(8);actors[0].groundHeight=PIXELS(8);}
if(mode==12){actors[9].groundHeight=0;actors[4].groundHeight=PIXELS(8)+1;}
event();printf("|%d:%d:%d:%d|",flags,writes,starts,ends);event();printf("|%d:%d:%d:%d",flags,writes,starts,ends);return 0;}
'''
    base=[('MsgTolbiWellThisYearsColossoHasEnded',4)];extra=[('MsgWeyardAshLead'+k,a) for k,a in [('Man',4),('Bait',9),('Garet',1),('Doubt',4),('Reveal',9),('Isaac',0),('Regret',4)]];n=0
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'test.c';p.write_text(c);exe=p.with_suffix('');subprocess.run(['cc','-std=c99',str(p),'-o',str(exe)],check=True)
        for bits in range(16):
            for mode in range(13):
                out=subprocess.check_output([str(exe),str(bits),str(mode)],text=True).split('|')
                def parse(s):return [(ids[int(x.split(':')[0])-1],int(x.split(':')[1])) for x in s.strip(',').split(',')]
                active=bits==6 and mode in (0,8,9,11);new=bits|int(active)
                def repeat(b):return [('MsgWeyardAshLeadRepeat',4)] if b&1 else []
                assert parse(out[0])==base+(extra if active else repeat(bits)),(bits,mode,out)
                assert out[1]==f'{new}:{int(active)}:1:1';assert parse(out[2])==base+repeat(new);assert out[3]==f'{new}:{int(active)}:2:2';n+=2
    assert tol.count('EVENT(Tolbi_ExcitedManAfterColosso)')==1
    assert tol.index('MSGNO(MsgWeyardAshLeadThought)')<tol.index('MSGNO(MsgTolbiTheSpectatorsHaveAllLeftSo)')
    assert 'Field_RequestBattle' not in code and 'Actor_SetPosition' not in code
    assert 'GameFlag_Set(FLAG_DARK_ASH_JENNA_TOLBI)' in function(tol,'Tolbi_MeetAshJenna')
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,name in enumerate(('Man','Bait','Garet','Doubt','Reveal','Isaac','Regret','Repeat','Thought'),11577):
        assert len(re.findall(r'msgctxt "MsgWeyardAshLead'+name+r'"\s+msgid "'+str(i)+'"',po))==1 and len(re.findall(r'msgid "'+str(i)+'"',po))==1
    assert len(re.findall(r'^#define FLAG_\w+ 0xa2c\b',(ROOT/'games/tbs/include/flags.h').read_text(),re.M))==1
    print(f'Pass31: {n} host-executed initial/repeat event cases; nine unique messages and Mind Read priority verified. GBA movement, UI and persistence not tested.')
if __name__=='__main__':verify()
