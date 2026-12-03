/* Host fixture for editor-owned trigger binding. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef int32_t s32; typedef int16_t s16; typedef uintptr_t u32;
#define TRIGGER_TALK 0
#define TRIGGERS_END ((u32)-1)
#define CONDITION_ALWAYS -1
#define MSGNO(n) (n)
#define EVENT(n) ((u32)(n))
enum {MsgNorthroadSupplyKeeperTalk=11829,MsgNorthroadTravelerTalk=11831,MsgNorthroadWatcherTalk=11833,MsgNorthroadHearthKeeperTalk=11835};
struct Trigger {u32 kind; s16 subject,condition;u32 value;};
static void Northroad_TalkSupplyKeeper(void){} static void Northroad_TalkTraveler(void){} static void Northroad_TalkWatcher(void){}
static const struct Trigger baseline[]={{1,1,-1,1},{0,9,-1,11829},{5,9,-1,11830},{0,10,-1,11831},{0,11,-1,11833},{0,12,-1,11839},{TRIGGERS_END,0,0,0}};
static struct Trigger sNorthroadWaystationTriggers[sizeof baseline/sizeof *baseline];
static void Northroad_TalkHearthKeeper(void){}
static struct Trigger sNorthroadRefugeTriggers[]={{1,1,-1,1},{0,8,-1,MsgNorthroadHearthKeeperTalk},{5,8,-1,11836},{TRIGGERS_END,0,0,0}};
#include "northroad_service_bindings.inc"
static void reset(void){memcpy(sNorthroadWaystationTriggers,baseline,sizeof baseline);}
int main(void){
 struct Trigger *a=sNorthroadWaystationTriggers; struct Trigger snapshot[sizeof baseline/sizeof *baseline];
 reset(); Northroad_BindLanternTalks(); assert(a[1].value==EVENT(Northroad_TalkSupplyKeeper)&&a[3].value==EVENT(Northroad_TalkTraveler)&&a[4].value==EVENT(Northroad_TalkWatcher));
 assert(!memcmp(a,baseline,sizeof *a)&&!memcmp(a+2,baseline+2,sizeof *a)&&!memcmp(a+5,baseline+5,2*sizeof *a));
 memcpy(snapshot,a,sizeof snapshot); Northroad_BindLanternTalks();assert(!memcmp(a,snapshot,sizeof snapshot));
 reset();a[4].value=123;memcpy(snapshot,a,sizeof snapshot);Northroad_BindLanternTalks();assert(!memcmp(a,snapshot,sizeof snapshot));
 reset();a[4].subject=12;memcpy(snapshot,a,sizeof snapshot);Northroad_BindLanternTalks();assert(!memcmp(a,snapshot,sizeof snapshot));
 reset();a[5]=a[1];memcpy(snapshot,a,sizeof snapshot);Northroad_BindLanternTalks();assert(!memcmp(a,snapshot,sizeof snapshot));
 reset();a[3].condition=12;memcpy(snapshot,a,sizeof snapshot);Northroad_BindLanternTalks();assert(!memcmp(a,snapshot,sizeof snapshot));
 struct Trigger refuge[4]; memcpy(refuge,sNorthroadRefugeTriggers,sizeof refuge);
 Northroad_BindRefugeTalk();assert(sNorthroadRefugeTriggers[1].value==EVENT(Northroad_TalkHearthKeeper));
 assert(!memcmp(refuge,sNorthroadRefugeTriggers,sizeof *refuge)&&!memcmp(refuge+2,sNorthroadRefugeTriggers+2,2*sizeof *refuge));
 memcpy(refuge,sNorthroadRefugeTriggers,sizeof refuge);Northroad_BindRefugeTalk();assert(!memcmp(refuge,sNorthroadRefugeTriggers,sizeof refuge));
 sNorthroadRefugeTriggers[1].value=77;memcpy(refuge,sNorthroadRefugeTriggers,sizeof refuge);Northroad_BindRefugeTalk();assert(!memcmp(refuge,sNorthroadRefugeTriggers,sizeof refuge));
 puts("9 binding tests passed");return 0;
}
