"""Local draft branch checks; native runs are separately recorded."""
import unittest
from test_pass295_continuity import section, run_c, SC


class Pass457Candidate(unittest.TestCase):
    def test_faran_preserves_witness_gate(self):
        code = section('babi_lighthouse.c', 'static void BabiLighthouse_FaranBeforeDoor(void) {', 'static void BabiLighthouse_InspectTruthDoorSwitch')
        run_c('''#include <assert.h>
enum {FLAG_BABI_LIGHTHOUSE_ASKED_TO_FOLLOW, FLAG_WEYARD_TRUTH_DOOR_WITNESS};
enum {MsgBabiLighthouseIfYouCanOpenThisDoor=10, MsgWeyardBabiFaranRevealHint, MsgWeyardBabiFaranWitnessHint, ACTOR_FARAN=14};
static int flags[2],msg,starts,ends,shown;
static int GameFlag_Get(int f){return flags[f];}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_FARAN && f==0);shown++;}
'''+code+'''
int main(void){for(int asked=0;asked<2;asked++)for(int witness=0;witness<2;witness++){
flags[0]=asked;flags[1]=witness;starts=ends=shown=0;
BabiLighthouse_FaranBeforeDoor();
assert(msg==(!asked?MsgBabiLighthouseIfYouCanOpenThisDoor:witness?MsgWeyardBabiFaranRevealHint:MsgWeyardBabiFaranWitnessHint));
assert(flags[0]==asked && flags[1]==witness && starts==1 && ends==1 && shown==1);}
return 0;}
''')
        triggers = section('babi_lighthouse.c', 'struct Trigger gBabiLighthouse_StoneDoorTriggers[] = {', '// clang-format on')
        self.assertIn('ACTOR_FARAN, FLAG_BABI_LIGHTHOUSE_DOOR_SHOWN, EVENT(BabiLighthouse_FaranBeforeDoor)', triggers)
        self.assertIn('ACTOR_FARAN, CONDITION_ALWAYS, MSGNO(MsgBabiLighthouseIAmNotAfraidOfDanger)', triggers)
        switch = section('babi_lighthouse.c', 'static void BabiLighthouse_InspectTruthDoorSwitch(void) {', '/// Finds the pushed actor')
        self.assertIn('!GameFlag_Get(FLAG_WEYARD_TRUTH_DOOR_WITNESS)', switch)
        self.assertNotIn('GameFlag_Set(FLAG_WEYARD_TRUTH_DOOR_WITNESS)', code)

    def test_repeat_blue_keeps_phase(self):
        code = section('altmiller_cave.c', '  } else if (state == PUZZLE_LEFT_ROCK_TURNED) {', '    } else if (rock == ACTOR_RED_ROCK) {')
        self.assertIn('Message_ShowCentered(MsgWeyardAltmillerFirstRock, 1);', code)
        self.assertNotIn('state = PUZZLE_START', code)
        self.assertNotIn('GameFlag_Set', code)

if __name__ == '__main__':
    unittest.main()
