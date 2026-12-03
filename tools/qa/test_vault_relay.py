#!/usr/bin/env python3
"""Host test of actual Vault relay functions. No engine ABI, UI or save claims."""
import pathlib
import re
import subprocess
import tempfile
import unittest
from test_northroad_rest import function

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'games/tbs/src/scene/log_rooms_b.c'


class VaultRelay(unittest.TestCase):
    def test_native_function_bodies(self):
        source = SOURCE.read_text()
        header = (ROOT / "games/tbs/include/scene_tables.h").read_text()
        facing = re.search(r"enum Facing \{.*?\};", header, re.S).group(0)
        north = re.search(r"^#define FACING_IS_NORTH[^\n]*\\\n[^\n]*\\\n[^\n]*", header, re.M).group(0)
        harness = r'''
#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef int32_t s32; typedef uint32_t u32;
enum { FLAG_DARK_SARAH_VAULT_FOUGHT, FLAG_WEYARD_VAULT_MESSAGE_REQUEST,
 FLAG_WEYARD_VAULT_MESSAGE_DELIVERED, FLAG_COUNT };
enum { ACTOR_MAYOR=8, ACTOR_PARTY_LEADER=0, ACTOR_VAULT_INNKEEPER=9, ANIM_STAND=1, VAULT_INN=1 };
enum { MsgVaultThoseGuysReallyWantedRevenge=1, MsgWeyardVaultMessageRequest,
 MsgWeyardVaultMessageDelivered, MsgVaultMmmmNothingDoNothingDo, MsgWeyardVaultMessageRepeat };
static int flags[FLAG_COUNT], sets[FLAG_COUNT], active, pending, count, messages[8], inn, linked, animated;
struct Actor { u32 facing; } leader;
#define FACING_IS_NORTH_PLACEHOLDER
static int GameFlag_Get(int f) { assert(f>=0 && f<FLAG_COUNT); return flags[f]; }
static void GameFlag_Set(int f) { assert(active && f>=0 && f<FLAG_COUNT); flags[f]=1; sets[f]++; }
static void Event_Start(void) { assert(!active); active=1; }
static void Event_End(void) { assert(active && !pending); active=0; }
static void Actor_LinkPair(int a,int b,int c) { assert(active && a==ACTOR_MAYOR && b==ACTOR_PARTY_LEADER && c==2); linked++; }
static void Import_ActorSetAnimation(int a,int b) { assert(active && a==ACTOR_MAYOR && b==ANIM_STAND); animated++; }
static void Event_SetMessageId(int m) { assert(active && !pending); pending=m; }
static void Event_ShowMessageAndWait(int a,int b) { assert(active && pending && b==0 && count<8); assert(a==(pending<=MsgWeyardVaultMessageRequest?ACTOR_MAYOR:ACTOR_VAULT_INNKEEPER)); messages[count++]=pending; pending=0; }
static struct Actor *Actor_GetById(int a) { assert(a==ACTOR_PARTY_LEADER); return &leader; }
static void Inn_CheckIn(int id,int a) { assert(active && id==VAULT_INN && a==ACTOR_VAULT_INNKEEPER); inn++; }
static void clear_log(void) { assert(!active && !pending); count=inn=linked=animated=0; memset(sets,0,sizeof sets); }
'''
        harness = harness.replace('#define FACING_IS_NORTH_PLACEHOLDER', facing + '\n' + north)
        tests = r'''
int main(void) {
 // Both initial and subsequent visits, with and without Sarah victory.
 for(int won=0;won<=1;won++) for(int initial=0;initial<=1;initial++) {
   memset(flags,0,sizeof flags); flags[0]=won; flags[1]=initial;
   for(int visit=0;visit<3;visit++) {
     int request=won && !flags[1]; clear_log(); LogRoomsB_WarnOfThievesRevenge();
     assert(!active && linked==1 && animated==1 && !inn);
     assert(count==1+request && messages[0]==MsgVaultThoseGuysReallyWantedRevenge);
     if(request) assert(messages[1]==MsgWeyardVaultMessageRequest);
     assert(sets[1]==request && !sets[0] && !sets[2] && flags[1]==(won||initial));
   }
 }
 // All stored request/delivery combinations (including a malformed old save),
 // every 16-bit native facing value, and three repeated interactions.
 for(int request=0;request<=1;request++) for(int delivered=0;delivered<=1;delivered++)
 for(int direction=0;direction<65536;direction++) {
   memset(flags,0,sizeof flags); flags[1]=request; flags[2]=delivered; leader.facing=direction;
   for(int visit=0;visit<3;visit++) {
     int before=flags[2], first=request&&!before; clear_log(); LogRoomsB_TalkToInnkeeper();
     assert(!active && !linked && !animated && !sets[0] && !sets[1] && sets[2]==first);
     assert(flags[2]==(request||delivered));
     int north = direction>=0xa001 && direction<=0xdfff;
     assert(inn==north); int i=0;
     if(first) assert(messages[i++]==MsgWeyardVaultMessageDelivered);
     if(!north) { assert(messages[i++]==MsgVaultMmmmNothingDoNothingDo); if(before) assert(messages[i++]==MsgWeyardVaultMessageRepeat); }
     assert(i==count);
   }
 }
 return 0;
}
'''
        bodies = '\n'.join(function(source, 'static void '+name+'(void)') for name in ('LogRoomsB_WarnOfThievesRevenge','LogRoomsB_TalkToInnkeeper'))
        with tempfile.TemporaryDirectory() as directory:
            c = pathlib.Path(directory) / 'vault.c'
            executable = c.with_suffix('')
            c.write_text(harness + bodies + tests)
            subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(c),'-o',str(executable)],check=True)
            subprocess.run([str(executable)],check=True)

    def test_trigger_order_and_dialogue_layout(self):
        source = SOURCE.read_text()
        first = re.search(r'\{\s*TRIGGER_TALK, ACTOR_MAYOR, FLAG_VAULT_REVISIT_ISAAC_WELCOMED_BACK, EVENT\(LogRoomsB_WelcomeIsaacBack\)\s*\}',source)
        second = re.search(r'\{\s*TRIGGER_TALK, ACTOR_MAYOR, CONDITION_ALWAYS, EVENT\(LogRoomsB_WarnOfThievesRevenge\)\s*\}',source)
        self.assertIsNotNone(first); self.assertIsNotNone(second)
        self.assertLess(first.start(),second.start())
        self.assertEqual(len(re.findall(r'TRIGGER_TALK, ACTOR_VAULT_INNKEEPER, CONDITION_ALWAYS, EVENT\(LogRoomsB_TalkToInnkeeper\)',source)),1)
        po = (ROOT/'games/tbs/text/en.po').read_text()
        for i, name in enumerate(('Request','Delivered','Repeat'),11908):
            row = re.search(r'msgctxt "MsgWeyardVaultMessage'+name+r'"\nmsgid "(\d+)"\nmsgstr "([^"\n]+)"',po)
            self.assertIsNotNone(row)
            self.assertEqual(int(row[1]),i)
            self.assertTrue(row[2].endswith('{end_wait}'))
            for page in row[2].removesuffix('{end_wait}').split('{page_break}'):
                lines=page.split(r'\n')
                self.assertLessEqual(len(lines),3)
                for line in lines:self.assertLessEqual(len(line),27)

if __name__ == '__main__': unittest.main()
