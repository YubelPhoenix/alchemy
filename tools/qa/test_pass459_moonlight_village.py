"""Static source acceptance for the unregistered moonlight village prototype."""
import sys,tempfile,unittest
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
    def test_bg2_exclusivity(self):
        px,py,pw,ph=v.POND
        for y,row in enumerate(self.d['metatile_words'][1]):
            for x,words in enumerate(row):
                if not(px<=x<px+pw and py<=y<py+ph):self.assertFalse(any(words))
        self.assertTrue(any(any(w) for row in self.d['metatile_words'][1] for w in row))
    def test_waterfall_import_and_collision(self):
        self.assertIn('tbs/map_060',self.d['source_maps'])
        self.assertEqual(self.d['waterfall'],list(v.WATERFALL))
        self.assertGreater(self.d['report']['animation_frames_in_sheet_d'],111)
        blocked=set(map(tuple,self.d['blocked']))
        self.assertTrue({(x,y) for x in range(15,20) for y in range(15,20)} <= blocked)
        self.assertFalse(blocked & v.VIEWPOINTS)
        self.assertTrue((self.out/'tileset_anims.tsv').read_text().count('frame')>0)
    def test_native_movement(self):
        # Use the actual encoded-source grid, not the design BFS.
        _,cells,_=viewer.grid((self.out/'map.txt').read_text())
        m=core.Map.__new__(core.Map);m.cells=cells;m.d=dict(cells=cells,shapes=viewer.table((self.out/'shapes.tsv').read_text(),['u8']*4),
            header=[0,0,2*v.W,2*v.H,2,3,1,1,1,1,0,0],layers=[[0,0,16,16,0,0,255,255],[2*v.W,0,16,16,0,0,255,255],[0,2*v.H,16,16,0,0,255,255]])
        m.terrain=terrain;m.lookup=mapfab.project().terrain_tables();m.gx0=m.gz0=0;m.gx1=v.W;m.gz1=v.H
        seen,_=sim.reach(m,[v.ENTRY],dynamic_blocked=v.NPCS)
        self.assertTrue(v.VIEWPOINTS <= seen)
        self.assertTrue(all((x,v.EDGE-3) in seen and (x,v.EDGE+1) in seen for sx in v.STAIRS for x in (sx+1,sx+2)))
        self.assertTrue(all(not sim.edge(m,x,v.EDGE+1,'N') for x in range(1,v.W-1) if x not in {x for sx in v.STAIRS for x in (sx+1,sx+2)}))
        self.assertEqual(len(seen),self.d['reachable_cells'])
        for sx in v.STAIRS:
            for x in (sx+1,sx+2):
                for y in range(v.EDGE-3,v.EDGE+1):
                    self.assertTrue(sim.edge(m,x,y,'S'),(x,y,'S'))
                    self.assertTrue(sim.edge(m,x,y+1,'N'),(x,y+1,'N'))
        self.assertTrue(set(v.DOORS.values())<seen)
        px,py,pw,ph=v.POND;self.assertFalse(seen&{(x,y) for y in range(py,py+ph) for x in range(px,px+pw)})
        for x,y in v.NPCS:self.assertTrue(any((x+dx,y+dy) in seen for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]))
    def test_no_registration(self):
        self.assertFalse(self.d['registered'])
        self.assertNotIn('Field_FabMoonlightVillage',(ROOT/'games/tbs/src/field/maps.c').read_text())

if __name__=='__main__':unittest.main()
