"""Exact-source host regression for truth-door evidence and legacy opening."""
import re, unittest
from test_pass295_continuity import section, run_c, SC
# Round 109 (400c9e64fb) shows these Gaol investigation lines in window mode 0x41; every other line stays 1.
R109={'MsgWeyardGaolArchiveFull','MsgWeyardGaolArchiveRegister','MsgWeyardGaolArchiveRepeat','MsgWeyardGaolArchiveReward',
      'MsgWeyardGaolLockerBoth','MsgWeyardGaolLockerCode','MsgWeyardGaolLockerNumber','MsgWeyardGaolVestFound','MsgWeyardGaolVestFull'}
def mode41_c(names):
    return 'static int mode41(int m){return 0'+''.join(f'||m=={n}' for n in sorted(R109 & set(names)))+';}'


class Pass330(unittest.TestCase):
 def test_truth_door(self):
  code=section('babi_lighthouse.c','static void BabiLighthouse_RecordDoorWitness(s32 message) {','/// Finds the pushed actor')
  run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_WEYARD_TRUTH_DOOR_WITNESS,FLAG_BABI_LIGHTHOUSE_DOOR_OPEN,FLAG_BABI_LIGHTHOUSE_DOOR_SHOWN,FLAG_BABI_LIGHTHOUSE_ASKED_TO_FOLLOW,MsgWeyardTruthDoorWitness,MsgWeyardTruthDoorWitnessMind,MsgWeyardTruthDoorNeedWitness,MsgFieldFlippedSwitch,MsgBabiTruthDoorOpenThoseSeeing,ACTOR_WITNESS,SE_SWITCH,ACTOR_FARAN,MsgBabiLighthouseIfYouCanOpenThisDoor,MsgWeyardBabiFaranRevealHint,MsgWeyardBabiFaranWitnessHint};
struct FieldWork { int revealActive; }; static struct FieldWork work,*gFieldWork=&work;
static int f[4],started,ended,opened,msg,copy,shown;
static int GameFlag_Get(int v){return f[v];}static void GameFlag_Set(int v){f[v]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(!b);shown++;}
static void FieldMessage_Show(int m,int b){assert(b==1);msg=m;}
static void Sound_PlaySong(int m){assert(m==SE_SWITCH);}
static void MapGrid_CopyCellsLayered(int a,int b,int c,int d,int e,int f){copy++;}
static void Event_WaitFrames(int v){assert(v==10);}
static void BabiLighthouse_OpenTruthDoor(void){opened++;f[FLAG_BABI_LIGHTHOUSE_DOOR_OPEN]=1;}
'''+code+'''
int main(void){for(int witness=0;witness<2;witness++)for(int legacy=0;legacy<2;legacy++)for(int reveal=0;reveal<2;reveal++)for(int open=0;open<2;open++){
 f[0]=witness;f[1]=open;f[2]=legacy;work.revealActive=reveal;started=ended=opened=copy=shown=msg=0;
 BabiLighthouse_InspectTruthDoorSwitch();assert(started==ended);assert(opened==(reveal&&!open&&(witness||legacy)));assert(copy==2*opened);
 if(reveal&&!open&&!witness&&!legacy)assert(msg==MsgWeyardTruthDoorNeedWitness);
 if(!reveal)assert(msg==MsgBabiTruthDoorOpenThoseSeeing);
 }
 for(int asked=0;asked<2;asked++)for(int witness=0;witness<2;witness++){
 f[FLAG_BABI_LIGHTHOUSE_ASKED_TO_FOLLOW]=asked;f[FLAG_WEYARD_TRUTH_DOOR_WITNESS]=witness;
 BabiLighthouse_FaranBeforeDoor();assert(msg==(!asked?MsgBabiLighthouseIfYouCanOpenThisDoor:witness?MsgWeyardBabiFaranRevealHint:MsgWeyardBabiFaranWitnessHint));
 assert(f[FLAG_WEYARD_TRUTH_DOOR_WITNESS]==witness&&started==ended);
 }
 f[0]=0;BabiLighthouse_DoorWitnessTalk();assert(f[0]&&msg==MsgWeyardTruthDoorWitness);
 f[0]=0;BabiLighthouse_DoorWitnessMind();assert(f[0]&&msg==MsgWeyardTruthDoorWitnessMind);assert(started==ended);return 0;}
''')
  source=(SC/'babi_lighthouse.c').read_text()
  self.assertIn('ACTOR_WITNESS, FLAG_BABI_LIGHTHOUSE_DOOR_SHOWN, EVENT(BabiLighthouse_DoorWitnessTalk)',source)
  self.assertIn('EVENT(BabiLighthouse_DoorWitnessMind)',source)
  self.assertIn('{TRIGGER_STEP, 22, CONDITION_ALWAYS, EVENT(BabiLighthouse_OpenTruthDoor)}',source)
 def test_archive_repeat(self):
  code=section('gaol.c','static void ArchiveRegister(void) {','static const struct SceneEntrance archiveEntrances')
  MODE41=mode41_c(re.findall(r'MsgWeyardGaol\w+',code))
  run_c('''#include <assert.h>
enum{FLAG_GAOL_ARCHIVE_OPEN,FLAG_GAOL_ARCHIVE_READ,FLAG_GAOL_ARCHIVE_REWARD,MsgWeyardGaolArchiveRegister,MsgWeyardGaolArchiveRepeat,MsgWeyardGaolArchiveFull,MsgWeyardGaolArchiveReward,ITEM_VIAL};
static int f[3],full=1,adds,first,repeat,started,ended,msg;
/* Physical cache tested in test_pass319_archive; isolate original Vial retry. */
static void ArchiveVest(void){}
static int GameFlag_Get(int v){return f[v];}static void GameFlag_Set(int v){f[v]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
'''+MODE41+'''
static void FieldMessage_Show(int m,int a){assert(a==(mode41(m)?0x41:1));msg=m;first+=m==MsgWeyardGaolArchiveRegister;repeat+=m==MsgWeyardGaolArchiveRepeat;}
static int PartyInventory_Add(int i){assert(i==ITEM_VIAL);if(full)return -1;adds++;return 0;}
'''+code+'''int main(void){ArchiveRegister();assert(!first&&!adds&&!f[1]);f[0]=1;ArchiveRegister();assert(first==1&&f[1]&&!f[2]&&msg==MsgWeyardGaolArchiveFull);ArchiveRegister();assert(first==1&&!adds);full=0;ArchiveRegister();assert(f[2]&&adds==1&&msg==MsgWeyardGaolArchiveReward);ArchiveRegister();assert(first==1&&repeat==1&&adds==1&&started==ended);return 0;}''')
if __name__=='__main__':unittest.main()
