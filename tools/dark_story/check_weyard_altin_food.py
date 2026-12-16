#!/usr/bin/env python3
"""Host-execute the actual Pass 156 food helpers; not native acceptance."""
import re, subprocess, tempfile
from pathlib import Path
from check_story_contract import ROOT, function
source=(ROOT/'games/tbs/src/scene/altin.c').read_text()
body='static int Altin_FoodAvailable(void) {'+function(source,'Altin_FoodAvailable')+'}\nstatic void Altin_FoodDonor(void) {'+function(source,'Altin_FoodDonor')+'}\n'
start=source.index('static void Altin_FoodDeliver(');end=source.index('\n}\n',start)+3
body+=source[start:end]
body+='\nstatic void Altin_ThankForDefeating(void) {'+function(source,'Altin_ThankForDefeating')+'}\n'
flags=['FLAG_WEYARD_KEGARE_XIAN_RELIEF','FLAG_ALTIN_MINE_FIRST_DRAIN','FLAG_ALTIN_MINE_SECOND_DRAIN','FLAG_ALTIN_MINE_THIRD_DRAIN','FLAG_HYDROS_STATUES_DEFEATED','FLAG_WEYARD_ALTIN_FOOD_ACCEPTED','FLAG_WEYARD_ALTIN_FOOD_ELDER','FLAG_WEYARD_ALTIN_FOOD_WORKERS']
messages=sorted(set(re.findall(r'\bMsg\w+',body))|{'MsgWeyardAltinFoodElder'})
defines='\n'.join(f'#define {f} {1<<i}' for i,f in enumerate(flags))+'\n'+'\n'.join(f'#define {m} {i+1}' for i,m in enumerate(messages))
pre=r'''
#include <assert.h>
#include <stdio.h>
#define s32 int
#define ACTOR_WOMAN_COATED_HOUSE 1
#define ACTOR_PARTY_LEADER 0
#define ACTOR_THIRSTY_OLD_WOMAN 2
#define ACTOR_GREETING_STRONGMAN 3
#define ANIM_NOD 1
int flags, choice, missing, writes, talks, prompts, nods, starts, ends, msg;
int GameFlag_Get(int f){return !!(flags&f);}
void GameFlag_Set(int f){assert(f==32||f==64||f==128);assert(!(flags&f));flags|=f;writes++;}
void *Actor_GetById(int a){return missing==a?0:(void*)1;}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){assert(a>=1&&a<=3&&b==0);talks++;}
void FieldMessage_ShowAtActor(int a,int b){assert(a==1&&b==0);prompts++;}
int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==0&&b==0);return choice;}
void Actor_SetAnimationAndWait(int a,int b){assert((a==2||a==3)&&b==1);nods++;}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void reset(void){writes=talks=prompts=nods=starts=ends=msg=0;}
'''
main=r'''
int main(void){int b,c,m,a,n=0;
 for(b=0;b<256;b++)for(c=0;c<2;c++){
  flags=b;choice=c;reset();int active=(b&31)==31;
  assert(Altin_FoodAvailable()==active);
  Altin_FoodDonor();
  int newrequest=active&&!(b&32)&&(b&192)!=192;
  assert(prompts==newrequest);assert(writes==(newrequest&&!c));
  assert(flags==(b|((newrequest&&!c)?32:0)));
  if(!active)assert(!talks);else if((b&192)==192)assert(msg==MsgWeyardAltinFoodFinished);
  else if(b&32)assert(msg==((b&64)?MsgWeyardAltinFoodNeedWorkers:((b&128)?MsgWeyardAltinFoodNeedElder:MsgWeyardAltinFoodDirections)));
  n++;
 }
 for(b=0;b<256;b++)for(m=0;m<4;m++)for(a=2;a<=3;a++){
  flags=b;missing=m;reset();int f=a==2?64:128;
  int active=(b&63)==63&&!(b&f)&&m!=a;
  Altin_FoodDeliver(a,f,a==2?MsgWeyardAltinFoodElder:MsgWeyardAltinFoodWorkers);
  assert(writes==active&&nods==active&&talks==active&&flags==(b|(active?f:0)));
  Altin_FoodDeliver(a,f,a==2?MsgWeyardAltinFoodElder:MsgWeyardAltinFoodWorkers);
  assert(writes==active&&nods==active&&talks==active);n++;
 }
 for(a=2;a<=3;a++){
  flags=31;choice=0;missing=0;reset();Altin_FoodDonor();assert(flags==63);
  if(a==2){Altin_FoodDeliver(2,64,MsgWeyardAltinFoodElder);Altin_ThankForDefeating();}
  else{Altin_ThankForDefeating();Altin_FoodDeliver(2,64,MsgWeyardAltinFoodElder);}
  assert(flags==255&&starts==ends&&starts==1&&writes==3);
  Altin_FoodDonor();assert(msg==MsgWeyardAltinFoodFinished);n++;
 }
 printf("%d host-executed quest state/route cases passed (actual extracted C; stubbed engine calls).\n",n);return 0;}
'''
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'test.c';p.write_text(defines+pre+body+main);exe=p.with_suffix('');subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
# Original speaker paths remain; no replacement of native actor templates.
assert 'Altin_FoodDonor();' in function(source,'Altin_TalkToWomanAfterDrain')
assert 'Altin_FoodDeliver(ACTOR_THIRSTY_OLD_WOMAN' in function(source,'Altin_TalkToThirstyOldWoman')
assert source.index('IF_FLAG_SET(FLAG_WEYARD_ALTIN_FOOD_ACCEPTED), EVENT(Altin_ThankForDefeating)')<source.index('ACTOR_GREETING_STRONGMAN, CONDITION_ALWAYS, MSGNO(MsgAltinThankYouSoMuchForDefeating)')
header=(ROOT/'games/tbs/include/flags.h').read_text();po=(ROOT/'games/tbs/text/en.po').read_text()
for i,f in enumerate(flags[-3:],0xa47):assert re.findall(r'^#define\s+(\w+)\s+0x'+format(i,'x')+r'\b',header,re.M)==[f]
for i in range(11744,11752):assert len(re.findall(r'^msgid "'+str(i)+r'"$',po,re.M))==1
print('Static trigger ordering, flag/message uniqueness, and existing event connections passed.')
