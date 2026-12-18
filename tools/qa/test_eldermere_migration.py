"""Host execution of the actual C save migration code, not a second map model."""
import re
import subprocess
from pathlib import Path

from round_source_scope import ROOT, function

SCENE = ROOT / 'games/tbs/src/scene'


def test_legacy_migration_is_one_time(tmp_path):
    northroad = (SCENE / 'northroad.c').read_text()
    flags = (ROOT / 'games/tbs/include/flags.h').read_text()
    flag = re.search(r'^#define FLAG_ELDERMERE_LAND_V2 (0x[0-9a-f]+)$', flags, re.M)[1]
    assert len(re.findall(r'^#define\s+\w+\s+' + flag + r'\b', flags, re.M)) == 1
    block = re.search(r'if \(!GameFlag_Get\(FLAG_ELDERMERE_LAND_V2\)\) \{[^}]+\}', northroad)[0]
    source = '''#include <assert.h>
#include <stdint.h>
#include <stddef.h>
typedef int32_t s32;
typedef uint32_t u32;
#define FLAG_KEEP_PARTY_POSITION 1
#define ACTOR_PARTY_LEADER 0
#define PIXELS(x) (x)
struct Coord { struct { int pixel; } part; };
struct Actor { struct Coord x, z; };
static struct Actor leader;
static int keep, version, relocated, recentered;
static int GameFlag_Get(int flag) { return flag == FLAG_KEEP_PARTY_POSITION ? keep : version; }
static int GameFlag_Set(int flag) { assert(flag == FLAG_ELDERMERE_LAND_V2); return version = 1; }
static struct Actor *Actor_Get(int id) { assert(id == 0); return &leader; }
static void Actor_SetPosition(int id, int x, int z) { assert(id == 0); leader.x.part.pixel=x; leader.z.part.pixel=z; relocated++; }
static void MapGrid_CenterOnFollowedPoint(void) { recentered++; }
'''
    source = '#define FLAG_ELDERMERE_LAND_V2 ' + flag + '\n' + source
    source += function(northroad, 'Northroad_EldermereSettleKeptPosition')
    source += (SCENE / 'eldermere_land_settle.inc').read_text()
    source += '\nstatic void enter(void) { ' + block + ' }\n'
    source += '''
static void position(int x, int z) { leader.x.part.pixel=x; leader.z.part.pixel=z; }
static void expect(int x, int z) { assert(leader.x.part.pixel==x && leader.z.part.pixel==z); }
int main(void) {
    keep=1; position(408,328); enter(); expect(328,488); assert(version && relocated==1 && recentered==1);
    position(408,328); enter(); expect(408,328); assert(relocated==1);
    version=0; position(40,296); enter(); expect(184,280); assert(relocated==2);
    version=0; position(136,200); enter(); expect(184,280); assert(relocated==3);
    version=0; position(392,200); enter(); expect(472,280); assert(relocated==4);
    version=0; keep=0; position(408,328); enter(); expect(408,328); assert(version && relocated==4);
    keep=1; enter(); expect(408,328); assert(relocated==4);
    return 0;
}
'''
    path = tmp_path / 'migration.c'
    path.write_text(source)
    exe = tmp_path / 'migration'
    subprocess.run(['cc', '-std=c99', '-Wall', '-Werror', str(path), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
