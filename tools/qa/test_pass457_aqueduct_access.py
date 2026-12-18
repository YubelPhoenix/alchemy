from test_pass295_continuity import SC,section,run_c
ROOT=SC.parents[1]
def test_reciprocal_and_label():
    world=(SC/'world_map.c').read_text(); dungeon=(SC/'gaol.c').read_text(); rules=(ROOT/'src/overworld/scene_rules.s').read_text(); text=(ROOT/'text/en.po').read_text()
    assert 'SCENE_EXIT(WORLD_MAP_TO_AQUEDUCT, AqueductGallery, 1)' in world
    assert 'SCENE_EXIT(1,WorldMap,WORLD_MAP_FROM_AQUEDUCT)' in dungeon
    assert 'SCENE_EXIT(WORLD_MAP_TO_LAMAKAN_DESERT_EAST, LamakanDesertEast,' in world
    assert '{WORLD_MAP_FROM_AQUEDUCT, CONDITION_ALWAYS, 6944, 0, 1732,' in world
    assert 'msgid "12468"\nmsgstr "Sunken Aqueduct"' in text
    assert all(f'scene_name {room}, -1, {12468-2459}' in rules for room in ('AqueductGallery','AqueductRegulator'))
    lines=(ROOT/'src/map/map_editor_aqueductgallery/map.txt').read_text().splitlines()[1:]
    # Exit 1 cells: behaviour 1 on a flat shape. (Was "shape index 1": the rebuilt gallery's shape table numbers
    # its flat shape 0; the requirement, a flat exit, is unchanged. Claude, Dec 8.)
    shapes=[tuple(map(int,l.split('\t'))) for l in (ROOT/'src/map/map_editor_aqueductgallery/shapes.tsv').read_text().splitlines()[1:] if l.strip()]
    for x in (17,18):                                            # the three-room layout's way in (December 15)
        cell=tuple(int(v,16) for v in lines[30].split()[x].split(':'))
        assert cell[1]==1 and shapes[cell[2]]==(0,0,0,0) and cell[0]!=0, cell
def test_icon_gate():
    body=section('world_map.c','#define AQUEDUCT_ICON_X','/* Hidden until a resident of Xian')
    run_c('''#include <assert.h>\n#include <stddef.h>\n#define PIXELS(x) ((x)*65536)\nenum{FLAG_WORLD_MAP_ORDINARY_ACTORS,FLAG_HYDROS_STATUES_DEFEATED,ACTOR_TO_AQUEDUCT,WORLD_MAP_TO_AQUEDUCT,SE_MAP_EXIT};
struct Actor {struct {int fixed;} x,z;}; static struct Actor icon;static int flags[2],present,requests,songs;
static int GameFlag_Get(int f){return flags[f];}static struct Actor* Actor_Lookup(int a){assert(a==ACTOR_TO_AQUEDUCT);return present?&icon:NULL;}static void Sound_PlaySong(int s){assert(s==SE_MAP_EXIT);songs++;}static void Import_EventSetExitRequest(int e){assert(e==WORLD_MAP_TO_AQUEDUCT);requests++;}
'''+body+'''\nint main(void){icon.x.fixed=PIXELS(6992);icon.z.fixed=PIXELS(1732);present=1;WorldMap_EnterAqueduct();assert(!requests);flags[0]=1;WorldMap_EnterAqueduct();assert(!requests);flags[1]=1;present=0;WorldMap_EnterAqueduct();assert(!requests);present=1;icon.z.fixed--;WorldMap_EnterAqueduct();assert(!requests);icon.z.fixed++;WorldMap_EnterAqueduct();assert(requests==1&&songs==1);return 0;}''')
