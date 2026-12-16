"""Exact Archive-only legacy placed-actor migration, plus historical scope guard."""
from pathlib import Path
import subprocess
from test_pass295_continuity import run_c
ROOT = Path(__file__).resolve().parents[2]
P = 'games/tbs/src/scene/umbral_rift.c'
BASE = '58daf70829'
ROUND118 = '93a611c2ce'
START = '  // Continue restores placed-actor snapshots after the templates are loaded.\n'
END = '  // The two Wraith glimpses are independent of the throne pair. A cleared\n'


def migration():
    s = subprocess.check_output(['git', 'show', ROUND118 + ':' + P], cwd=ROOT, text=True)
    return START + s.split(START, 1)[1].split(END, 1)[0]


def test_scope():
    s = subprocess.check_output(['git', 'show', ROUND118 + ':' + P], cwd=ROOT, text=True)
    old = subprocess.check_output(['git', 'show', BASE + ':' + P], cwd=ROOT, text=True)
    assert s.replace(migration(), '', 1) == old


def test_exact_old_anchor_only():
    run_c('''#include <assert.h>
#include <stddef.h>
#define PIXELS(n) ((n)*65536)
#define UMBRAL_SCENE_IS(n) (archive)
enum { ACTOR_ARCHIVE_EAST = 9 };
struct Actor { struct { int fixed; } x,z; } east;
static int archive,present,moved;
static struct Actor *Actor_Get(int id){assert(id==9);return present?&east:NULL;}
static void Actor_SetPosition(int id,int x,int z){assert(id==9);moved++;east.x.fixed=x;east.z.fixed=z;}
static void init(void){\n''' + migration() + '''}
int main(void){for(int a=0;a<2;a++)for(int p=0;p<2;p++)for(int x=0;x<3;x++)for(int z=0;z<2;z++){
 archive=a;present=p;moved=0;int xs[]={440,680,448};int ox=PIXELS(xs[x]),oz=PIXELS(z?216:232);east.x.fixed=ox;east.z.fixed=oz;
 init();int expected=a&&p&&x==0&&z==1;assert(moved==expected);assert(east.x.fixed==(expected?PIXELS(680):ox));assert(east.z.fixed==oz);init();assert(moved==expected);
 }return 0;}''')
