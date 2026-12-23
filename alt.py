"""ALT-SPF study 2. Descriptive graph of paired mean comparisons."""
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import sqlite3

from evidence import build

URL = 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12400023/'
SHA = 'b3a974fe94f2f023c183ef3e987a44785b3be68a7b0a467cf98fee4c74176645'
PATH = Path(__file__).parent / 'cases/alt.csv'


def read(path=PATH):
    raw = path.read_text(encoding='utf-8')
    if hashlib.sha256(raw.encode()).hexdigest() != SHA:
        raise ValueError('Check source tables 12 and 13 before adding a revision')
    result = {}
    for table, ep, name, kind, x, y in list(csv.reader(io.StringIO(raw)))[1:]:
        if (ep, name) in result:
            raise ValueError('Duplicate product')
        result[ep, name] = dict(table=int(table), ep=ep, name=name, kind=kind,
                                x=float(x) if x else None, y=float(y))
    return list(result.values())


def classify(x, y, a, b):
    # x,y are the ISO and HDRS values of product 1. a,b are product 2.
    vals = (x, y, a, b)
    if None in vals:
        return 'ausente', None
    if not all(math.isfinite(t) and t > 0 for t in vals):
        raise ValueError('All reported values must be positive and finite')
    distance = min(abs(x-a)/(x+a), abs(y-b)/(y+b))
    if x == a or y == b:
        return 'empate', 0
    label = 'inversão' if (x-a)*(y-b) < 0 else 'mesma ordem'
    return label, distance


def graph(rows):
    for first, second in itertools.combinations(rows, 2):
        if first['ep'] != second['ep']:
            continue
        label, tolerance = classify(first['x'], first['y'], second['x'], second['y'])
        yield dict(ep=first['ep'], left=first['name'], right=second['name'],
                   label=label, threshold=tolerance)


def record(db, rows):
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS alt_source(digest TEXT PRIMARY KEY, url TEXT);
    CREATE TABLE IF NOT EXISTS alt_value(digest TEXT REFERENCES alt_source,
      table_no INTEGER, ep TEXT, name TEXT, kind TEXT, iso REAL, hdrs REAL,
      PRIMARY KEY(digest,ep,name));
    CREATE TABLE IF NOT EXISTS alt_pair(digest TEXT,revision TEXT,ep TEXT,
      a TEXT,b TEXT,label TEXT,threshold REAL,
      PRIMARY KEY(digest,revision,ep,a,b),
      FOREIGN KEY(digest,ep,a) REFERENCES alt_value,
      FOREIGN KEY(digest,ep,b) REFERENCES alt_value);
    """)
    if rows != read():
        raise ValueError("Cannot assign a reviewed hash to modified data")
    with db:
        db.execute('INSERT OR IGNORE INTO alt_source VALUES (?,?)',(SHA,URL))
        db.executemany('INSERT OR IGNORE INTO alt_value VALUES (?,?,?,?,?,?,?)',
            [(SHA,r['table'],r['ep'],r['name'],r['kind'],r['x'],r['y']) for r in rows])
        db.executemany('INSERT OR IGNORE INTO alt_pair VALUES (?,?,?,?,?,?,?)',
            [(SHA,'v1',p['ep'],p['left'],p['right'],p['label'],p['threshold'])
             for p in graph(rows)])


def export(folder):
    rows = read()
    folder.mkdir(exist_ok=True, parents=True)
    with sqlite3.connect(folder/'atlas.sqlite') as db:
        build(db)
        record(db, rows)
    pairs = list(graph(rows))
    with (folder/'pares.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(pairs[0]))
        writer.writeheader()
        writer.writerows(pairs)
    (folder/'alt.json').write_text(json.dumps(dict(rows=rows,pairs=pairs),
                                      ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    export(Path('private/atlas'))
