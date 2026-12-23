from collections import Counter
import unittest
import sqlite3
from alt import classify, read, record, graph


class AltTests(unittest.TestCase):
    def test_counts(self):
        rows=read()
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(r['x'] is None for r in rows),1)
        self.assertEqual(len(set(r['name'] for r in rows)),12)
        for ep, results in [('FPS',(27,1,0)),('UVA-PF',(24,3,1))]:
            group=[r for r in rows if r['kind']=='product' and r['ep']==ep]
            self.assertEqual(len(group),8)
            counts=Counter(p['label'] for p in graph(group))
            self.assertEqual(tuple(counts[k] for k in ['mesma ordem','inversão','empate']),results)

    def test_missing_not_zero(self):
        missing=[p for p in graph(read()) if p['label']=='ausente']
        self.assertEqual(len(missing),11)
        self.assertTrue(all('P6' in (p['left'],p['right']) and p['ep']=='UVA-PF' for p in missing))

    def test_pair_symmetry(self):
        for r in read():
            for s in read():
                if r['ep']==s['ep']:
                    self.assertEqual(classify(r['x'],r['y'],s['x'],s['y']),
                                     classify(s['x'],s['y'],r['x'],r['y']))

    def test_tipping_point(self):
        label,t=classify(29.3,33,39.4,32.2)
        self.assertEqual(label,'inversão')
        self.assertAlmostEqual(33*(1-t),32.2*(1+t))
        self.assertAlmostEqual(t,0.8/65.2)

    def test_tie(self):
        self.assertEqual(classify(2,3,4,3),('empate',0))

    def test_reject(self):
        for x in (0,-1,float('inf'),float('nan')):
            with self.assertRaises(ValueError):
                classify(x,3,4,2)

    def test_independent_count(self):
        for ep in ('FPS','UVA-PF'):
            r=[i for i in read() if i['name'].startswith('PG1_') and i['ep']==ep]
            self.assertEqual(len(list(graph(r))),6)
            self.assertEqual(sum(x['label']=='inversão' for x in graph(r)),1)

    def test_sql(self):
        db=sqlite3.connect(':memory:')
        record(db,read())
        record(db,read())
        self.assertEqual(db.execute('SELECT count(*) FROM alt_pair').fetchone()[0],132)
        self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
        with self.assertRaises(ValueError):
            record(db,read()[1:])
        db.close()
