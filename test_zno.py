import unittest
from zno import contrast, rows


class ZincTests(unittest.TestCase):
    def setUp(self):
        self.c = {(ep, p): x for ep, p, x in rows()}
        self.assertEqual(len(self.c), 4)

    def test_point_reversal(self):
        for ep in ("SPF", "UVA-PF"):
            self.assertGreater(self.c[ep, "weight"][0], 1)
            self.assertLess(self.c[ep, "volume"][0], 1)

    def test_spf_envelope(self):
        self.assertAlmostEqual(self.c["SPF", "weight"][2], 5.92)
        self.assertAlmostEqual(self.c["SPF", "volume"][3], -0.70)
        self.assertAlmostEqual(self.c["SPF", "volume"][4], 1.5)

    def test_uva_envelope(self):
        for p in ("weight", "volume"):
            self.assertLess(self.c["UVA-PF", p][2], 0)
            self.assertGreater(self.c["UVA-PF", p][3], 0)

    def test_tie(self):
        self.assertAlmostEqual(contrast(15.2, .4, 17.3, 1, 1.5)[3], 0)

    def test_input(self):
        with self.assertRaises(ValueError):
            contrast(1, -1, 2, 2)
