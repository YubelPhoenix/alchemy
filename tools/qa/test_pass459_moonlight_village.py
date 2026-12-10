"""Static source acceptance for the linked moonlight village."""
import sys,tempfile,unittest
from PIL import Image
from pathlib import Path
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import moonlight_village as v
import mapfab,core,sim,viewer,terrain

class Village(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.out=Path(cls.tmp.name);cls.d=v.build(cls.out)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_graphics_budget(self):
        r=self.d['report'];self.assertLessEqual(r['tiles'],1024);self.assertLessEqual(r['palette_rows'],14)
        self.assertLessEqual(r['animation_frames_in_sheet_d'],512);self.assertEqual(r['unresolved_tile_words'],0)
        self.assertEqual(r['colour_merge_steps'],0)
        with Image.open(self.out/'palette.png') as im:
            self.assertTrue(all(c%8==0 for c in im.getpalette()))
    def test_headwater_has_separate_architecture_and_reachable_doors(self):
        def rect(r):
            x,y,w,h=r
            return {(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        water=rect(self.d['spring'])|rect(self.d['spring_ridge'])
        self.assertTrue(set(map(tuple,self.d['spring_mouth'])) <= water)
        buildings=self.d['buildings']; placed=set()
        for name,box in buildings.items():
            area=rect(box)
            self.assertFalse(area & water,name)
            self.assertFalse(area & placed,name)
            placed |= area
        self.assertEqual(len(buildings),5)
        # Preserve every building ID and its reciprocal return coordinate.
        tables=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
        exterior=tables.split('sNorthroadMoonlightVillageEntrances[] = {',1)[1].split('};',1)[0]
        for name,(x,y) in v.DOORS.items():
            self.assertIn(f'{{ {v.DOOR_IDS[name]}, CONDITION_ALWAYS, {16*x+8}, {48 if y<=v.EDGE else 0}, {16*(y+1)+8},',exterior)

    def test_nythera_local_palette_and_concealed_name(self):
        path=self.out/'indoor.png'; v.interior_palette(path)
        stock=ROOT/'games/tbs/src/graphics/tileset/set_52/palette.png'
        registered=ROOT/'games/tbs/src/map/fab_moonlight_inn/palette.png'
        with Image.open(stock) as a, Image.open(registered) as b, Image.open(path) as c:
            self.assertEqual(b.getpalette(),c.getpalette())
            self.assertNotEqual(a.getpalette(),b.getpalette())
            self.assertEqual(list(a.getdata()),list(b.getdata()))
            for i in range(0,224,16):self.assertEqual(a.getpalette()[3*i:3*i+3],b.getpalette()[3*i:3*i+3])
            self.assertTrue(all(x%8==0 for x in b.getpalette()))
        maps=(ROOT/'games/tbs/src/field/maps.c').read_text()
        for i in range(978,982):self.assertIn(f'{{{{{i}, 994, 340, 341, 342, 343}}}}',maps)
        self.assertEqual(maps.count(', 994,'),4)
        text=(ROOT/'games/tbs/text/en.po').read_text()
        self.assertIn('msgctxt "MsgMoonlightAreaLabel"\nmsgid "13091"\nmsgstr "Nythera"',text)
        self.assertNotIn('Jezera',text)

    def test_fog_layer_is_hardware_alpha(self):
        px,py,pw,ph=v.POND
        fog=set(self.d['mist']['destination_tiles'])
        # BG1 is exclusively cloud artwork outside the pond; the underlying
        # village foreground and the original pond tiles stay independent.
        for y,row in enumerate(self.d['metatile_words'][2]):
            for x,words in enumerate(row):
                if not(px<=x<px+pw and py<=y<py+ph):
                    self.assertTrue(all(w&1023 in fog for w in words))
                else:
                    self.assertFalse(any(w&1023 in fog for w in words))
        state=viewer.blend_inventory((self.out/'blend.tsv').read_text())
        self.assertEqual(state['effect'],'alpha')
        self.assertEqual(state['firstTargets'],['BG1'])
        self.assertEqual(state['alpha'],0xc04)
        self.assertEqual(self.d['priority'],[3,2,1])
    def test_waterfall_import_and_collision(self):
        self.assertIn('tbs/map_020',self.d['source_maps'])
        self.assertEqual(self.d['waterfall'],list(v.WATERFALL))
        self.assertGreater(self.d['report']['animation_frames_in_sheet_d'],111)
        blocked=set(map(tuple,self.d['blocked']))
        self.assertTrue({(x,y) for x in range(15,20) for y in range(15,20)} <= blocked)
        self.assertFalse(blocked & v.VIEWPOINTS)
        self.assertTrue((self.out/'tileset_anims.tsv').read_text().count('frame')>0)
    def test_spring_water_and_cascade_have_real_animation_targets(self):
        ux,uy,uw,uh=v.SPRING
        self.assertEqual(self.d['spring'],list(v.SPRING))
        blocked=set(map(tuple,self.d['blocked']))
        self.assertTrue({(x,v.ground_y(y)) for x in range(ux,ux+uw) for y in range(uy,uy+uh)} <= blocked)
        frames={}
        for line in (self.out/'tileset_anims.tsv').read_text().splitlines():
            f=line.split('\t')
            if f[0]=='frame':frames.setdefault(int(f[3],0),set()).add(int(f[1],0))
        moving={dst for dst,src in frames.items() if len(src)>1}
        for rect in (v.SPRING,(v.WATERFALL[4],v.WATERFALL[5],v.WATERFALL[2],v.WATERFALL[3])):
            x,y,w,h=rect
            words={word&1023 for li in (0,1,2) for row in self.d['metatile_words'][li][y:y+h] for cell in row[x:x+w] for word in cell}
            self.assertTrue(words & moving,rect)
        self.assertEqual(uy+uh,v.WATERFALL[-1])
    def test_village_fog_animation_and_capacity(self):
        mist = self.d['mist']
        self.assertEqual(mist['donor'], 'tla/map_220')
        self.assertGreater(len(mist['sites']), v.W*v.H//2)
        self.assertGreater(len(mist['dense_sites']), 0)
        self.assertLessEqual(max(mist['destination_tiles']), 1023)
        self.assertLessEqual(max(mist['ram_tiles']), 511)
        script = (self.out/'tileset_anims.tsv').read_text()
        dest = set(mist['destination_tiles'])
        frames = [line.split('\t') for line in script.splitlines() if line.startswith('frame\t')]
        motion = [f for f in frames if int(f[3], 0) in dest]
        self.assertEqual(len(motion), mist['frames'])
        self.assertEqual(len({int(f[1], 0) for f in motion}), mist['frames'])
        self.assertTrue(all(int(f[2], 0) == len(dest) for f in motion))
        self.assertTrue(all(int(f[4], 0) > 0 for f in motion))

    def test_native_movement(self):
        # Use the actual encoded-source grid, not the design BFS.
        _,cells,_=viewer.grid((self.out/'map.txt').read_text())
        m=core.Map.__new__(core.Map);m.cells=cells;m.d=dict(cells=cells,shapes=viewer.table((self.out/'shapes.tsv').read_text(),['u8']*4),
            header=[0,0,2*v.W,2*v.H,3,2,1,1,1,1,0,0],layers=[[0,0,16,16,0,0,255,255],[2*v.W,0,16,16,0,0,255,255],[0,2*v.H,16,16,0,0,255,255]])
        m.terrain=terrain;m.lookup=mapfab.project().terrain_tables();m.gx0=m.gz0=0;m.gx1=v.W;m.gz1=v.H
        seen,_=sim.reach(m,[v.ENTRY],dynamic_blocked=v.NPCS)
        self.assertTrue(v.VIEWPOINTS <= seen)
        self.assertTrue(all((x,v.EDGE-3) in seen and (x,v.EDGE+1) in seen for sx in v.STAIRS for x in (sx+1,sx+2)))
        self.assertTrue(all(not sim.edge(m,x,v.EDGE+1,'N') for x in range(1,v.W-1) if x not in {x for sx in v.STAIRS for x in (sx+1,sx+2)} and (x,v.EDGE) not in v.FACILITY_DOORS))
        self.assertTrue(v.FACILITY_DOORS <= seen)
        for x,y in v.FACILITY_DOORS:
            self.assertTrue(sim.edge(m,x,y+1,'N'),(x,y,'N'))
            self.assertFalse(sim.edge(m,x,y,'N'),(x,y,'upper terrace'))
        self.assertEqual(len(seen),self.d['reachable_cells'])
        for sx in v.STAIRS:
            for x in (sx+1,sx+2):
                for y in range(v.EDGE-3,v.EDGE+1):
                    self.assertTrue(sim.edge(m,x,y,'S'),(x,y,'S'))
                    self.assertTrue(sim.edge(m,x,y+1,'N'),(x,y+1,'N'))
        self.assertTrue(set(v.DOORS.values())<seen)
        px,py,pw,ph=v.POND;self.assertFalse(seen&{(x,y) for y in range(py,py+ph) for x in range(px,px+pw)})
        for x,y in v.NPCS:self.assertTrue(any((x+dx,y+dy) in seen for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]))
    def test_local_registration(self):
        self.assertTrue(self.d['registered'])
        directory=(ROOT/'games/tbs/src/system/resource/directory.s').read_text()
        self.assertIn('resource Field_FabMoonlightVillage, Field_FabMoonlightVillage',directory)
        registered=ROOT/'games/tbs/src/map/fab_moonlightvillage/map.txt'
        self.assertEqual(registered.read_text(),(self.out/'map.txt').read_text())
        _,cells,_=viewer.grid(registered.read_text())
        for name,(x,y) in v.DOORS.items():
            self.assertEqual(cells[y*128+x][1],v.DOOR_IDS[name])
        tables=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
        for name in ('KeeperHome','Inn','WesternHome','EasternHome','MeetingHouse'):
            self.assertIn('NorthroadMoonlight'+name+'Exits',tables)
        for x,y in v.FACILITY_DOORS:
            self.assertEqual(cells[y*128+x][1],v.FACILITY_EXIT)
        self.assertIn('SCENE_EXIT(7, NorthroadNytheraAccess, 1)',tables)
        self.assertIn('SCENE_EXIT(1, NorthroadMoonlightVillage, 7)',tables)
        self.assertEqual(cells[v.ENTRY[1]*128+v.ENTRY[0]][1],1)
        self.assertIn("SCENE_EXIT(1, WorldMap, WORLD_MAP_FROM_MOONLIGHT_VILLAGE)",tables)
        # Baked Garoh art must not receive a second global tint.
        self.assertNotIn('SceneId_NorthroadMoonlightVillage',(ROOT/'games/tbs/include/ashfall_day_night.h').read_text())

    def test_terrace_actors_ground_relative_and_inn_service(self):
        tables=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
        actors=tables.split('sNorthroadMoonlightVillageActors[] = {',1)[1].split('};',1)[0]
        # Spawn adds terrain height; nonzero template height would float.
        self.assertNotIn('PIXELS(48)',actors)
        self.assertEqual(actors.count('PIXELS(0)'),10)
        self.assertIn('IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN)',actors)
        inn=tables.split('sNorthroadMoonlightInnActors[] = {',1)[1].split('};',1)[0]
        self.assertIn('PIXELS(152), PIXELS(0), PIXELS(120)',inn)
        self.assertIn('EVENT(Northroad_TalkMoonlightInn)',tables)
        service=(ROOT/'games/tbs/src/scene/northroad.c').read_text()
        self.assertIn('Inn_CheckIn(INN_MOONLIGHT_VILLAGE, ACTOR_FIRST_PLACED)',service)
        price=(ROOT/'games/tbs/src/shop/shop/inn.c').read_text()
        self.assertIn('if (innId == INN_MOONLIGHT_VILLAGE)\n    return 10;',price)


    def test_first_arrival_dialogue_and_dry_retreat(self):
        c=(ROOT/'games/tbs/src/scene/northroad.c').read_text()
        intro=c.split('static void Northroad_MoonlightFirstArrival(void) {',1)[1].split('s32 Northroad_Initialize',1)[0]
        for name in ('Apology','Isaac','Fascination','Aftermath'):
            self.assertIn('MsgMoonlightFirstAttack'+name,intro)
        self.assertEqual(intro.count('Event_ShowMessageThenWait(ACTOR_PARTY_LEADER, 0, 2)'),2)
        self.assertIn('Actor_ReleaseById(ACTOR_MOONLIGHT_BURGUNDY)',intro)
        path={(18,y) for y in range(26,30)} | {(x,26) for x in range(14,19)} | {(14,y) for y in range(19,27)}
        self.assertFalse(path & (set(map(tuple,self.d['blocked'])) | set(v.NPCS)))
        self.assertIn('tla/map_054',self.d['source_maps'])
        self.assertIn('tla/map_055',self.d['source_maps'])
        rules=(ROOT/'games/tbs/src/overworld/scene_rules.s').read_text()
        for room in ('Village','KeeperHome','Inn','WesternHome','EasternHome','MeetingHouse'):
            self.assertIn('scene_name NorthroadMoonlight'+room+', -1, 10632',rules)

if __name__=='__main__':unittest.main()
