"""Exact-source locker hint and reward priority, no synthetic evidence granted."""
import re
from test_pass295_continuity import section,run_c

def test_hint_and_priority_matrix():
    body=section('gaol.c','static void ArchiveVest(void) {','static const struct SceneEntrance archiveEntrances')
    symbols=sorted(set(re.findall(r'(?:FLAG_GAOL_\w+|MsgWeyardGaol\w+|ITEM_\w+)',body)))
    run_c('''#include <assert.h>
#include <string.h>
enum{'''+','.join(symbols)+''',N};
static int f[N],slots,depth,n,logbuf[10],vest,vial;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(--depth==0);}
static void FieldMessage_Show(int m,int a){assert(depth==1&&a==0x41&&n<10);logbuf[n++]=m;}
static int PartyInventory_Add(int i){if(!slots)return -1;slots--;if(i==ITEM_WARDED_VEST)vest++;else {assert(i==ITEM_VIAL);vial++;}return 0;}
'''+body+'''
int main(void){for(int scraps=0;scraps<2;scraps++)for(int marks=0;marks<2;marks++)for(int capacity=0;capacity<3;capacity++)for(int claimed=0;claimed<2;claimed++)for(int opened=0;opened<2;opened++){
 memset(f,0,sizeof f);slots=capacity;n=vest=vial=0;f[FLAG_GAOL_ARCHIVE_OPEN]=opened;f[FLAG_GAOL_INTAKE_SCRAPS]=scraps;f[FLAG_GAOL_WARD_MARKS]=marks;f[FLAG_GAOL_ARCHIVE_VEST]=claimed;
 ArchiveRegister();assert(!depth&&f[FLAG_GAOL_ARCHIVE_READ]==opened);assert(f[FLAG_GAOL_INTAKE_SCRAPS]==scraps&&f[FLAG_GAOL_WARD_MARKS]==marks);
 int v=opened&&!claimed&&scraps&&marks&&capacity>0;
 assert(vest==v&&vial==(opened&&capacity>v));assert(f[FLAG_GAOL_ARCHIVE_VEST]==(claimed||v));
 if(!opened){assert(!n);continue;}
 assert(logbuf[0]==MsgWeyardGaolArchiveRegister);
 if(!claimed&&(!scraps||!marks)){assert(logbuf[1]==(!scraps?(marks?MsgWeyardGaolLockerNumber:MsgWeyardGaolLockerBoth):MsgWeyardGaolLockerCode));}
 slots=2;n=0;ArchiveRegister();assert(vest==(!claimed&&scraps&&marks));assert(vial==1);n=0;ArchiveRegister();assert(vest==(!claimed&&scraps&&marks)&&vial==1);
}return 0;}
''')
