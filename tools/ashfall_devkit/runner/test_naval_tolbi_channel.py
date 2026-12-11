from stock_terrain_fixture import stock_root
import unittest
import numpy as np
from scipy.ndimage import label, minimum_filter
from naval_landmass import raster
from naval_terrain import Terrain, water
from naval_tolbi_channel import plan, START, BOUNDS


class TolbiChannelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terrain = Terrain(stock_root())
        cls.route = plan(cls.terrain)

    def test_exact_cardinal_steps_and_reverse(self):
        steps = {'LEFT': (-5, 0), 'RIGHT': (5, 0), 'UP': (0, -5), 'DOWN': (0, 5)}
        x, z = (4*v for v in START)
        n = 0
        for leg in self.route['legs']:
            dx, dz = steps[leg['key']]
            self.assertGreater(leg['frames'], 0)
            for _ in range(leg['frames']):
                x += dx; z += dz; n += 1
                self.assertTrue(BOUNDS[0]*4 <= x <= BOUNDS[2]*4)
                self.assertTrue(BOUNDS[1]*4 <= z <= BOUNDS[3]*4)
                # Scalar 25-point checks, independent of the planner raster.
                self.assertTrue(self.terrain.clearance(x//4, z//4, water, 8))
            self.assertEqual([x/4, z/4], leg['end'])
        self.assertEqual(n, self.route['frames'])
        self.assertEqual([x/4, z/4], self.route['goal'])
        for leg in reversed(self.route['legs']):
            dx, dz = steps[leg['key']]
            x -= dx*leg['frames']; z -= dz*leg['frames']
        self.assertEqual((x,z), tuple(4*v for v in START))

    def test_goal_in_main_ocean_and_wide_water(self):
        m = raster(self.terrain)
        nav = minimum_filter(((m>=1)&(m<=4))|(m==6), size=5, mode='constant', cval=0)
        labels, _ = label(nav)
        counts = np.bincount(labels.ravel()); counts[0] = 0
        x,z = (int(v)//4 for v in self.route['goal'])
        self.assertEqual(labels[z,x], counts.argmax())
        self.assertTrue(nav[z-32:z+33,x-32:x+33].all())
        self.assertTrue(((m[z-32:z+33,x-32:x+33]>=1)&(m[z-32:z+33,x-32:x+33]<=4)).all())

if __name__ == '__main__': unittest.main()
