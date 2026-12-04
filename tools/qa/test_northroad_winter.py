#!/usr/bin/env python3
"""Exercise the actual hand-authored winter event bodies with engine doubles.
Not a native emulator test; it checks gating, choice, and replay semantics only.
"""
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]

class WinterDecision(unittest.TestCase):
    def test_choice_gates_and_persistent_branches(self):
        source = (ROOT / 'games/tbs/src/scene/northroad_winter.inc').read_text()
        bodies = source[:source.index('static const struct ActorTemplate')]
        flag_header = (ROOT / 'games/tbs/include/flags.h').read_text()
        defines = '\n'.join(re.findall(r'^#define FLAG_WEYARD_NORTHROAD_\w+ 0x[0-9a-f]+$', flag_header, re.M))
        messages = sorted(set(re.findall(r'\bMsg\w+', bodies)))
        preamble = r'''
#include <assert.h>
#include <string.h>
typedef int s32;
#define ACTOR_PARTY_LEADER 0
static int flags[4096], answer, offers, message, last, starts, ends;
static int GameFlag_Get(int f) {return flags[f];}
static void GameFlag_Set(int f) {flags[f]=1;}
static void Event_Start(void) {starts++;}
static void Event_End(void) {ends++;}
static void Event_SetMessageId(int m) {message=m;}
static void Event_ShowMessageAndWait(int a,int f) {(void)a;(void)f;last=message;}
static void Event_OpenMessage(int a,int f) {(void)a;(void)f;}
static int Event_AskYesNoWithActorAnimation(int a,int f) {(void)a;(void)f;offers++;return answer;}
'''
        tests = r'''
int main(void) {
 for (int branch=0;branch<2;branch++) {
  for (int order=0;order<2;order++) {
   memset(flags,0,sizeof(flags)); offers=starts=ends=0;answer=branch;
   Northroad_TalkQuartermaster(); assert(!offers && !flags[FLAG_WEYARD_NORTHROAD_DECIDED]);
   if(order) Northroad_InspectReserve(); else Northroad_InspectPacks();
   Northroad_TalkQuartermaster(); assert(!offers && !flags[FLAG_WEYARD_NORTHROAD_DECIDED]);
   if(order) Northroad_InspectPacks(); else Northroad_InspectReserve();
   assert(flags[FLAG_WEYARD_NORTHROAD_PACKS] && flags[FLAG_WEYARD_NORTHROAD_RESERVE]);
   Northroad_TalkQuartermaster(); assert(offers==1 && flags[FLAG_WEYARD_NORTHROAD_DECIDED]);
   assert(flags[FLAG_WEYARD_NORTHROAD_ROAD_PACKS]==!branch);
   assert(last==(branch?MsgWeyardNorthroadReserveChosen:MsgWeyardNorthroadPacksChosen));
   answer=!branch; Northroad_TalkQuartermaster(); assert(offers==1);
   assert(last==(branch?MsgWeyardNorthroadReserveRepeat:MsgWeyardNorthroadPacksRepeat));
   Northroad_InspectPacks(); assert(last==MsgWeyardNorthroadSorted);
   Northroad_InspectReserve(); assert(last==MsgWeyardNorthroadSorted);
   assert(flags[FLAG_WEYARD_NORTHROAD_ROAD_PACKS]==!branch && starts==ends);
  }
 }
 return 0;
}
'''
        with tempfile.TemporaryDirectory() as td:
            src = pathlib.Path(td) / 'test.c'; exe = pathlib.Path(td) / 'test'
            src.write_text(preamble + '\n' + defines + '\nenum {' + ','.join(messages) + '};\n' + bodies + tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__ == '__main__': unittest.main()
