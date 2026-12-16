#!/usr/bin/env python3
"""Pass 154 host execution of actual event bodies; not GBA acceptance."""
import re
import subprocess
import tempfile
from pathlib import Path
from check_story_contract import ROOT, function
from render_maps import parse_grid

SCENE = ROOT / 'games/tbs/src/scene/bilibin.c'
source = SCENE.read_text()
names = ['Bilibin_AshAmbushActive', 'Bilibin_AshAmbush', 'Bilibin_AshAmbushAftermath']
# Execute extracted native bodies rather than a separately reimplemented model.
funcs = '\n'.join(('static int ' if i == 0 else 'static void ') + name + '(void) {' + function(source, name) + '}' for i,name in enumerate(names))
messages = sorted(set(re.findall(r'\bMsgWeyardAshAmbush\w+', funcs)))
assert len(messages) == 7
msgdefs = '\n'.join(f'#define {name} {i+1}' for i,name in enumerate(messages))
prelude = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define s32 intptr_t
#define FLAG_WEYARD_ASH_EARLY 1
#define FLAG_SATUROS_BEATEN_AT_MERCURY 2
#define FLAG_WEYARD_ASH_AMBUSH_DONE 4
#define FLAG_WEYARD_ASH_AMBUSH_PENDING 8
#define FLAG_KEEP_PARTY_POSITION 16
#define FORMATION_ASH_BARRICADE_AMBUSH 397
#define ACTOR_PARTY_LEADER 0
#define ACTOR_BARRICADE_ASH_HIRELING 1
#define ACTOR_BARRICADE_ASH_CHIEF 2
#define ACTOR_BARRICADE_ASH_JENNA 3
#define BILIBIN_BARRICADE_AFTER_ASH_AMBUSH 3
#define ENCOUNTER_ZONE_ASH_BARRICADE_AMBUSH 111
#define BATTLE_TYPE_SCRIPTED 1
#define SCENE_TRANSITION(a,b) 1
#define PIXELS(x) ((x)*65536)
char SceneId_BilibinBarricade;
struct { int entrance, sequenceResult; } gSaveBlock;
struct Work {int transition, encounter;} work, *gFieldWork=&work;
int flags, missing, choice, rejected, starts, ends, battles, writes, walks, warp, park, camera, fades, talk, prompt, after, defeat, scripted;
int GameFlag_Get(int f){return !!(flags & f);}
void GameFlag_Set(int f){assert(f==4||f==8); if(f==4){assert(!(flags&f));writes++;}flags|=f;}
void GameFlag_Clear(int f){assert(f==8);flags&=~f;}
void *Actor_GetById(int a){return (missing&(1<<a)) ? 0 : (void*)1;}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Actor_FaceActor(int a,int b,int c){assert(a>=1&&a<=3&&b==0&&c==0);}
void Event_SetMessageId(int m){assert(m>0 && m<=7);}
void Event_ShowMessageAndWait(int a,int b){assert(a>=0&&a<=3&&b==0);talk++;}
void Event_ShowMessageThenWait(int a,int b,int c){assert(c==20);Event_ShowMessageAndWait(a,b);}
void FieldMessage_ShowAtActor(int a,int b){assert(a==2&&b==0);prompt++;}
int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==0&&b==0);return choice;}
void Event_SetAfterBattleDestination(s32 scene,int entrance){assert(scene==(s32)&SceneId_BilibinBarricade&&entrance==3);after++;}
void Event_SetDefeatDestination(int scene,int entrance){assert(scene==-1&&entrance==-1);defeat++;}
void Battle_SetType(int t){assert(t==1);scripted++;}
void Field_RequestBattleFromEncounterTable(int z,int s){assert(z==111&&s==0&&scripted==1&&after==1&&defeat==1);battles++; work.encounter=rejected?0:397;}
void Event_StartScreenTransition(void){assert(flags&4);fades++;}
void Event_WaitTransitionFrames(void){}
void Actor_WalkToAndWait(int a,int x,int z){assert((a==1||a==2)&&z==376&&(x==40||(a==1?x==120:x==152)));walks++;}
void Actor_SetPosition(int a,int x,int z){assert(a>=1&&a<=3&&x==PIXELS(-64)&&z==PIXELS(-64));park++;}
void AshWarp_Out(int a){assert(a==3);warp++;}
void FieldCamera_MoveTo(int a,int b,int c,int d){assert(a==-1&&b==-1&&c==-1&&d==0);camera++;}
void reset(void){starts=ends=battles=writes=walks=warp=park=camera=fades=talk=prompt=after=defeat=scripted=0;work.transition=0;work.encounter=0;}
'''
main = r'''
int main(void){
 int bits, miss, opt, ent, ri, rej, n=0; const int results[]={-1,0,1,2,3,999};
 for(bits=0;bits<8;bits++)for(miss=0;miss<16;miss+=2)for(opt=0;opt<2;opt++)for(rej=0;rej<2;rej++){
  reset();flags=bits;missing=miss;choice=opt;rejected=rej;
  int active=bits==1 && !miss;
  assert(Bilibin_AshAmbushActive()==(bits==1));
  Bilibin_AshAmbush();
  assert(flags==(bits|((active&&!opt&&!rej)?8:0)) && writes==0);
  assert(starts==active&&ends==active&&prompt==active);
  assert(battles==(active&&!opt));
  assert(after==battles&&defeat==battles&&scripted==battles);
  assert(talk==(active?(opt?4:3):0));n++;
 }
 for(bits=0;bits<32;bits++)for(miss=0;miss<16;miss+=2)for(ent=0;ent<4;ent++)for(ri=0;ri<6;ri++){
  reset();flags=bits;missing=miss;gSaveBlock.entrance=ent;gSaveBlock.sequenceResult=results[ri];
  int active=(bits==9&&ent==3&&results[ri]==2);
  Bilibin_AshAmbushAftermath();
  assert(flags==((bits&~8)|(active?4:0)) && writes==active);
  assert(starts==active&&ends==active&&fades==active&&camera==active&&battles==0);
  assert(walks==(active?2*((!(miss&2))+(!(miss&4))):0));
  assert(warp==(active&&!(miss&8)));
  assert(park==(active?(!(miss&2))+(!(miss&4))+(!(miss&8)):0));
  // Reenter with same entrance and outcome: no duplicate dialogue or motion.
  Bilibin_AshAmbushAftermath();assert(writes==active&&starts==active&&ends==active);n++;
 }
 printf("%d host-executed event/return cases passed (actual extracted C; stubbed engine calls).\n",n);
 return 0;
}
'''
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/'check.c';p.write_text(prelude+'\n'+msgdefs+'\n'+funcs+'\n'+main)
    exe=p.with_suffix('');subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
# Native source geometry: exact layer-0 cell attributes, not runtime collision.
mp=ROOT/'games/tbs/src/map/map_034'; grid=parse_grid(mp/'map.txt')
positions=[(120,360),(152,360),(184,360),(184,376)]
route=[(x,376) for x in range(40,153,16)]+positions
for x,z in route:
    assert grid[z//16][x//16][1:]==[0,0],(x,z,grid[z//16][x//16])
assert len(set(positions))==4
# No new condition or actor may touch the existing crate/tree trigger rows.
assert source.count('EVENT(Bilibin_AshAmbush)')==3
assert 'Bilibin_RestoreRiverActors();\n    Bilibin_AshAmbushAftermath();' in source
assert 'gSaveBlock.sequenceResult == 2' in source
assert 'battle->spoils.defeated' in (ROOT/'games/tbs/src/battle/battle/encounter.c').read_text()
po=(ROOT/'games/tbs/text/en.po').read_text()
for i in range(11737,11744): assert len(re.findall(r'^msgid "'+str(i)+r'"$',po,re.M))==1
flags=(ROOT/'games/tbs/include/flags.h').read_text()
assert len(re.findall(r'^#define FLAG_\w+ 0xa46\b',flags,re.M))==1
assert re.findall(r'^#define (FLAG_\w+) 0xa4e\b',flags,re.M)==['FLAG_WEYARD_ASH_AMBUSH_PENDING']
formations=(ROOT/'games/tbs/src/battle/formations.c').read_text()
assert re.search(r'// 397: Ash Jenna[^\n]*\s+\{\s*\.memberIds = \{111, 112\},\s*\.minimumCounts = \{1, 1\},\s*\.maximumCounts = \{1, 1\}',formations)
assert '.enemies = {FORMATION_ASH_BARRICADE_AMBUSH}' in (ROOT/'games/tbs/src/overworld/encounter_zones.c').read_text()
print('Native grid attributes, actor/trigger registration, message/flag uniqueness and battle formation static checks passed.')
