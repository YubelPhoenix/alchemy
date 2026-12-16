from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from scipy.ndimage import label
from naval_extended_ports import audit,masks,check_route,ANCHOR
from naval_extended_world import build,EXTENT

class ExtendedPorts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.r=audit(stock_root());_,_,_,geometry,cells=build(stock_root())
        cls.m,cls.sea,cls.land=masks(cls.t,geometry,cells);cls.cells=cells
    def test_exact_cardinal_route_independent_hull_and_reverse(self):
        route=self.r['regions'][0]['route'];self.assertIsNotNone(route)
        pos=np.array(ANCHOR,dtype=int)*4;counts=0
        for leg in route['legs']:
            delta=np.array({'UP':(0,-5),'DOWN':(0,5),'LEFT':(-5,0),'RIGHT':(5,0)}[leg['key']])
            for _ in range(leg['frames']):
                pos+=delta;counts+=1;x,z=pos//16
                self.assertTrue(self.sea[z,x]);self.assertTrue(np.isin(self.m[z-2:z+3,x-2:x+3],[1,2,3,4,6]).all())
                for b in range(z-2,z+3):
                    for a in range(x-2,x+3):
                        if a>=2048 or b>=2048:self.assertTrue(self.cells[b//8,a//8])
            self.assertEqual(list(pos//4),leg['end'])
        self.assertEqual(counts,route['frames']);self.assertEqual(list(pos//4),self.r['regions'][0]['water'])
        rev=check_route(self.sea,route['points'][::-1]);self.assertEqual(rev['frames'],counts);self.assertEqual(rev['legs'][-1]['end'],list(ANCHOR))
    def test_docks_and_ten_destinations(self):
        self.assertEqual(sum(len(r['sites']) for r in self.r['regions']),10)
        for r in self.r['regions']:
            x,z=r['water'];dx,dz=r['direction'];self.assertTrue(self.sea[z//4,x//4])
            self.assertEqual(r['land'],[x+24*dx,z+24*dz]);self.assertEqual(r['egress'],[x+32*dx,z+32*dz])
            for k in range(24,49,4):self.assertTrue(self.land[(z+k*dz)//4,(x+k*dx)//4])
            for site,path in zip(r['sites'],r['walk_paths']):
                self.assertEqual(path[0],r['egress']);self.assertEqual(path[-1],site['position']);self.assertGreaterEqual(site['clearance_px'],24)
                self.assertTrue(all(self.land[b//4,a//4] for a,b in path));self.assertTrue(all(abs(a-c)+abs(b-d)==4 for (a,b),(c,d) in zip(path,path[1:])))
    def test_disconnected_namaris_is_not_routed(self):
        r=self.r['regions'][1];self.assertIsNone(r['route']);self.assertEqual(r['reachable_dock_candidates'],0)
        self.assertEqual(r['four_pixel_connected_dock_candidates'],0)
        self.assertGreater(r['dock_candidates'],0)
    def test_reject_unsafe_route(self):
        with self.assertRaises(AssertionError):check_route(self.sea,[[0,0],[5,0]])
        with self.assertRaises(AssertionError):check_route(self.sea,[[0,0],[5,5]])
