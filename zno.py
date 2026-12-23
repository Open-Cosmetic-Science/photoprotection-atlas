"""Battistin et al., Table 8. Descriptive sensitivity, no probability model."""
import csv
from pathlib import Path


def contrast(a, da, e, de, k=1):
    if min(a, e, da + de) <= 0 or min(da, de, k) < 0:
        raise ValueError("Invalid levels, spreads or multiplier")
    delta = a - e
    radius = k * (da + de)
    return a/e, delta, delta-radius, delta+radius, abs(delta)/(da+de)


def rows():
    with Path(__file__).with_name("cases").joinpath("zno.csv").open() as f:
        reader = csv.reader(f)
        next(reader)
        for endpoint, protocol, *data in reader:
            yield endpoint, protocol, contrast(*map(float, data))


if __name__ == "__main__":
    print("endpoint protocol ratio delta low high k_tie")
    for endpoint, protocol, values in rows():
        print(endpoint, protocol, *(round(x, 4) for x in values))
