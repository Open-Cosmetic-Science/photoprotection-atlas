import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from blind import prepare


class BlindTests(unittest.TestCase):
    def test_separation(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            for i in (1,2,3):
                (p/f"model{i}.txt").write_text(f"Answer {i}")
            folder=prepare(p,p/"batch")
            self.assertEqual(sorted(x.name for x in folder.iterdir()),
                             ['R001.txt','R002.txt','R003.txt'])
            with (folder.parent/"chave_privada.csv").open() as f:
                for row in csv.DictReader(f):
                    self.assertEqual((folder/(row['id']+'.txt')).read_text(),
                                     (p/row['arquivo'][5:]).read_text())
            with self.assertRaises(FileExistsError):
                prepare(p,p/"batch")

    def test_empty(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"one.txt").write_text("a")
            (p/"two.txt").write_text(" ")
            with self.assertRaises(ValueError):
                prepare(p,p/"batch")
            self.assertFalse((p/"batch").exists())
