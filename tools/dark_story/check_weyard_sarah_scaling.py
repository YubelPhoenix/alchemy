"""Run actual Sarah_MatchParty with synthetic aggregate stat profiles.
These are stress inputs, not legal campaign builds or full battle simulations.
"""
import re,subprocess,tempfile,sys
from pathlib import Path

def verify(root):
    base=Path(root)/'games/tbs';text=(base/'src/game/game/party.c').read_text();start=text.index('static void Sarah_MatchParty(');end=text.index('\ns32 BattleUnit_Set',start);func=text[start:end]
    stages=re.findall(r'\{(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),', (base/'include/sarah_stage.h').read_text());assert len(stages)==4
    pre='''#include <stdio.h>
#include <assert.h>
typedef int s32;
struct Unit {int hpMax,def,atk,baseAttack,baseHp,hp;};
struct SarahStage {int turns,hp,atk,def;};
struct Unit members[4];int count;
struct {int party[4];} gSaveBlock={{0,1,2,3}};
int Party_CountMembers(void){return count;}
struct Unit *Unit_Get(int i){return &members[i];}
'''
    definitions='struct SarahStage stages[4]={'+','.join('{'+','.join((s[1],s[2],s[3],s[4]))+'}' for s in stages)+'};\n'
    post='''
int main(void){int i,j,k;int profiles[][3]={{120,55,90},{300,125,200},{650,235,408},{950,350,650},{1500,650,999}};
puts("stage,partySize,memberHP,memberDefense,memberAttack,scaledHP,scaledAttack");
for(i=1;i<4;i++)for(count=1;count<=4;count++)for(j=0;j<5;j++){
 struct SarahStage *s=&stages[i];struct Unit boss={s->hp,s->def,s->atk,s->atk,s->hp,s->hp};
 for(k=0;k<count;k++){members[k].hpMax=profiles[j][0];members[k].def=profiles[j][1];members[k].atk=profiles[j][2];}
 Sarah_MatchParty(&boss,s);
 assert(boss.baseAttack>=s->atk&&boss.baseAttack<=999&&boss.baseHp>=s->hp&&boss.baseHp<=9999);
 assert(boss.hp==boss.baseHp&&boss.hpMax==boss.baseHp);
 printf("%d,%d,%d,%d,%d,%d,%d\\n",i,count,profiles[j][0],profiles[j][1],profiles[j][2],boss.baseHp,boss.baseAttack);
}return 0;}
'''
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'scale.c';f.write_text(pre+func+definitions+post);exe=f.with_suffix('');subprocess.run(['cc','-std=c99',str(f),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2])
