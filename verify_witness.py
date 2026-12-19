"""Audit 43 pairs of histories using just the raw data and the certificates. No solver."""
import csv,collections
from decimal import Decimal
from fractions import Fraction
def read(name):return list(csv.DictReader(open(name)))
raw=collections.defaultdict(dict)
for r in read('inputs/asos.csv'):
    if int(r['metric_id'])!=1:continue
    for h in 'ct':
        n=Decimal(r['count_'+h]);s=Decimal(r['mean_'+h])*n
        raw[r['experiment_id'],h][round(float(r['time_since_start']),7)]=(int(n),round(s))
import sys
full='--full' in sys.argv
limits={r['id']:float(r['L']) for r in read('results/extension.csv') if r['mode']=='at_least_one'} if full else {}
flows=collections.defaultdict(list)
for r in read('results/full_witness.csv' if full else 'results/witness.csv'):
    i,h,world=r['id'],r['arm'],r['world']
    flows[i,h,world].append((float(r['entry']),float(r['event']),int(r['people'])))
cases=read('results/histories.csv')
assert len(cases)==43 and len(flows)==172
for r in cases:
    i=r['id']
    for world in ['low','high']:
        rate={}
        for h in 'ct':
            rows=raw[i,h];d=max(t for t in rows if 2.5<=t<=3);H=max(t for t in rows if 13.5<=t<=14)
            tally=flows[i,h,world];allowed={t for t in rows if full or t<=H}
            assert all(e in allowed and s in allowed and 0<=s-e<=limits.get(i,1)+1e-8 and x>0 for e,s,x in tally)
            last_n=0
            for t in sorted(allowed):
                n,S=rows[t]
                assert sum(x for e,s,x in tally if e==t)<=n-last_n
                assert sum(x for e,s,x in tally if s<=t)==S
                last_n=n
            rate[h]=Fraction(sum(x for e,s,x in tally if e>d and s<=H),rows[H][0]-rows[d][0])
        assert (rate['t']-rate['c'])*(1 if world=='high' else -1)>0
print('All 86 signed histories checked against every ASOS snapshot through', 'last reading' if full else 'D14')
