#!/usr/bin/env python3
"""Host regression for native rest arithmetic and trigger preservation.
Compiles the actual inn price, check-in and sleep function bodies against test doubles.
Not an emulator test: UI, timing, audio, and engine ABI are not exercised.
"""
import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'


def function(source, signature):
    start = source.index(signature)
    left = source.index('{', start)
    depth = 1
    for right in range(left + 1, len(source)):
        depth += (source[right] == '{') - (source[right] == '}')
        if depth == 0:
            return source[start:right+1]
    raise ValueError('unterminated function')


class NorthroadRest(unittest.TestCase):
    def test_price_and_sleep_host(self):
        source = (SRC / 'shop/shop/inn.c').read_text()
        header = (ROOT / 'games/tbs/include/unit/shop/shop.h').read_text()
        inn_id = '\n'.join(re.search(r'^#define '+name+r' (\d+)', header, re.M).group(0) for name in ('INN_NORTHROAD_REFUGE','INN_VEILREST_REFUGE','INN_VEYLAN_LODGING','INN_MOONLIGHT_VILLAGE','INN_ELDERMERE','INN_BLACKMERE'))
        prices = re.search(r'static const s8 sInnPricesPerGuest\[12\] = \{.*?\};', source, re.S).group(0)
        harness = r'''
#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef int32_t s32; typedef uint32_t u32; typedef int16_t s16; typedef int8_t s8;
struct Unit { int hp, hpMax, pp, ppMax; } units[8];
struct Window;
struct ShopWork { int partyMemberCount; s16 partyMemberIds[8]; int active, specialActive, resourceId; struct Window *window; } shop;
#define InnWork ShopWork
struct FieldWork { int transition, transitionFrames; } field;
static struct ShopWork *gMenuWork = &shop;
static struct FieldWork *gFieldWork = &field;
static int charges, gauges, songs;
static struct { u32 coins; } gSaveBlock;

static struct Unit *Unit_GetFar(int id) { return &units[id]; }
static int Party_ListMembersFar(s16 *ids) { memcpy(ids,shop.partyMemberIds,shop.partyMemberCount*sizeof(*ids)); return shop.partyMemberCount; }
static void Party_AdjustCoinsFar(int delta) { gSaveBlock.coins += delta; charges++; }
static void Unit_RecalculateGaugesFar(int id) { assert(units[id].hp == units[id].hpMax); gauges++; }
static void WaitFrames(int n) { (void)n; }
static void Event_FinishScreenTransitionFar(void) {}
static void Event_WaitTransitionFramesFar(void) {}
static void Event_StartScreenTransitionFar(void) {}
#define MUS_INN 1
static void Sound_PlaySongFar(int n) { assert(n == MUS_INN); songs++; }
static void Sound_WaitForFanfare(void) {}
struct Window { int open; } portrait, money;

struct SpriteEntry { int animationId; } entry={42};
struct Sprite { struct SpriteEntry *entries[1]; } sprite={{&entry}};
struct Actor { struct Sprite *sprite; } actor={&sprite};
static int answer, no_portrait, fallback_count, released, message_count, messages[8], argument;
#define INN_XIAN 5
#define MsgInnWelcome 0xd1c
#define MESSAGE_ARGUMENT_NUMBER 1
#define WINDOW_FLAG_INSTANT 1
#define SHOP_MONEY_WINDOW_WIDTH 9
static void Shop_InitializeWork(void) { shop.active=shop.specialActive=shop.resourceId=0; shop.window=0; }
static struct Actor *Actor_GetByIdFar(int id) { assert(id==8); return &actor; }
static struct Window *Portrait_OpenWindowFar(int id,int a,int b,int c) { assert(id==42 && a==0 && b==0 && c==0); if(no_portrait) return 0; assert(!portrait.open); portrait.open=1; return &portrait; }
static struct Window *Window_CreateFar(int x,int y,int w,int h,int flags) { (void)y;(void)w;(void)h;(void)flags; struct Window *v=x<0?&portrait:&money; if(x<0)fallback_count++; assert(!v->open);v->open=1;return v; }
static void Window_CloseFar(struct Window *v,int mode) { assert(v && v->open && mode==2);v->open=0; }
static void MessageArgument_PushFar(int n,int type) { assert(type==MESSAGE_ARGUMENT_NUMBER);argument=n; }
static void Shop_ShowKeeperMessage(int n) { assert(message_count<8);messages[message_count++]=n; }
static void Shop_DrawMoney(void) {}
static int Shop_AskYesNo(int mode) { assert(mode==0);return answer; }
static void Shop_ReleaseWork(void) { released++; }
void Inn_PlaySleep(s32 roomPrice);
'''
        tests = r'''
int main(void) {
  const int vanilla[12]={2,4,7,8,8,10,12,15,20,0,18,25};
  for(int count=1;count<=4;count++) {
    shop.partyMemberCount=count;
    for(int mask=1;mask<(1<<count);mask++) {
      int living=0;
      for(int i=0;i<count;i++) {
        shop.partyMemberIds[i]=i;
        int alive=(mask>>i)&1; living+=alive;
        units[i]=(struct Unit){alive?3:0,100,2,40};
      }
      for(int id=0;id<12;id++) assert(Inn_RoomPrice(id)==vanilla[id]*living);
      assert(Inn_RoomPrice(12)==10);
      assert(Inn_RoomPrice(INN_NORTHROAD_REFUGE)==8);
      assert(Inn_RoomPrice(INN_VEILREST_REFUGE)==6);
          assert(Inn_RoomPrice(INN_VEYLAN_LODGING)==12);
      gSaveBlock.coins=16; charges=gauges=songs=0;
      for(int repeat=1;repeat<=2;repeat++) {
        Inn_PlaySleep(Inn_RoomPrice(INN_NORTHROAD_REFUGE));
        assert(gSaveBlock.coins==(u32)(16-8*repeat) && charges==repeat && gauges==living*repeat && songs==repeat);
        assert(field.transitionFrames==16);
        for(int i=0;i<count;i++) {
          int alive=(mask>>i)&1;
          assert(units[i].hp==(alive?100:0));
          assert(units[i].pp==(alive?40:2));
        }
      }
    }
  }
  shop.partyMemberCount=2; shop.partyMemberIds[0]=0;shop.partyMemberIds[1]=1;
  for(int which=0;which<3;which++) for(int fallback=0;fallback<=1;fallback++) for(int scenario=0;scenario<3;scenario++) {
    int id=which==2?INN_VEYLAN_LODGING:which?INN_VEILREST_REFUGE:INN_NORTHROAD_REFUGE,price=which==2?12:which?6:8;
    no_portrait=fallback; answer=scenario==0;gSaveBlock.coins=scenario==1?price-1:price;
    units[0]=(struct Unit){3,100,2,40};units[1]=(struct Unit){0,100,2,40};
    charges=gauges=songs=fallback_count=released=message_count=0;
    assert(Inn_CheckIn(id,8)==0);
    assert(argument==price && messages[0]==MsgInnWelcome && released==1 && !portrait.open && !money.open);
    assert(fallback_count==fallback*(scenario==2?2:1));
    if(scenario==2) {
      assert(gSaveBlock.coins==0 && charges==1 && gauges==1 && songs==1);
      assert(message_count==3 && messages[1]==MsgInnWelcome+1 && messages[2]==MsgInnWelcome+4);
      assert(units[0].hp==100 && units[0].pp==40 && units[1].hp==0);
    } else {
      assert(gSaveBlock.coins==(u32)(scenario==1?price-1:price) && charges==0 && gauges==0 && songs==0);
      assert(message_count==2 && messages[1]==MsgInnWelcome+(scenario==1?2:3));
      assert(units[0].hp==3 && units[0].pp==2 && units[1].hp==0);
    }
  }
  return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp)
            (p / 'test.c').write_text('\n'.join([harness,inn_id,prices,re.search(r'enum InnMessageId \{.*?\};',source,re.S).group(0),function(source,'s32 Inn_RoomPrice('),function(source,'s32 Inn_CheckIn('),function(source,'void Inn_PlaySleep('),tests]))
            subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror','-Wno-sign-compare',str(p/'test.c'),'-o',str(p/'test')],check=True)
            subprocess.run([str(p/'test')],check=True)

    def test_trigger_contract(self):
        scene = SRC / 'scene'
        generated = (scene / 'northroad_scene_tables.inc').read_text()
        service = (scene / 'northroad_services.inc').read_text()
        overlay = (scene / 'northroad.c').read_text()
        header = (ROOT / 'games/tbs/include/scene_tables.h').read_text()
        original = re.search(r'sNorthroadRefugeTriggers\[\] = \{(.*?)\n\};',generated,re.S).group(1)
        updated = re.search(r'sNorthroadRefugeServiceTriggers\[\] = \{(.*?)\n\};',service,re.S).group(1)
        self.assertRegex(header,r'ACTOR_FIRST_PLACED\s*=\s*8\b')
        self.assertIn('SPRITE_WOMAN_WITH_FAIR_HAIR',generated.split('sNorthroadRefugeActors[]')[1].split('};')[0])
        normalize=lambda s: re.sub(r'\s+','',s).replace('ACTOR_FIRST_PLACED','8')
        expected=normalize(original).replace('MSGNO(MsgNorthroadHearthKeeperTalk)','EVENT(Northroad_TalkHearthkeeper)')
        # Original service and exit rows stay byte-for-byte equivalent; the only
        # extension is the ordered guest branch set before the terminator.
        extra = """{TRIGGER_TALK,NORTHROAD_SHELTERED_GUEST,IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS),MSGNO(MsgWeyardNorthroadGuestPacks)},
        {TRIGGER_TALK,NORTHROAD_SHELTERED_GUEST,IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED),MSGNO(MsgWeyardNorthroadGuestReserve)},
        {TRIGGER_TALK,NORTHROAD_SHELTERED_GUEST,CONDITION_ALWAYS,MSGNO(MsgWeyardNorthroadGuestWaiting)},
        {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),NORTHROAD_SHELTERED_GUEST,IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_ROAD_PACKS),MSGNO(MsgWeyardNorthroadGuestPacksMind)},
        {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),NORTHROAD_SHELTERED_GUEST,IF_FLAG_SET(FLAG_WEYARD_NORTHROAD_DECIDED),MSGNO(MsgWeyardNorthroadGuestReserveMind)},
        {PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),NORTHROAD_SHELTERED_GUEST,CONDITION_ALWAYS,MSGNO(MsgWeyardNorthroadGuestThought)},"""
        self.assertEqual(normalize(updated),expected.replace('{TRIGGERS_END},',normalize(extra)+'{TRIGGERS_END},'))
        self.assertIn('#define NORTHROAD_SHELTERED_GUEST (ACTOR_FIRST_PLACED + 1)',service)
        self.assertIn('if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeServiceActors;',overlay)
        actors = service.split('sNorthroadRefugeServiceActors[]')[1].split('};')[0]
        self.assertLess(actors.index('SPRITE_WOMAN_WITH_FAIR_HAIR'),actors.index('SPRITE_WOMAN_IN_BLUE_DRESS'))
        self.assertIn('if (NORTHROAD_SCENE_IS(NorthroadRefuge)) return sNorthroadRefugeServiceTriggers;',overlay)
        self.assertIn('return Northroad_GetGeneratedTriggers();',overlay)
        body=function(service,'static void Northroad_TalkHearthkeeper(')
        calls=['Event_Start()', 'Event_SetMessageId(MsgNorthroadHearthKeeperTalk)', 'Event_ShowMessageAndWait(ACTOR_FIRST_PLACED, 0)', 'Inn_CheckIn(INN_NORTHROAD_REFUGE, ACTOR_FIRST_PLACED)', 'Event_End()']
        self.assertEqual([body.index(x) for x in calls], sorted(body.index(x) for x in calls))


if __name__ == '__main__':
    unittest.main(verbosity=2)
