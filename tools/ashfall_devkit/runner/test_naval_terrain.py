from stock_terrain_fixture import stock_root
import unittest
from naval_terrain import Terrain, water, land


class NavalTerrain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = Terrain(stock_root())

    def test_native_collision_classes(self):
        self.assertEqual([x for x in range(16) if water(x)], [1,2,3,4,6])
        self.assertEqual([x for x in range(16) if land(x)], list(range(5,13)))

    def test_diagnostic_pair(self):
        t=self.t
        self.assertEqual([t.collision(*p) for p in [(5376,2222),(5352,2222),(5344,2222)]], [3,5,5])
        self.assertTrue(t.dock(5376,2222,-1,0))
        self.assertFalse(t.dock(5376,2222,1,0))
        self.assertFalse(t.dock(5376,2222,1,1))
        self.assertFalse(t.clearance(5352,2222,water))

    def test_boundaries_fail_closed(self):
        t=self.t
        for x,z in [(-1,500),(8192,0),(0,8192)]:
            with self.assertRaises(ValueError): t.collision(x,z)
        self.assertFalse(t.clearance(0,200,water))
        self.assertFalse(t.clearance(8190,200,water))
        with self.assertRaises(ValueError): Terrain(stock_root(), overrides={256:0})

    def test_layer_precedence(self):
        t=self.t
        count=0
        for z in range(2096,2288,4):
            for x in range(5296,5488,4):
                low,high=t.layer_collision(x,z,0),t.layer_collision(x,z,1)
                self.assertEqual(t.collision(x,z),high or low or 7)
                if low and high and low!=high: count+=1
        self.assertGreater(count,0)


if __name__=='__main__': unittest.main()
