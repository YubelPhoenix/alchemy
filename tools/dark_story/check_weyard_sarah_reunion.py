#!/usr/bin/env python3
"""Pass 158: host-execute extracted native helpers and check actual map cells."""
import re, subprocess, tempfile
from collections import deque
from pathlib import Path
from check_story_contract import ROOT, function
import render_maps as maps
scenes=ROOT/'games/tbs/src/scene'
names=[('imil.c','Imil_TravelerHome'),('kalay.c','Kalay_TravelerLead'),('kalay_interiors.c','KalayInteriors_TravelerReunion')]
sources={s:(scenes/s).read_text() for s,_ in names}
body='\n'.join('static void '+n+'(void) {'+function(sources[s],n)+'}\n' for s,n in names)
flags=['FLAG_WEYARD_SARAH_IMIL_SHELTER','FLAG_SATUROS_BEATEN_AT_MERCURY','FLAG_WEYARD_SARAH_TRAVELER_DEPARTED','FLAG_WEYARD_SARAH_TRAVELER_LEAD','FLAG_WEYARD_SARAH_TRAVELER_REUNITED','FLAG_WEYARD_SARAH_KALAY_NOTICE']
msgs=sorted(set(re.findall(r'\bMsg\w+',body)))
defines='\n'.join(f'#define {f} {1<<i}' for i,f in enumerate(flags))+'\n'+'\n'.join(f'#define {m} {i+1}' for i,m in enumerate(msgs))+'\n'
pre=r'''
#include <assert.h>
#include <stdio.h>
#define ACTOR_WEYARD_SHELTERED_TRAVELER 1
#define ACTOR_ITEM_MERCHANT 2
#define ACTOR_SARAH_TRAVELER 3
#define ACTOR_SARAH_TRAVELER_BROTHER 4
#define ACTOR_PARTY_LEADER 0
#define ANIM_NOD 1
int flags,missing,choice,msg,starts,ends,talks,prompts,writes,faces,nods,first;
int GameFlag_Get(int f){return !!(flags&f);}
void GameFlag_Set(int f){assert(f==4||f==8||f==16);assert(!(flags&f));flags|=f;writes++;}
void *Actor_GetById(int a){return (missing&(1<<a))?0:(void*)1;}
void Event_Start(void){starts++;}
void Event_End(void){ends++;}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){assert(a>=1&&a<=4&&!b);assert(Actor_GetById(a));if(!talks)first=msg;talks++;}
void FieldMessage_ShowAtActor(int a,int b){assert(a==1&&!b);prompts++;}
int Event_AskYesNoWithActorAnimation(int a,int b){assert(!a&&!b);return choice;}
void Actor_FaceActor(int a,int b,int c){assert((a==3&&b==4)||(a==4&&b==3));assert(!c);faces++;}
void Actor_SetAnimationAndWait(int a,int b){assert(a==4&&b==1);nods++;}
void reset(void){starts=ends=talks=prompts=writes=faces=nods=msg=first=0;}
'''
main=r'''
int main(void){int b,m,c,n=0;
 for(b=0;b<64;b++)for(m=0;m<32;m++)for(c=0;c<2;c++){
  flags=b;missing=m;choice=c;reset();int on=(b&3)==3&&!(b&4)&&!(m&2);
  Imil_TravelerHome();assert(starts==on&&ends==on&&talks==2*on&&prompts==on&&writes==(on&&!c));assert(flags==(b|((on&&!c)?4:0)));n++;
 }
 for(b=0;b<64;b++)for(m=0;m<32;m++){
  flags=b;missing=m;reset();int on=(b&4)&&!(b&8)&&!(m&4);
  Kalay_TravelerLead();assert(talks==2*on&&writes==on&&flags==(b|(on?8:0)));if(on)assert(first==((b&32)?MsgWeyardSarahTravelerRegistry:MsgWeyardSarahTravelerMerchant));
  Kalay_TravelerLead();assert(talks==2*on&&writes==on);n++;
  flags=b;reset();on=(b&8)&&!(b&16)&&!(m&24);
  KalayInteriors_TravelerReunion();assert(starts==on&&ends==on&&talks==3*on&&faces==2*on&&nods==on&&writes==on&&flags==(b|(on?16:0)));
  KalayInteriors_TravelerReunion();assert(talks==3*on&&writes==on);n++;
 }
 for(c=0;c<2;c++){
  flags=3|(c?32:0);missing=0;choice=1;reset();Imil_TravelerHome();assert(!(flags&4));choice=0;Imil_TravelerHome();assert(flags&4);Kalay_TravelerLead();assert(flags&8);KalayInteriors_TravelerReunion();assert(flags&16);assert(starts==ends&&writes==3);n++;
 }
 printf("%d host-executed quest branch cases passed.\n",n);return 0;}
'''
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'test.c';p.write_text(defines+pre+body+main);exe=p.with_suffix('');subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
header=(ROOT/'games/tbs/include/flags.h').read_text();po=(ROOT/'games/tbs/text/en.po').read_text()
for i,f in enumerate(flags[2:5],0xa4a):assert re.findall(r'^#define\s+(\w+)\s+0x'+format(i,'x')+r'\b',header,re.M)==[f]
for i in range(11752,11770):assert len(re.findall(r'^msgid "'+str(i)+r'"$',po,re.M))==1
assert 'Kalay_TravelerLead();' in function(sources['kalay.c'],'Kalay_TalkToItemMerchant')
for s in ['imil.c','kalay_interiors.c']:
 assert 'Scene_AssignViewFlags(' in sources[s]
