"""Exploratory sensitivity to product selection, arithmetic rounding and relative error."""
import csv
from collections import Counter
from itertools import combinations
from decimal import Decimal
from pathlib import Path
from alt import read, classify


def stress(rows, error=0, rounding=0):
    if not (0 <= error < 1 and rounding >= 0):
        raise ValueError('Invalid scenario')
    if len({r['ep'] for r in rows})!=1 or len({r['name'] for r in rows})!=len(rows):
        raise ValueError('One endpoint, unique identifiers required')
    counts=Counter()
    for a,b in combinations(rows,2):
        label, _ = classify(a['x'],a['y'],b['x'],b['y'])
        counts['pairs']+=1
        if label == 'ausente':
            counts['missing']+=1
            continue
        def overlap(k):
            x,y=Decimal(str(a[k])),Decimal(str(b[k]))
            return abs(x-y)<=Decimal(str(error))*(x+y)+2*Decimal(str(rounding))
        if any(overlap(k) for k in ('x','y')):
            counts['unresolved']+=1
        elif label=='inversão':
            counts['reverse']+=1
        else:
            counts['same']+=1
    return [counts[k] for k in ('pairs','same','reverse','unresolved','missing')]


def scenarios():
    products=[r for r in read() if r['kind']=='product']
    for ep in ['FPS','UVA-PF']:
        group=[r for r in products if r['ep']==ep]
        groups=sorted({r['name'].split('_')[0] for r in group})
        sets=[('all',group)]
        sets.extend(('skip '+r['name'],[s for s in group if s!=r]) for r in group)
        sets.extend(('skip group '+g,[s for s in group if not s['name'].startswith(g+'_')]) for g in groups)
        for name,rows in sets:
            for e,h in [(0,0),(0,.05),(.01,0),(.02,0),(.05,0),(.10,0)]:
                yield [ep,name,len(rows),e,h,*stress(rows,e,h)]


if __name__=='__main__':
    with (Path(__file__).parent/'round2'/'stress.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('endpoint selection n relative half_step pairs same reverse unresolved missing'.split())
        w.writerows(scenarios())
    with (Path(__file__).parent/'round2'/'subsets.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('endpoint products pairs same reverse unresolved missing'.split())
        for ep in ['FPS','UVA-PF']:
            g=[r for r in read() if r['kind']=='product' and r['ep']==ep]
            for group in combinations(g,4):
                w.writerow([ep,' '.join(r['name'] for r in group),*stress(group)])
