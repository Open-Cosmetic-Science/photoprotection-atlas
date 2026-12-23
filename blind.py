"""Separate anonymous response files and the local identity key."""
import csv
import hashlib
from pathlib import Path
import secrets
import sys


def prepare(source, target):
    files = sorted(source.glob("*.txt"))
    if len(files) < 2:
        raise ValueError("Provide two or more response files.")
    replies = []
    for path in files:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            raise ValueError("Empty response")
        replies.append((path.name,content))
    secrets.SystemRandom().shuffle(replies)
    public = target / "avaliador"
    target.mkdir(mode=0o700)
    public.mkdir()
    with (target / "chave_privada.csv").open("x",encoding="utf-8",newline="") as key:
        writer = csv.writer(key)
        writer.writerow(["id","arquivo","sha256"])
        for n, (name, content) in enumerate(replies,1):
            label = f"R{n:03d}"
            data = content.encode()
            (public / (label+".txt")).write_bytes(data)
            writer.writerow([label,"file:"+name,hashlib.sha256(data).hexdigest()])
    return public


if __name__ == "__main__":
    print(prepare(Path(sys.argv[1]),Path(sys.argv[2])))
