/* Host harness: native field/inn functions are mocked; not gameplay evidence. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef int s32;
enum {FLAG_NORTHROAD_LANTERN_ACCEPTED, FLAG_NORTHROAD_LANTERN_DELIVERED};
enum {ACTOR_PARTY_LEADER=0, MsgNorthroadSupplyKeeperTalk=100,
MsgNorthroadWatcherTalk, MsgNorthroadTravelerTalk, MsgNorthroadLanternFinished,
MsgNorthroadLanternReminder, MsgNorthroadLanternOffer, MsgNorthroadLanternChoice,
MsgNorthroadLanternAccepted, MsgNorthroadLanternDeclined, MsgNorthroadLanternWatcherRepeat,
MsgNorthroadLanternDelivery, MsgNorthroadLanternTraveler, MsgNorthroadHearthKeeperTalk,
MsgNorthroadRefugeOffer, MsgNorthroadRefugeChoice, MsgNorthroadRefugeRested, MsgNorthroadRefugeDeclined};
static int flags[2], choice, message, logbook[16], count, depth, asks, cases;
static void Event_Start(void){assert(depth==0);depth++;}
static void Event_End(void){assert(depth==1);depth--;}
static void Event_SetMessageId(s32 m){message=m;}
static void Event_ShowMessageAndWait(s32 actor,s32 mode){(void)actor;(void)mode;assert(depth==1);assert(count<16);logbook[count++]=message;}
static void Event_OpenMessage(s32 actor,s32 mode){Event_ShowMessageAndWait(actor,mode);}
static int Event_AskYesNoWithActorAnimation(s32 actor,s32 mode){(void)actor;(void)mode;assert(depth==1);asks++;return choice;}
static int GameFlag_Get(s32 f){return flags[f];}
static void GameFlag_Set(s32 f){flags[f]=1;}
static int rests;
void Inn_PlaySleep(s32 cost){assert(depth==1 && cost==0 && asks==1); rests++;}
#include "northroad_services.inc"
static void reset(void){memset(flags,0,sizeof flags);count=asks=depth=choice=0;}
static void talk(void (*f)(s32),int last,int n,int q){count=asks=0;f(9);assert(depth==0&&count==n&&logbook[count-1]==last&&asks==q);cases++;}
int main(void){
 reset(); talk(Northroad_TalkWatcher,MsgNorthroadWatcherTalk,1,0);assert(!flags[1]);
 talk(Northroad_TalkTraveler,MsgNorthroadTravelerTalk,1,0);
 choice=1;talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternDeclined,4,1);assert(!flags[0]&&!flags[1]);
 choice=0;talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternAccepted,4,1);assert(flags[0]&&!flags[1]);
 talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternReminder,2,0);
 talk(Northroad_TalkTraveler,MsgNorthroadTravelerTalk,1,0);
 talk(Northroad_TalkWatcher,MsgNorthroadLanternDelivery,2,0);assert(flags[0]&&flags[1]);
 talk(Northroad_TalkWatcher,MsgNorthroadLanternWatcherRepeat,2,0);
 talk(Northroad_TalkTraveler,MsgNorthroadLanternTraveler,2,0);
 talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternFinished,2,0);
 reset();flags[0]=flags[1]=1;talk(Northroad_TalkWatcher,MsgNorthroadLanternWatcherRepeat,2,0);talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternFinished,2,0);
 reset();flags[1]=1;talk(Northroad_TalkSupplyKeeper,MsgNorthroadLanternFinished,2,0);talk(Northroad_TalkWatcher,MsgNorthroadLanternWatcherRepeat,2,0);
 rests=0; choice=1; talk(Northroad_TalkHearthKeeper,MsgNorthroadRefugeDeclined,4,1);assert(rests==0);
 choice=0;talk(Northroad_TalkHearthKeeper,MsgNorthroadRefugeRested,4,1);assert(rests==1);
 talk(Northroad_TalkHearthKeeper,MsgNorthroadRefugeRested,4,1);assert(rests==2);
 choice=1;talk(Northroad_TalkHearthKeeper,MsgNorthroadRefugeDeclined,4,1);assert(rests==2);
 printf("%d native-event host interaction checks passed\n",cases);return 0;
}
