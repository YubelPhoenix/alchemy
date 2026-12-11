"""Veilrest garden source checks: the resident is guidance, never an extra reward gate."""
from test_pass295_continuity import run_c, section, ROOT
from pathlib import Path
import subprocess

def test_caretaker_branches():
    body=section('gaol.c','static void VeilrestGardenCaretaker(void)', '/* Two separate beds and a communal packing basket.')
    run_c('''#include <assert.h>
enum {FLAG_VEILREST_HERB_GIVEN,FLAG_VEILREST_WATER_DELIVERED,FLAG_VEILREST_GARDEN_CLAIMED,FLAG_VEILREST_GARDEN_WEST,FLAG_VEILREST_GARDEN_EAST};
enum {MsgVeilrestCaretakerAid,MsgVeilrestCaretakerAfter,MsgVeilrestCaretakerPack,MsgVeilrestCaretakerTend};
enum {ACTOR_FIRST_PLACED=10};
static int f[5],depth,msg;
static void Event_Start(void){depth++;}static void Event_End(void){depth--;}
static int GameFlag_Get(int x){return f[x];}
static void BlackmereSay(int a,int m){assert(a==12);msg=m;}
'''+body+'''
int main(void){for(int bits=0;bits<32;bits++){
for(int i=0;i<5;i++)f[i]=(bits>>i)&1;
VeilrestGardenCaretaker();assert(depth==0);
assert(msg==(!(f[0]&&f[1])?MsgVeilrestCaretakerAid:f[2]?MsgVeilrestCaretakerAfter:f[3]&&f[4]?MsgVeilrestCaretakerPack:MsgVeilrestCaretakerTend));
for(int i=0;i<5;i++)assert(f[i]==((bits>>i)&1));
}return 0;}
''')

def test_all_map_metadata_unchanged():
    rel='games/tbs/src/map/map_editor_veilrestexterior/map.txt'
    old=subprocess.check_output(['git','show','ba4ac17c2e:'+rel],cwd=ROOT,text=True).splitlines()
    # Check the historical caretaker edit against its actual commit; the
    # subsequent courtyard test independently pins the new art transaction.
    new=subprocess.check_output(['git','show','ca6bf6d209:'+rel],cwd=ROOT,text=True).splitlines()
    assert new[0]==old[0] and len(new)==len(old)
    changed=0
    for a,b in zip(old[1:],new[1:]):
        assert len(a.split())==len(b.split())
        for p,q in zip(a.split(),b.split()):
            assert p.split(':')[1:]==q.split(':')[1:]
            changed+=p!=q
    assert changed==32

def test_caretaker_actor_and_triggers():
    t=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    assert 'SPRITE_OLD_WOMAN,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(360),0,PIXELS(296),FACING_WEST' in t
    assert 'TRIGGER_TALK,ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,EVENT(VeilrestGardenCaretaker)' in t
    assert 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO(MsgVeilrestCaretakerMind)' in t
