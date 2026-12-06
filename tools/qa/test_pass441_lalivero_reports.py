"""Exercise exact new C branch body in all 16 combinations (not native proof)."""
import re
import unittest
from test_pass295_continuity import section
from test_pass295_continuity import run_c

class LaliveroReports(unittest.TestCase):
    def test_independent_reports(self):
        code = section('lalivero.c', '  // Independent testimony gathered', '  // Iodem walks back into the leader.')
        flags = sorted(set(re.findall(r'FLAG_\w+', code)))
        msgs = sorted(set(re.findall(r'MsgWeyard\w+', code)))
        run_c('''#include <assert.h>
#include <string.h>
enum {ACTOR_PARTY_LEADER, ACTOR_IODEM};
'''+'enum { '+','.join(flags)+' };\nenum { '+','.join(msgs)+' };\n'+'''
static int bits[4], m, count, ids[6], speakers[6];
static int GameFlag_Get(int f){return bits[f];}
static void Event_SetMessageId(int id){m=id;}
static void Event_ShowMessageAndWait(int a,int f){assert(!f && count<6);ids[count]=m;speakers[count++]=a;}
static void report(void){
'''+code+'''}
int main(void){
for(int mask=0;mask<16;mask++){
  for(int i=0;i<4;i++)bits[i]=(mask>>i)&1;
  int before[4];memcpy(before,bits,sizeof bits);count=0;report();int n=0;
  if(bits[FLAG_WEYARD_SARAH_PUBLIC_NOTICE]){assert(ids[n++]==MsgWeyardLaliveroSearchSarah);assert(ids[n++]==MsgWeyardLaliveroSearchSarahReply);}
  if(bits[FLAG_WEYARD_ASH_WARNING_DELIVERED]){assert(ids[n++]==MsgWeyardLaliveroSearchAsh);assert(ids[n++]==MsgWeyardLaliveroSearchAshReply);}
  if(bits[FLAG_WEYARD_ALTIN_SHOP_CLEARED]&&bits[FLAG_WEYARD_KEGARE_ALTIN_WITNESSED]){assert(ids[n++]==MsgWeyardLaliveroSearchKegare);assert(ids[n++]==MsgWeyardLaliveroSearchKegareReply);}
  assert(n==count&&!memcmp(before,bits,sizeof bits));
  for(int i=0;i<count;i++)assert(speakers[i]==(i%2?ACTOR_IODEM:ACTOR_PARTY_LEADER));
}return 0;}
''')
    def test_once_only_original_scene(self):
        s=section('lalivero.c','if ((gSaveBlock.entrance == LALIVERO_FROM_WORLD_MAP_EAST','// Do not place the new actors')
        self.assertIn('!Event_GetFlag(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN)',s)
        self.assertLess(s.index('GameFlag_Set(FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN)'),s.index('Lalivero_WatchWoundedSoldiers();'))

if __name__=='__main__': unittest.main()
