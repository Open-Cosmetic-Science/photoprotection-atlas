import unittest
import sqlite3
from evidence import PATH, load, read_records, reversal, build, decisions


class ReviewTests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual({i:s for i,_,s,_,_ in decisions(load())},
                         dict(F0='sustentado',F1='sustentado',U0='sustentado',
                              U1='indeterminado',D='indeterminado',C='indeterminado'))

    def test_missing(self):
        for key in ('L1','L2'):
            r=load()
            del r[key]
            self.assertEqual(reversal(('L1','L2'),r,0)[0],'indeterminado')

    def test_boundary(self):
        self.assertEqual(reversal(('L1','L2'),load(),1.5)[0],'indeterminado')

    def test_counterexample(self):
        r=load()
        r['L2']=(20,1,10,1)
        self.assertEqual(reversal(('L1','L2'),r,1)[0],'contrariado')

    def test_input(self):
        raw=PATH.read_text()
        for bad in (raw.replace('13.76','NaN'),raw.replace('weight','other'),
                    raw+'SPF,weight,1,1,1,1\n'):
            with self.assertRaises(ValueError):
                read_records(bad)

    def test_links_and_replay(self):
        db=sqlite3.connect(':memory:')
        build(db)
        build(db)
        for name,count in [('source',1),('observation',4),('review',6),('link',14)]:
            self.assertEqual(db.execute('SELECT count(*) FROM '+name).fetchone()[0],count)
        self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
        db.close()

    def test_changed_source(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            altered=PATH.__class__(tmp)/'altered.csv'
            altered.write_text(PATH.read_text().replace('13.76','13.77'))
            with self.assertRaisesRegex(ValueError,'Source differs'):
                load(altered)
