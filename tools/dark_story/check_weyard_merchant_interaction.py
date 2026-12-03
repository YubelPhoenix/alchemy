"""Host execution of the real merchant interaction with mocked field calls."""
import re,subprocess,tempfile,sys
from pathlib import Path

def extract(text,name):
    m=re.search(r'static\s+(?:s32|void)\s+'+name+r'\(void\)\s*\{',text);assert m;depth=1
    for i in range(m.end(),len(text)):
        depth+=(text[i]=='{')-(text[i]=='}')
        if depth==0:return text[m.start():i+1]
    raise ValueError(name)
def verify(root):
    text=(Path(root)/'games/tbs/src/scene/kalay.c').read_text()
    src='\n'.join(extract(text,n) for n in ('Kalay_MerchantPrivacyAvailable','Kalay_TalkToItemMerchant'))
    pre='''#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef int32_t s32; typedef uint32_t u32;
struct Actor {u32 facing;} actor;
#define ACTOR_PARTY_LEADER 0
#define ACTOR_ITEM_MERCHANT 1
#define ACTOR_MIA 2
#define FLAG_WEYARD_SARAH_KALAY_NOTICE 0
#define FLAG_WEYARD_MIA_DOUBLE_WITNESSED 1
#define FLAG_MIA_JOINED_PARTY 2
#define FLAG_WEYARD_KALAY_LIST_PRIVACY 3
#define MsgKalayLadyLayanaSharedInLord 1
#define MsgWeyardKalayMerchantNoticeRepeat 2
#define MsgWeyardKalayListMiaWarning 3
#define MsgWeyardKalayListMerchant 4
#define MsgWeyardKalayListRepeat 5
int flags,shops,start,end,n,msg,trace[8],speaker[8];
int GameFlag_Get(int f){return (flags>>f)&1;}
void GameFlag_Set(int f){flags|=1<<f;}
struct Actor *Actor_GetById(int i){assert(i==0);return &actor;}
void Shop_Run(int i,int a){assert(i==24&&a==1);shops++;}
void Event_Start(void){start++;}void Event_End(void){end++;}
void Event_SetMessageId(int m){msg=m;}
void Event_ShowMessageAndWait(int a,int b){assert(b==0);assert(n<8);trace[n]=msg;speaker[n++]=a;}
'''
    post='''
int main(void){unsigned f; int state, count=0;
for(f=0;f<65536;f++)for(state=0;state<16;state++){
 actor.facing=f;flags=state;shops=start=end=n=0;Kalay_TalkToItemMerchant();
 int shop=(f<0x2000 || f>0xe000); /* independent unsigned facing interval */
 if(shop){assert(shops==1&&start==0&&end==0&&n==0&&flags==state);}
 else{assert(shops==0&&start==1&&end==1&&trace[0]==1&&speaker[0]==1);
 if(!(state&1)){assert(n==1&&flags==state);}
 else{assert(trace[1]==2&&speaker[1]==1);
 if(state==7){assert(n==4&&trace[2]==3&&speaker[2]==2&&trace[3]==4&&speaker[3]==1&&flags==15);}
 else if(state&8){assert(n==3&&trace[2]==5&&speaker[2]==1&&flags==state);}
 else{assert(n==2&&flags==state);}}}
 count++;
}printf("%d facing/witness interaction cases passed (host mocks, not gameplay)\\n",count);return 0;}
'''
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'merchant.c';p.write_text(pre+src+post);exe=p.with_suffix('');subprocess.run(['cc','-std=c99','-O2',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2])
