import unittest
from itertools import combinations
from stress import read, stress, scenarios


class StressTests(unittest.TestCase):
    def setUp(self):
        self.g=[r for r in read() if r['kind']=='product' and r['ep']=='FPS']

    def test_exhaustive(self):
        for ep,expected in [('FPS',55),('UVA-PF',28)]:
            rows=[r for r in read() if r['kind']=='product' and r['ep']==ep]
            results=[stress(s)[2] for s in combinations(rows,4)]
            self.assertEqual((len(results),results.count(0)),(70,expected))

    def test_conservation(self):
        data=list(scenarios())
        self.assertEqual(len(data),168)
        for _,_,n,_,_,total,*counts in data:
            self.assertEqual(total,n*(n-1)//2)
            self.assertEqual(sum(counts),total)

    def test_uncertainty(self):
        self.assertEqual(stress(self.g,.02),[28,27,0,1,0])
        self.assertEqual(stress(self.g,rounding=.05),stress(self.g))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            stress(self.g+self.g)
        with self.assertRaises(ValueError):
            stress(self.g,-.05)

    def test_missing(self):
        self.assertEqual(stress([r for r in read() if r['ep']=='UVA-PF'])[-1],11)
