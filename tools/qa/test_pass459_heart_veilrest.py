"""Static source and native-terrain-model regressions; no ROM acceptance."""
import json,re,sys,subprocess
from pathlib import Path
from test_pass295_continuity import ROOT,section,run_c

def test_heart_order_branch():
    body=section('umbral_rift.c','  UmbralRift_Say(MsgDarkRiftPost020, ACTOR_RIFT_HEART);','  Event_WaitFrames(20);\n  UmbralRift_FlickerOut')
    run_c('''#include <assert.h>
enum{FLAG_DARK_HEART_BEATEN, ACTOR_RIFT_HEART, ACTOR_RIFT_MYSTERY, ACTOR_PARTY_LEADER, FACING_SOUTH, MsgDarkRiftPost020, MsgWeyardRiftHeartDebt, MsgWeyardRiftHeartOrder, MsgDarkRiftPost021, MsgDarkRiftPost022};
typedef int s32;
#define PIXELS(v) ((v)*65536)
static int won,count,msg[6],actor[6],walks,face,commander_turned,expected_walk;
typedef struct{struct{struct{int pixel;}part;}x,z;} Actor;
static Actor party,heart;
static Actor *Actor_Get(int a){assert(a==ACTOR_RIFT_HEART||a==ACTOR_PARTY_LEADER);return a==ACTOR_RIFT_HEART?&heart:&party;}
static int GameFlag_Get(int f){assert(f==FLAG_DARK_HEART_BEATEN);return won;}
static void Actor_FaceActor(int a,int b,int frames){assert(frames==8);if(a==ACTOR_RIFT_MYSTERY){assert(b==ACTOR_RIFT_HEART);commander_turned=1;}else{assert(a==ACTOR_RIFT_HEART);face=b;}}
static void Actor_FaceDirection(int a,int dir,int frames){assert(a==ACTOR_RIFT_HEART&&dir==FACING_SOUTH&&frames==8);face=-1;}
static void Actor_SetSpeed(int a,int speed,int accel){assert(a==ACTOR_RIFT_HEART&&speed==PIXELS(1)&&accel==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==ACTOR_RIFT_HEART&&expected_walk&&z==152);assert(x==(walks?376:360));assert(count==(walks?3:1));heart.x.part.pixel=x;walks++;}
static void Event_WaitFrames(int n){assert(n==8||n==18);}
static void UmbralRift_Say(int m,int a){if(m==MsgWeyardRiftHeartOrder)assert(commander_turned);if(m==MsgWeyardRiftHeartDebt&&expected_walk)assert(heart.x.part.pixel==360&&face==ACTOR_PARTY_LEADER);if(m==MsgDarkRiftPost022)assert(face==ACTOR_RIFT_MYSTERY);msg[count]=m;actor[count++]=a;}
static void scene(void){\n'''+body+'''\n}
int main(void){for(won=0;won<2;won++)for(int variant=0;variant<16;variant++){
party.x.part.pixel=328+(variant&1);party.z.part.pixel=144+!!(variant&2);heart.x.part.pixel=376+!!(variant&4);heart.z.part.pixel=152+!!(variant&8);int start=heart.x.part.pixel;
expected_walk=won&&!variant;count=walks=commander_turned=0;face=-1;scene();assert(walks==2*expected_walk&&heart.x.part.pixel==start);assert(count==4+won);assert(msg[0]==MsgDarkRiftPost020);if(won){assert(msg[1]==MsgWeyardRiftHeartDebt&&actor[1]==ACTOR_RIFT_HEART);}assert(msg[1+won]==MsgWeyardRiftHeartOrder&&actor[1+won]==ACTOR_RIFT_MYSTERY);assert(msg[2+won]==MsgDarkRiftPost021&&msg[3+won]==MsgDarkRiftPost022);}return 0;}
''')

def test_dialogue_catalogue_and_ledger():
    s=(ROOT/'games/tbs/text/en.po').read_text(); ids=list(map(int,re.findall(r'^msgid "(\d+)"$',s,re.M)));assert sorted(ids)==list(range(len(ids)))
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); replacement=[r for r in ledger['replacements'] if r['id']=='09845']; assert len(replacement)==1
    for ctx in ('MsgWeyardRiftHeartDebt','MsgWeyardRiftHeartOrder'):
        row=next(r for r in ledger['additions'] if r['context']==ctx); assert f'msgctxt "{ctx}"\nmsgid "{row["id"]}"' in s
        assert all(len(line)<=27 for page in row['text'].replace('{end_wait}','').split('{page_break}') for line in page.split('\n'))
    base=subprocess.check_output(['git','show','f13b2c8bae:games/tbs/text/en.po'],cwd=ROOT,text=True)
    protected=lambda p:dict((re.search(r'msgctxt "(.*?)"',b).group(1),b) for b in p.split('\n\n') if re.search(r'msgctxt "MsgDarkRift(?:Pre|Post)',b))
    # The author approved (2026-12-16) that these two lines use the name the
    # player chose. Every other protected entry, and every other word, is as it was.
    expected=protected(base)
    for context,old,new in (('MsgDarkRiftPre024','msgstr ""\n"My name is Isaac. I\'m not\\n"\n"Matthew.{end_wait}"','msgstr "My name is {actor_name:1}.\\nI\'m not Matthew.{end_wait}"'),
                            ('MsgDarkRiftPost025','Isaac?{end_wait}','{actor_name:1}?{end_wait}')):
        assert expected[context].count(old)==1
        expected[context]=expected[context].replace(old,new)
    assert protected(s)==expected

def test_infirmary_routes_and_art():
    sys.path[:0]=[str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
    import core,sim
    m=core.Map(ROOT,'Field_EditorVeilrestInfirmary'); seen,_=sim.reach(m,[(10,16)],dynamic_blocked=[(11,11),(6,12)])
    assert {(10,16),(11,12),(7,12),(7,9),(14,9),(14,12),(10,7),(10,4)}<=seen
    assert m.kind(m.cell(11,11))==m.kind(m.cell(6,12))=='walkable'
    assert not m.P.render(m.row)[1]
    rel='games/tbs/src/map/map_editor_veilrestinfirmary/map.txt';before=subprocess.check_output(['git','show','f13b2c8bae:'+rel],cwd=ROOT,text=True).splitlines();after=(ROOT/rel).read_text().splitlines();assert before[0]==after[0]
    changed=0
    for a,b in zip(before[1:],after[1:]):
        for old,new in zip(a.split(),b.split()):
            if old!=new:
                changed+=1;assert int(old.split(':')[1],16) in (0,255) and int(new.split(':')[1],16) in (0,255)
    assert changed==62
