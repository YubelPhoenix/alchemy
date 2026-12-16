import unittest
from check_growth import compare

class GrowthTests(unittest.TestCase):
    def test_unchanged_tight(self):
        self.assertFalse(compare({'a':31956},{'a':31956})[1])
    def test_tight_growth(self):
        self.assertTrue(compare({'a':31956},{'a':31957})[1])
    def test_tight_reduction(self):
        self.assertFalse(compare({'a':31956},{'a':31955})[1])
    def test_new_tight(self):
        self.assertTrue(compare({'a':100},{'a':100,'b':32700})[1])
    def test_new_safe(self):
        self.assertFalse(compare({'a':100},{'a':100,'b':1000})[1])
    def test_missing(self):
        self.assertTrue(compare({'a':100,'b':100},{'a':100})[1])
    def test_threshold_exact(self):
        self.assertFalse(compare({'a':30000},{'a':30720})[1])
    def test_threshold_cross(self):
        self.assertTrue(compare({'a':30000},{'a':30721})[1])
    def test_overflow(self):
        self.assertTrue(compare({'a':32000},{'a':32769})[1])
    def test_growth_with_reserve(self):
        self.assertFalse(compare({'a':100},{'a':200})[1])

if __name__ == '__main__':
    unittest.main()
