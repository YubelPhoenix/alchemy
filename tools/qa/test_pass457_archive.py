"""Compile the new Archive handlers, not a Python copy of their rules."""
from round_anchor import anchored
import unittest
from test_pass295_continuity import section, run_c, ROOT

class Archive(unittest.TestCase):
    @anchored('9113d30f04')  # round guard: checked at its own round
    def test_record_reward_all_flags_and_full_bag(self):
        code=section('umbral_rift.c','static void UmbralRift_ArchiveRecord(s32 flag, s32 msg) {','static struct SceneEntrance sUmbralArchiveEntrances')
        run_c('''#include <assert.h>
typedef int s32; enum { FLAG_RIFT_ARCHIVE_WEST,FLAG_RIFT_ARCHIVE_EAST,FLAG_RIFT_ARCHIVE_CLAIMED,MsgRiftArchiveWest,MsgRiftArchiveEast,MsgRiftArchiveEmpty,MsgRiftArchiveHint,MsgRiftArchiveFull,MsgRiftArchiveReward,ITEM_WATER_OF_LIFE };
static int flags[3],full,attempts,received,shown,started,ended,displayed;
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void FieldMessage_Show(int m,int a){assert(a==1);shown=m;}
static int PartyInventory_Add(int i){assert(i==ITEM_WATER_OF_LIFE);attempts++;if(full)return -1;received++;return 0;}
static void ItemDisplay_ShowItem(int i,int a){assert(i==ITEM_WATER_OF_LIFE&&a==3);displayed++;}
'''+code+'''int main(void){for(int order=0;order<2;order++){flags[0]=flags[1]=flags[2]=attempts=received=started=ended=displayed=0;UmbralRift_ArchiveReward();assert(shown==MsgRiftArchiveHint&&attempts==0);if(order)UmbralRift_ArchiveEast();else UmbralRift_ArchiveWest();assert(flags[order]&&!flags[!order]);UmbralRift_ArchiveReward();assert(shown==MsgRiftArchiveHint&&attempts==0);if(order)UmbralRift_ArchiveWest();else UmbralRift_ArchiveEast();assert(flags[0]&&flags[1]);full=1;UmbralRift_ArchiveReward();assert(shown==MsgRiftArchiveFull&&!flags[2]&&attempts==1&&received==0);full=0;UmbralRift_ArchiveReward();assert(shown==MsgRiftArchiveReward&&flags[2]&&received==1&&displayed==1);UmbralRift_ArchiveReward();assert(shown==MsgRiftArchiveEmpty&&attempts==2&&received==1&&started==ended);}return 0;}''')
    def test_offer_decline_and_accept(self):
        code=section('umbral_rift.c','static void UmbralRift_EnterArchive(void) {','static struct SceneEntrance sUmbralMemoryEntrances')
        run_c('''#include <assert.h>
enum {MsgRiftArchiveOffer,ACTOR_PARTY_LEADER,SE_WARP,UMBRAL_MEMORY_TO_ARCHIVE};static int choice,exit_req,sounds,started,ended;
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void Event_SetMessageId(int m){assert(m==MsgRiftArchiveOffer);}static void Event_OpenMessage(int a,int b){assert(a==ACTOR_PARTY_LEADER&&b==0);}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(a==ACTOR_PARTY_LEADER&&b==0);return choice;}
static void Sound_PlaySong(int s){assert(s==SE_WARP);sounds++;}static void Import_EventSetExitRequest(int e){assert(e==UMBRAL_MEMORY_TO_ARCHIVE);exit_req++;}
'''+code+'''int main(void){choice=1;UmbralRift_EnterArchive();assert(exit_req==0&&sounds==0&&started==1&&ended==1);choice=0;UmbralRift_EnterArchive();assert(exit_req==1&&sounds==1&&started==2&&ended==2);return 0;}''')
    def test_routes_and_shortcut_guard(self):
        s=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text();f=(ROOT/'games/tbs/src/field/scenes.s').read_text()
        for route in ['UMBRAL_MEMORY_TO_ARCHIVE, UmbralArchive, ENTRANCE_DEFAULT','UMBRAL_ARCHIVE_TO_MEMORY, UmbralMemory, UMBRAL_MEMORY_FROM_ARCHIVE','UMBRAL_MEMORY_TO_MAZE, UmbralMaze, UMBRAL_MAZE_FROM_TOP_DOOR','UMBRAL_MEMORY_TO_STAIR, UmbralFountain, UMBRAL_FOUNTAIN_FROM_RIGHT_ARCH','EDITOR_MAZE_TO_HARMEL_WEST, EditorExportTrial, ENTRANCE_DEFAULT','EDITOR_MAZE_TO_HARMEL_EAST, EditorExportTrial, EDITOR_HARMEL_FROM_EAST']:
            self.assertIn('SCENE_EXIT('+route+')',s)
        self.assertIn('scene UmbralArchive, 0x3d5, 0x47, 1, 0xfd',f)
        self.assertIn('TRIGGER_EXIT, UMBRAL_ARCHIVE_TO_MEMORY, CONDITION_ALWAYS',s)
        self.assertIn('UMBRAL_SCENE_IS(UmbralMemory) && gSaveBlock.entrance == ENTRANCE_DEFAULT',s)
        self.assertIn('UMBRAL_MEMORY_FROM_ARCHIVE = 2',s)
