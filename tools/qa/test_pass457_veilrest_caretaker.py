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