assert sources['kalay_interiors.c'].index('TRIGGER_TALK, ACTOR_SARAH_TRAVELER, IF_FLAG_SET(FLAG_WEYARD_SARAH_TRAVELER_REUNITED)')<sources['kalay_interiors.c'].index('TRIGGER_TALK, ACTOR_SARAH_TRAVELER, IF_FLAG_SET(FLAG_WEYARD_SARAH_TRAVELER_LEAD)')
assert sources['imil.c'].index('TRIGGER_TALK, ACTOR_WEYARD_SHELTERED_TRAVELER, IF_FLAG_SET(FLAG_WEYARD_SARAH_TRAVELER_DEPARTED)')<sources['imil.c'].index('TRIGGER_TALK, ACTOR_WEYARD_SHELTERED_TRAVELER, IF_FLAG_SET(FLAG_SATUROS_BEATEN_AT_MERCURY)')
# Verify both actual placements and candidate approach routes against flat native grid cells.
# This is a conservative center-cell model, not collision or renderer execution.
row=maps.parse_maps_table()[0x60];assert maps.parse_resources()[row[0]]=='Field_Map094'
grid=maps.parse_grid(maps.TBS/'map/map_094/map.txt');_,layers=maps.parse_header('map_094');lx,ly=layers[0][0]//2,layers[0][1]//2
shapes=[tuple(map(int,l.split())) for l in (maps.TBS/'map/map_094/shapes.tsv').read_text().splitlines()[1:] if l.strip()]
def flat(p):
 x,y=p;c=grid[ly+y][lx+x];return c[1]!=255 and shapes[c[2]][:2]==(0,0) # exact flat shape at zero height
pos=[(152,680),(184,680)];assert all(f'PIXELS({x}), 0, PIXELS({z})' in sources['kalay_interiors.c'] for x,z in pos)
cells=[(x//16,z//16) for x,z in pos];assert all(flat(p) for p in cells)
# avoid occupied NPC center cells (conservative); room limits from native entrance bounds.
actors=[(120,627),(505,665),(66,622),(196,624),(232,586),(168,570),(207,672),(168,643),(247,736),(263,627),(417,810),(459,820)]
occupied=set(cells)|{(x//16,z//16) for x,z in actors}; start=(224//16,736//16);assert flat(start)
seen={start};queue=deque([start]);dirs=[(1,0),(-1,0),(0,1),(0,-1)]
while queue:
 x,y=queue.popleft()
 for dx,dy in dirs:
  p=x+dx,y+dy
  if 0<=p[0]<19 and 31<=p[1]<48 and p not in seen and p not in occupied and flat(p):seen.add(p);queue.append(p)
for x,y in cells:
 assert any((x+dx,y+dy) in seen for dx,dy in dirs),f'No flat approach to {x},{y}'
print('Static flag/message uniqueness, trigger order, actor positions, and modeled lobby approach routes passed.')