if __name__=='__main__':unittest.main()


def test_redeveloped_shelves_and_exit():
    """The actual registered map has solid shelves, not false decorative obstacles."""
    import json, sys
    sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
    from mapfab import Source
    spec = json.loads((ROOT/'docs/rift-redevelopment/archive-pass459-round116.json').read_text())
    source = Source.get('fab_rift_archive')
    assert (source.W, source.H) == tuple(spec['size'])
    ops = spec['sections'][0]['ops']
    from mapfab import Library
    lib = Library(spec['library'], mixed=True)
    furniture = [o for o in ops if o.get('solid_base')]
    assert sum(o['prefab'] == 'vault_bookcase' for o in furniture) == 10
    assert sum(o['prefab'] == 'palace_reading_table' for o in furniture) == 3
    assert sum(o['prefab'] == 'palace_cupboard' for o in furniture) == 2
    footprints = set()
    for o in furniture:
        x, y = o['at']; w, h = lib.prefabs[o['prefab']]['rect'][2:]
        for yy in range(y, y+h):
            for xx in range(x, x+w):
                assert (xx, yy) not in footprints
                footprints.add((xx, yy))
                assert source.grounded(0, xx, yy, 0)[1:] == (255 if yy == y+h-1 else 0, (0, 0, 0, 0))
                assert source.cell(2, xx, yy)[1] == 0
        for xx in range(x, x+w):
            assert not source.transparent(2, source.cell(2, xx, y+h-1)[0] & 4095)
    for x, y in [(8, 17), (42, 13), (19, 7), (19, 35)]:
        assert source.grounded(0, x, y, 0)[1:] == (0, (0, 0, 0, 0))
    triggers = {(x, y, source.grounded(0, x, y, 0)[1])
                for y in range(source.H) for x in range(source.W)
                if 1 <= source.grounded(0, x, y, 0)[1] < 240}
    assert triggers == {(x, 37, 1) for x in range(17, 21)}


def test_furniture_overlay_donor_and_overlap_guards():
    import copy, json, sys, pytest
    sys.path.insert(0, str(ROOT/'tools/ashfall_devkit/map_factory'))
    import mapfab
    spec = json.loads((ROOT/'docs/rift-redevelopment/archive-pass457.json').read_text())
    good = mapfab.Builder(spec); good.build()
    # Native floor is not replaced by donor room art. Only its blocking bit changes.
    bare_spec = copy.deepcopy(spec)
    bare_spec['sections'][0]['ops'] = [o for o in bare_spec['sections'][0]['ops'] if not o.get('solid_base')]
    bare = mapfab.Builder(bare_spec); bare.build()
    ga, ba = mapfab.scene_data(good), mapfab.scene_data(bare)
    for op in spec['sections'][0]['ops']:
        if not op.get('solid_base'): continue
        x, y = op['at']; w, h = good.lib.prefabs[op['prefab']]['rect'][2:]
        for yy in range(y, y+h):
            for xx in range(x, x+w):
                k = yy*good.m.W+xx
                a = good.tables.mt[good.m.layers[0][k][0]&4095]
                b = bare.tables.mt[bare.m.layers[0][k][0]&4095]
                # Compare RGB pixels rather than local palette/tile indices.
                import viewer
                for e, f in zip(a,b):
                    pa = viewer.tile_pixels(ga['art'],512+(e&1023),e)
                    pb = viewer.tile_pixels(ba['art'],512+(f&1023),f)
                    assert [ga['palette'][(e>>12)*16+i] for i in pa] == [ba['palette'][(f>>12)*16+i] for i in pb]
    bad = copy.deepcopy(spec)
    bad['sections'][0]['ops'].insert(-1, copy.deepcopy(next(o for o in bad['sections'][0]['ops'] if o.get('solid_base'))))
    with pytest.raises(mapfab.FabError, match='overlaps'):
        mapfab.Builder(bad).build()
    bad = copy.deepcopy(spec)
    next(o for o in bad['sections'][0]['ops'] if o.get('solid_base'))['palette_scale'] = [101, 50, 20]
    with pytest.raises(mapfab.FabError, match='palette_scale'):
        mapfab.Builder(bad).build()
