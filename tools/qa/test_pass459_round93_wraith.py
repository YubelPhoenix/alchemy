"""The Wraith remembers spoken encounters, but never gates the duel on them."""
from round_anchor import anchored
from test_pass295_continuity import ROOT, run_c, section
import subprocess


def test_spoken_sighting_selects_greeting_in_all_flag_combinations():
    body=section('umbral_rift.c','static void UmbralRift_RitualGreeting(void) {','/// The Wraith recognizes Ivan')
    run_c('''#include <assert.h>
enum{FLAG_RIFT_WRAITH_APPROACHED,FLAG_RIFT_WRAITH_GLIMPSED};
enum{ACTOR_RITUAL_KARIS,ACTOR_IVAN};
enum{MsgDarkRiftKaris001,MsgDarkRiftKaris002,MsgDarkRiftKaris003,MsgRiftWraithRitualRecognizes,MsgRiftWraithRitualIvan,MsgRiftWraithRitualReply};
static int flags[2],seen[3],n;
static int GameFlag_Get(int f){return flags[f];}
static void UmbralRift_KarisSay(int m,int a){assert(n<3);assert(a==(n==1?ACTOR_IVAN:ACTOR_RITUAL_KARIS));seen[n++]=m;}
'''+body+'''
int main(void){for(int f=0;f<4;f++){flags[0]=f&1;flags[1]=f>>1;n=0;UmbralRift_RitualGreeting();assert(n==3);for(int i=0;i<3;i++)assert(seen[i]==i+(flags[0]?3:0));}return 0;}
''')


@anchored('59b336fa39')  # round guard: checked at its own round
def test_duel_gates_and_rewards_are_unchanged():
    path='games/tbs/src/scene/umbral_rift.c'
    old=subprocess.check_output(['git','show','5b7d14cc0f:'+path],cwd=ROOT,text=True)
    live=(ROOT/path).read_text()
    marker='/// The Wraith recognizes Ivan, despises his companions, and attacks.'
    old=old[old.index(marker):]
    live=live[live.index(marker):]
    live=live.replace('  // Frame both figures above the fixed dialogue band without moving either.\n  FieldCamera_MoveWithinMapBounds(PIXELS(136), -1, PIXELS(144), 1);\n  FieldCamera_WaitForArrival();\n','').replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n  oldSpecial','  oldSpecial')
    assert live.replace('  UmbralRift_RitualGreeting();','  UmbralRift_KarisSay(MsgDarkRiftKaris001, ACTOR_RITUAL_KARIS);\n  UmbralRift_KarisSay(MsgDarkRiftKaris002, ACTOR_IVAN);\n  UmbralRift_KarisSay(MsgDarkRiftKaris003, ACTOR_RITUAL_KARIS);')==old


@anchored('59b336fa39')  # historical dialogue snapshot; R346 adds a new live guard
def test_karis_and_young_ivan_have_asymmetric_knowledge():
    text = (ROOT / 'games/tbs/text/en.po').read_text()
    expected = {
        '13128': r'You look so young, Ivan.\nAs if nothing happened.{end_wait}',
        '13146': r'Even now, I recognize\nthose eyes.{end_wait}',
        '13147': 'How do you know my name?{end_wait}',
        '13148': "You haven't met me yet.{end_wait}",
        '13130': r'Not before this place.\nBut the way she\nlooked at me...{end_wait}',
    }
    for id_, msg in expected.items():
        assert f'msgid "{id_}"\nmsgstr "{msg}"' in text
    assert 'msgid "11188"\nmsgstr ""\n"Dad...{end_wait}"' in text
    assert 'msgid "11203"\nmsgstr ""\n"She called me... Dad?{end_wait}"' in text
