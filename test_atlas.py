import unittest
from math import log
from fractions import Fraction
import filme as f
from diagnostico import teste, ordem


class FilmTests(unittest.TestCase):
    def test_moments(self):
        for p in (f.A, f.B):
            self.assertEqual([f.mom(p, j) for j in range(3)],
                             [1, 1, 1 + Fraction(35, 256)])

    def test_identity(self):
        for n in range(801):
            t = n / 100
            self.assertAlmostEqual(f.trans(f.A,t)-f.trans(f.B,t), f.delta(t), places=14)

    def test_crossing(self):
        self.assertAlmostEqual(f.root(f.delta, 1, 4), 8*log(2)/3)
        self.assertGreater(f.delta(1), 0)
        self.assertLess(f.delta(4), 0)

    def test_bands(self):
        self.assertGreater(f.diff(1), 0)
        self.assertLess(f.diff(4), 0)

    def test_error(self):
        def bounds(p,t):
            return f.trans(p,t*1.002), f.trans(p,t*.998)
        self.assertEqual([ordem(bounds(f.A,t),bounds(f.B,t)) for t in (1,4)], ['?', 'A'])

    def test_convexity(self):
        self.assertTrue(teste([1,2,3],[(.59,.61),(.49,.51),(.29,.31)]))
        self.assertFalse(teste([1,2,3],[(.58,.62),(.40,.54),(.27,.34)]))

    def test_invalid_order(self):
        with self.assertRaises(ValueError):
            teste([1,1,3],[(.1,.2)]*3)
