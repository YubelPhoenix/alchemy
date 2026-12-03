#!/usr/bin/env python3
"""Host execution of the actual Lalivero resident event, not native UI testing."""
import itertools,re,subprocess,tempfile
from pathlib import Path
from check_story_contract import ROOT,function,scene
from check_weyard_altin_supplies import ordered

def verify():
    lal=scene('lalivero.c');code=function(lal,'Lalivero_WomanAfterVenus')
    ids=sorted(set(re.findall(r'\bMsg\w+',code)));defs='\n'.join(f'#define {m} {i+1}' for i,m in enumerate(ids))
    c='''#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#define FLAG_WEYARD_SARAH_LALIVERO_RELIEF 0
#define FLAG_DARK_SARAH_LALIVERO_FOUGHT 1
#define ACTOR_WOMAN_TRUSTING_FARAN 4
#define ACTOR_LALIVERO_SARAH 9
#define ACTOR_PARTY_LEADER 0
#define FACING_SOUTH 0
int flags, present, starts, ends, msg, writes;
int GameFlag_Get(int f){return (flags>>f)&1;}
void GameFlag_Set(int f){assert(f==0);flags|=1<<f;writes++;}
int Actor_GetById(int a){assert(a==9);return present;}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Actor_FaceActor(int a,int b,int c){assert(present);}
void Actor_FaceDirection(int a,int b,int c){assert(present);}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){printf("%d:%d,",msg,a);}
#define SARAH_SAYS(a,m) do {Event_SetMessageId(m);Event_ShowMessageAndWait(a,0);}while(0)
'''+defs+'\nvoid event(void){'+code+'''\n}
int main(int argc,char**argv){flags=atoi(argv[1]);present=atoi(argv[2]);event();printf("|%d:%d:%d:%d|",flags,writes,starts,ends);event();printf("|%d:%d:%d:%d",flags,writes,starts,ends);return 0;}
'''
    n=0
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'test.c';p.write_text(c);exe=p.with_suffix('');subprocess.run(['cc','-std=c99',str(p),'-o',str(exe)],check=True)
        for witnessed,fought,present in itertools.product((0,1),repeat=3):
            out=subprocess.check_output([str(exe),str(witnessed+2*fought),str(present)],text=True).split('|')
            def parse(s):return [(ids[int(x.split(':')[0])-1],int(x.split(':')[1])) for x in s.strip(',').split(',')]
            base=[('MsgLaliveroTheExplosionInTheVenusRuins',4),('MsgWeyardSarahSearchBoatsWitness',4)]
            suffix=lambda w: [('MsgWeyardSarahLaliveroRepeat',4)] if w else []
            active=not witnessed and not fought and present
            expected=base+([('MsgWeyardSarahLaliveroAsk',4),('MsgWeyardSarahLaliveroGive',9),('MsgWeyardSarahLaliveroAccept',4)] if active else suffix(witnessed))
            flag=int(witnessed or active)+2*fought
            assert parse(out[0])==expected,(witnessed,fought,present,out)
            assert out[1]==f'{flag}:{int(active)}:1:1'
            assert parse(out[2])==base+suffix(flag&1)
            assert out[3]==f'{flag}:{int(active)}:2:2';n+=2
    ordered(code,'MsgLaliveroTheExplosionInTheVenusRuins','MsgWeyardSarahSearchBoatsWitness','FLAG_WEYARD_SARAH_LALIVERO_RELIEF','FLAG_DARK_SARAH_LALIVERO_FOUGHT','Actor_GetById(ACTOR_LALIVERO_SARAH)','MsgWeyardSarahLaliveroAsk','MsgWeyardSarahLaliveroGive','MsgWeyardSarahLaliveroAccept','GameFlag_Set(FLAG_WEYARD_SARAH_LALIVERO_RELIEF)','Event_End();')
    assert 'SARAH_START_BATTLE' not in code
    assert lal.count('EVENT(Lalivero_WomanAfterVenus)')==1
    assert lal.index('MSGNO(MsgWeyardSarahLaliveroThought)')<lal.index('MSGNO(MsgLaliveroIodemOfTolbiDoesntSeemToo)')
    assert 'SARAH_START_BATTLE(3, SceneId_Lalivero)' in function(lal,'Lalivero_TalkToSarah')
    po=(ROOT/'games/tbs/text/en.po').read_text()
    for i,s in enumerate(('Ask','Give','Accept','Repeat','Thought'),11561):
        assert len(re.findall(r'msgctxt "MsgWeyardSarahLalivero'+s+r'"\s+msgid "'+str(i)+r'"',po))==1 and len(re.findall(r'msgid "'+str(i)+r'"',po))==1
    flags=(ROOT/'games/tbs/include/flags.h').read_text();assert len(re.findall(r'^#define FLAG_\w+ 0xa2a\b',flags,re.M))==1
    print(f'Pass28: {n} host-executed talk and repeat cases, speaker, flag, battle independence, Mind Read priority and five message bindings verified. Visual and native runtime acceptance pending.')
if __name__=='__main__':verify()
