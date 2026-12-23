"""Rebuild a local SQLite audit ledger for the ZnO pilot. Standard library only."""
import csv
import hashlib
import io
import math
from pathlib import Path
import sqlite3
from zno import contrast

SOURCE = "https://www.mdpi.com/2079-9284/13/5/282"
VERSION = "3be5b6581a8bb722301b0909ea3d2afd817f5b1f"
DIGEST = "fbddea6dade682b82c0c63ac16bb597374cb357d82a75f3542023221cb53fa73"
PATH = Path(__file__).parent / "cases" / "zno.csv"
KEYS = {("SPF", "weight"): "L1", ("SPF", "volume"): "L2",
        ("UVA-PF", "weight"): "L3", ("UVA-PF", "volume"): "L4"}


def read_records(data):
    rows = csv.reader(io.StringIO(data))
    if next(rows, []) != "endpoint protocol anhydrous spread_a emulsion spread_e".split():
        raise ValueError("Invalid header")
    result = {}
    for ep, protocol, a, da, e, de in rows:
        key = KEYS.get((ep, protocol))
        if not key or key in result:
            raise ValueError("Unknown or duplicate contrast")
        v = tuple(map(float, (a, da, e, de)))
        if not all(map(math.isfinite, v)):
            raise ValueError("Non-finite value")
        contrast(*v)
        result[key] = v
    return result


def load(path=PATH):
    data = path.read_text(encoding="utf-8")
    if hashlib.sha256(data.encode()).hexdigest() != DIGEST:
        raise ValueError("Source differs from reviewed version. Recheck Table 8.")
    return read_records(data)


def reversal(pair, records, k):
    if not math.isfinite(k) or k < 0:
        raise ValueError("Invalid multiplier")
    if any(key not in records for key in pair):
        return "indeterminado", "Falta um dos protocolos."
    signs, ties = [], []
    for key in pair:
        _, _, lo, hi, _ = contrast(*records[key], k=k)
        if lo <= 1e-12 and hi >= -1e-12:
            ties.append(key)
        signs.append(lo > 0)
    if ties:
        return "indeterminado", "Empate possível em " + ", ".join(ties)
    if signs[0] == signs[1]:
        return "contrariado", "Mesma ordem nos dois protocolos."
    return "sustentado", "Ordens opostas em todo o intervalo avaliado."


def decisions(records):
    for label, pair, ep in [('F', ('L1','L2'), 'FPS'), ('U', ('L3','L4'), 'UVA-PF')]:
        for k in (0, 1):
            status, reason = reversal(pair, records, k)
            scope = "nos valores centrais" if not k else "sob variação de ±1 magnitude publicada"
            yield label+str(k), f"Inversão de {ep} {scope}", status, reason, pair
    yield "D", "A dose isolada causou a inversão de FPS", "indeterminado", (
        "Protocolos distintos. Buscar série de doses com método e veículo controlados."), ('L1','L2')
    yield "C", "Um veículo é superior em uso humano", "indeterminado", (
        "Faltam dados clínicos comparáveis. A tabela contém resultados in vitro."), tuple(KEYS.values())


def build(db):
    records = load()
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS source(hash TEXT PRIMARY KEY,url TEXT,ref TEXT);
    CREATE TABLE IF NOT EXISTS observation(hash TEXT REFERENCES source,id TEXT,
      endpoint TEXT,protocol TEXT,a REAL,da REAL,e REAL,de REAL,PRIMARY KEY(hash,id));
    CREATE TABLE IF NOT EXISTS review(hash TEXT REFERENCES source,revision TEXT,
      claim TEXT,statement TEXT,status TEXT,reason TEXT,PRIMARY KEY(hash,revision,claim));
    CREATE TABLE IF NOT EXISTS link(hash TEXT,revision TEXT,claim TEXT,id TEXT,
      PRIMARY KEY(hash,revision,claim,id),FOREIGN KEY(hash,revision,claim)
      REFERENCES review,FOREIGN KEY(hash,id) REFERENCES observation);
    """)
    with db:
        db.execute("INSERT OR IGNORE INTO source VALUES (?,?,?)", (DIGEST,SOURCE,VERSION))
        for (ep,protocol), key in KEYS.items():
            db.execute("INSERT OR IGNORE INTO observation VALUES (?,?,?,?,?,?,?,?)",
                       (DIGEST,key,ep,protocol,*records[key]))
        for code, statement, status, reason, pair in decisions(records):
            key = (DIGEST, "v1", code)
            db.execute("INSERT OR IGNORE INTO review VALUES (?,?,?,?,?,?)",
                       (*key,statement,status,reason))
            for obs in pair:
                db.execute("INSERT OR IGNORE INTO link VALUES (?,?,?,?)", (*key,obs))


if __name__ == "__main__":
    with sqlite3.connect("atlas.sqlite") as con:
        build(con)
        for row in con.execute("SELECT claim,statement,status,reason FROM review ORDER BY claim"):
            print(*row, sep=" | ")
