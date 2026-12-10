"""Static source acceptance for the linked moonlight village (Nythera), rebuilt layout of December 9, 2026."""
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
    def test_layout_architecture_and_reachable_doors(self):
        """Approved December 9 layout: separate buildings, never on water, every door's reciprocal arrival."""
        def rect(r):
            x,y,w,h=r
            return {(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        wx,wy,ww,wh=v.WATERFALL[4],v.WATERFALL[5],v.WATERFALL[2],v.WATERFALL[3]
        water=rect((wx,wy,ww,wh))|rect(v.POND)
        buildings=self.d['buildings']; placed=set()
        for name,box in buildings.items():
            area=rect(box)
            self.assertFalse(area & water,name)
            self.assertFalse(area & placed,name)
            placed |= area
        self.assertEqual(len(buildings),5)
        tables=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
        exterior=tables.split('sNorthroadMoonlightVillageEntrances[] = {',1)[1].split('};',1)[0]
        for name,(x,y) in v.DOORS.items():
            up=x in v.LIP and y<=v.LIP[x]+v.SH
            self.assertIn(f'{{ {v.DOOR_IDS[name]}, CONDITION_ALWAYS, {16*x+8}, {v.HEIGHT*8 if up else 0}, {16*(y+1)+8},',exterior)
        (fx,fy),=v.FACILITY_DOORS
        self.assertIn(f'{{ 7, CONDITION_ALWAYS, {16*fx+8}, 0, {16*(fy+1)+8},',exterior)
        # The cliff steps: no single straight band.
        self.assertGreaterEqual(len(set(v.LIP.values())),5)

    def test_reflection_plane_and_no_tile_grid_fog(self):
        """BG2 holds only the Moon Pool's water, drawn in front of its reflection on BG3 (Garoh's own order); the
        rejected tile-grid cloud layer and its blend are gone (the drifting fog is a separate, coordinated change)."""
        px,py,pw,ph=v.POND
        for y,row in enumerate(self.d['metatile_words'][1]):
            for x,words in enumerate(row):
                if not(px<=x<px+pw and py<=y<py+ph):self.assertFalse(any(words),(x,y))
        self.assertTrue(any(any(w) for row in self.d['metatile_words'][1][py:py+ph] for w in row[px:px+pw]))
        self.assertNotIn('mist',self.d)
        self.assertNotIn('tla/map_220',self.d['source_maps'])
        state=viewer.blend_inventory((self.out/'blend.tsv').read_text())
        self.assertNotEqual(state.get('effect'),'alpha')
        self.assertEqual(self.d['priority'],[3,2,1])

    def test_waterfall_never_meets_the_pool(self):
        self.assertIn('tbs/map_020',self.d['source_maps'])
        self.assertEqual(self.d['waterfall'],list(v.WATERFALL))
        blocked=set(map(tuple,self.d['blocked']))
        wx,wy,ww,wh=v.WATERFALL[4],v.WATERFALL[5],v.WATERFALL[2],v.WATERFALL[3]
        px,py,pw,ph=v.POND
        self.assertTrue({(x,y) for x in range(wx,wx+ww) for y in range(0,py)} <= blocked)
        self.assertGreater(py,wy+wh)                 # rows of boulders between the basin and the still water
        self.assertFalse(blocked & v.VIEWPOINTS)
        frames={}
        for line in (self.out/'tileset_anims.tsv').read_text().splitlines():
            f=line.split('\t')
            if f[0]=='frame':frames.setdefault(int(f[3],0),set()).add(int(f[1],0))
        moving={dst for dst,src in frames.items() if len(src)>1}
        words={w&1023 for li in (0,1,2) for row in self.d['metatile_words'][li][wy:wy+wh] for cell in row[wx:wx+ww] for w in cell}
        self.assertTrue(words & moving)

    def test_native_movement(self):
        # Use the actual encoded-source grid, not the design BFS.
        _,cells,_=viewer.grid((self.out/'map.txt').read_text())
        m=core.Map.__new__(core.Map);m.cells=cells;m.d=dict(cells=cells,shapes=viewer.table((self.out/'shapes.tsv').read_text(),['u8']*4),
            header=[0,0,2*v.W,2*v.H,3,2,1,1,1,1,0,0],layers=[[0,0,16,16,0,0,255,255],[2*v.W,0,16,16,0,0,255,255],[0,2*v.H,16,16,0,0,255,255]])
        m.terrain=terrain;m.lookup=mapfab.project().terrain_tables();m.gx0=m.gz0=0;m.gx1=v.W;m.gz1=v.H
        seen,_=sim.reach(m,[v.ENTRY],dynamic_blocked=v.NPCS)
        self.assertTrue(v.VIEWPOINTS <= seen)
        treads={x for sx in v.STAIRS for x in (sx,sx+1)}
        for sx in v.STAIRS:
            ey=v.LIP[sx]+v.SH
            for x in (sx,sx+1):
                self.assertIn((x,ey-2),seen); self.assertIn((x,ey+2),seen)
                for y in range(ey-2,ey+2):
                    self.assertTrue(sim.edge(m,x,y,'S'),(x,y,'S'))
                    self.assertTrue(sim.edge(m,x,y+1,'N'),(x,y+1,'N'))
        # Retaining edges: nowhere else climbs from the lower ground onto a terrace.
        for x,lip in v.LIP.items():
            ey=lip+v.SH
            if x in treads or (x,ey) in v.FACILITY_DOORS or x in (0,v.W-1):continue
            self.assertFalse(sim.edge(m,x,ey+1,'N'),(x,ey+1))
        self.assertTrue(v.FACILITY_DOORS <= seen)
        for x,y in v.FACILITY_DOORS:
            self.assertTrue(sim.edge(m,x,y+1,'N'),(x,y,'N'))
            self.assertFalse(sim.edge(m,x,y,'N'),(x,y,'upper terrace'))
        self.assertEqual(len(seen),self.d['reachable_cells'])
        self.assertTrue(set(v.DOORS.values())<seen)
        px,py,pw,ph=v.POND
        self.assertFalse(seen&{(x,y) for y in range(py,py+ph) for x in range(px,px+pw) if not(x in v.LIP and y<=v.LIP[x]+v.SH)})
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
        path=v.JEZERA_CELLS        # mid-screen staging of December 9 (Isaac walks to 296,408; she lunges from 296,344)
        for z in ('296, 408','296, 344','296, 376','296, 398','296, 384','232, 344','232, 312'):self.assertIn(z,intro)
        self.assertFalse(path & (set(map(tuple,self.d['blocked'])) | set(v.NPCS)))
        self.assertIn('tla/map_054',self.d['source_maps'])
        self.assertIn('tla/map_055',self.d['source_maps'])
        rules=(ROOT/'games/tbs/src/overworld/scene_rules.s').read_text()
        for room in ('Village','KeeperHome','Inn','WesternHome','EasternHome','MeetingHouse'):
            self.assertIn('scene_name NorthroadMoonlight'+room+', -1, 10632',rules)

if __name__=='__main__':unittest.main()
