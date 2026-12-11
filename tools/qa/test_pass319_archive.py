"""Exact-source host regression for archive evidence/reward and conditional Sarah callback."""
import re, unittest
from test_pass295_continuity import section,run_c,SC
# Round 109 (400c9e64fb) shows these Gaol investigation lines in window mode 0x41; every other line stays 1.
R109={'MsgWeyardGaolArchiveFull','MsgWeyardGaolArchiveRegister','MsgWeyardGaolArchiveRepeat','MsgWeyardGaolArchiveReward',
      'MsgWeyardGaolLockerBoth','MsgWeyardGaolLockerCode','MsgWeyardGaolLockerNumber','MsgWeyardGaolVestFound','MsgWeyardGaolVestFull'}
def mode41_c(names):
    return 'static int mode41(int m){return 0'+''.join(f'||m=={n}' for n in sorted(R109 & set(names)))+';}'

class Pass319(unittest.TestCase):
 def test_archive(self):
  code=section('gaol.c','static void ArchiveLedger(void)','static const struct SceneEntrance archiveEntrances')
  symbols=sorted(set(re.findall(r'(?:FLAG_GAOL_\w+|MsgWeyardGaol\w+)',code)))
  MODE41=mode41_c(symbols)
  run_c('''#include <assert.h>
#include <string.h>
enum{ITEM_VIAL=1,ITEM_WARDED_VEST=2,SE_SWITCH=1};
'''+ 'enum{'+','.join(symbols)+'};\n'+'''
static int f[64],starts,ends,full,adds,vests,opens,msg,slots=-1;
static int sArchiveOpen[1];
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
'''+MODE41+'''
static void FieldMessage_Show(int m,int a){assert(a==(mode41(m)?0x41:1));msg=m;}
static void Read(int flag,int m){Event_Start();FieldMessage_Show(m,1);GameFlag_Set(flag);Event_End();}
static void Event_PlaySong(int s){assert(s==SE_SWITCH);}
static void Apply(const int *s){assert(s==sArchiveOpen);opens++;}
static int PartyInventory_Add(int i){assert(i==ITEM_VIAL||i==ITEM_WARDED_VEST);if(full||slots==0)return -1;if(slots>0)slots--;if(i==ITEM_VIAL)adds++;else vests++;return 0;}
'''+code+'''
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++){
 memset(f,0,sizeof(f));opens=adds=0;full=1;
 if(a){ArchiveLedger();}if(b){ArchiveSlip();}
 ArchiveRegister();assert(!f[FLAG_GAOL_ARCHIVE_READ]&&!adds);
 ArchiveLever();assert(f[FLAG_GAOL_ARCHIVE_OPEN]==(a&&b));assert(opens==(a&&b));
 ArchiveLever();assert(opens==(a&&b));
 if(a&&b){ArchiveRegister();assert(f[FLAG_GAOL_ARCHIVE_READ]&&!f[FLAG_GAOL_ARCHIVE_REWARD]&&!adds&&msg==MsgWeyardGaolArchiveFull);full=0;ArchiveRegister();assert(f[FLAG_GAOL_ARCHIVE_REWARD]&&adds==1);ArchiveRegister();assert(adds==1);}
 }
 for(int scraps=0;scraps<2;scraps++)for(int marks=0;marks<2;marks++){
 memset(f,0,sizeof(f)); f[FLAG_GAOL_ARCHIVE_OPEN]=1;f[FLAG_GAOL_INTAKE_SCRAPS]=scraps;f[FLAG_GAOL_WARD_MARKS]=marks;
 full=0;adds=vests=0;ArchiveRegister();ArchiveRegister();assert(adds==1&&vests==scraps*marks);assert(f[FLAG_GAOL_ARCHIVE_VEST]==scraps*marks);
 }
 memset(f,0,sizeof(f));f[FLAG_GAOL_ARCHIVE_OPEN]=f[FLAG_GAOL_INTAKE_SCRAPS]=f[FLAG_GAOL_WARD_MARKS]=f[FLAG_GAOL_ARCHIVE_REWARD]=1;
 full=1;adds=vests=0;ArchiveRegister();assert(!vests&&!f[FLAG_GAOL_ARCHIVE_VEST]&&msg==MsgWeyardGaolVestFull);
 full=0;ArchiveRegister();ArchiveRegister();assert(vests==1&&!adds&&f[FLAG_GAOL_ARCHIVE_VEST]);
 /* Only one free slot: the evidence reward must not be displaced by the Vial. */
 memset(f,0,sizeof(f));f[FLAG_GAOL_ARCHIVE_OPEN]=f[FLAG_GAOL_INTAKE_SCRAPS]=f[FLAG_GAOL_WARD_MARKS]=1;
 slots=1;adds=vests=0;ArchiveRegister();assert(vests==1&&adds==0&&f[FLAG_GAOL_ARCHIVE_VEST]&&!f[FLAG_GAOL_ARCHIVE_REWARD]);
 slots=1;ArchiveRegister();ArchiveRegister();assert(vests==1&&adds==1&&f[FLAG_GAOL_ARCHIVE_REWARD]);
 assert(starts==ends);return 0;}
''')
 def test_debris_requires_displacement(self):
  code=section('goma_cave_stream.c','static void GomaCaveBridge_CrateMoved(void)','const struct Trigger *Scene_GetTriggers')
  run_c('''#include <assert.h>
#define PIXELS(x) ((x)*65536)
enum{FLAG_WEYARD_GOMA_DEBRIS_PENDING,ACTOR_FIRST_PLACED,ACTOR_PARTY_LEADER,ACTOR_NOT_TARGETED,SPRITE_COLOR_HIDDEN,MsgWeyardGomaDebrisClear,MsgWeyardGomaDebrisHint,MsgWeyardGomaCargoMark,FLAG_WEYARD_GOMA_CARGO_SEEN};
struct Actor {struct{int fixed;}x,z;int collisionFlags;};static struct Actor a,*p=&a;
static int f,starts,ends,hidden,m,cargo;
static struct Actor *Actor_GetById(int i){assert(i==ACTOR_FIRST_PLACED);return p;}
static int GameFlag_Get(int i){assert(i==FLAG_WEYARD_GOMA_DEBRIS_PENDING);return f;}
static void GameFlag_Clear(int i){assert(i==FLAG_WEYARD_GOMA_DEBRIS_PENDING);f=0;}
static void GameFlag_Set(int i){assert(i==FLAG_WEYARD_GOMA_CARGO_SEEN);cargo++;}
static void Actor_ConfigureSpriteColor(int i,int v){assert(i==ACTOR_FIRST_PLACED&&v==SPRITE_COLOR_HIDDEN);hidden++;}
static void Actor_SetPosition(int i,int x,int z){assert(i==ACTOR_FIRST_PLACED);a.x.fixed=x;a.z.fixed=z;}
static void Event_Start(void){starts++;}static void Event_End(void){ends++;}
static void Event_SetMessageId(int v){m=v;}static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);}
'''+code+'''
int main(void){a.x.fixed=PIXELS(392);a.z.fixed=PIXELS(200);f=1;GomaCaveBridge_DebrisHint();assert(f&&m==MsgWeyardGomaDebrisHint);
 GomaCaveBridge_CrateMoved();assert(f&&!hidden&&!cargo);p=0;GomaCaveBridge_CrateMoved();assert(f&&!hidden&&!cargo);p=&a;a.x.fixed+=PIXELS(16);GomaCaveBridge_CrateMoved();assert(!f&&hidden==1&&m==MsgWeyardGomaCargoMark&&cargo==1&&a.collisionFlags==ACTOR_NOT_TARGETED);GomaCaveBridge_CrateMoved();assert(hidden==1&&starts==ends&&cargo==1);return 0;}
''')
 def test_sarah(self):
  code=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_SARAH_PUBLIC_NOTICE)) {\n    SARAH_SAYS(ACTOR_LALIVERO_SARAH, MsgWeyardSarahBoatNotice);','  }')+'  }\n'
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_SARAH_PUBLIC_NOTICE,FLAG_WEYARD_KALAY_LIST_PRIVACY,ACTOR_LALIVERO_SARAH,MsgWeyardSarahBoatNotice,MsgWeyardSarahBoatReply,MsgWeyardSarahPrivateNotices};
static int f,privacy,n;static int GameFlag_Get(int x){assert(x==FLAG_WEYARD_SARAH_PUBLIC_NOTICE||x==FLAG_WEYARD_KALAY_LIST_PRIVACY);return x==FLAG_WEYARD_SARAH_PUBLIC_NOTICE?f:privacy;}
static void SARAH_SAYS(int a,int m){assert(a==ACTOR_LALIVERO_SARAH);assert(m==MsgWeyardSarahBoatNotice+n);n++;}
static void test(void){'''+code+'''}
int main(void){for(f=0;f<2;f++)for(privacy=0;privacy<2;privacy++){n=0;test();assert(n==f*(2+privacy));}return 0;}
''')
if __name__=='__main__':unittest.main()
