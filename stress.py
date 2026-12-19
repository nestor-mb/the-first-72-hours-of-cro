"""Exploratory sensitivity to observation within intervals and contrast scale."""
from histories import load,flow,choose
from fractions import Fraction
import pandas as pd
def table(n):return pd.read_csv('results/'+n+'.csv',dtype={'id':str})
def check(records,days,seq,d,H,L,amin,amax,h):
    prev=dict(zip(days,[0]+days[:-1]))
    for w in ['low','high']:
        edges=[r for r in records if r['world']==w]
        last=0
        for t,(n,s) in zip(days,seq):
            assert sum(r['people'] for r in edges if r['entry']==t)<=n-last
            assert sum(r['people'] for r in edges if r['event']<=t)==s
            last=n
        for r in edges:
            i,j=r['entry'],r['event']
            # Explicit realizations within the entry and response intervals
            evt=i if i==j else (min(i+L,j)+prev[j])/2
            assert prev[i]<i<=evt<=j and evt>prev[j] and evt-i<=L
            r['response_time']=evt
        assert sum(r['people'] for r in edges if r['entry']>d and r['event']<=H)==(amin if ((h=='t')==(w=='low')) else amax)
def timing():
    rows=[];certs=[]
    for i,u in sorted(load().items()):
        d,k,H=[choose(u,a) for a in (3,7,14)]
        if None in (d,k,H):continue
        for horizon in ('target','full'):
            days=[a for a in u if horizon=='full' or a<=H]
            for L in (0,.5,1):
                row=dict(id=i,horizon=horizon,L=L,feasible=0)
                traces=[];arms={}
                for h in 'ct':
                    seq=[u[j][h][:2] for j in days]
                    tmp=[]
                    pair=flow(days,seq,d,0,L,(tmp,i,h),H,interval=True)
                    if pair is None:break
                    check(tmp,days,seq,d,H,L,*pair,h)
                    if L==1:traces+=tmp
                    arms[h]=[Fraction(a,u[H][h][0]-u[d][h][0]) for a in pair]
                if len(arms)==2:
                    t,c=arms['t'],arms['c'];lo=t[0]-c[1];hi=t[1]-c[0]
                    row.update(feasible=1,lower=float(100*lo),upper=float(100*hi),both=int(lo<0<hi))
                    certs.extend(dict(**r,horizon=horizon) for r in traces)
                rows.append(row)
    x=pd.DataFrame(rows)
    print(x.groupby(['horizon','L'])[['feasible','both']].sum())
    q=x.query("horizon=='target' and L==1").merge(table('lags').query("delay==1"),on='id',suffixes=['','_grid'])
    assert len(q)==43 and (q.lower<=q.lower_grid+1e-8).all() and (q.upper>=q.upper_grid-1e-8).all()
    x.to_csv('results/intervals.csv',index=False,float_format='%.12g')
    pd.DataFrame(certs).to_csv('results/interval_witness.csv',index=False)
def scale():
    a=table('arms');rows=[]
    for row in table('coupling').itertuples():
        c,t=a[a.id==row.id].sort_values('arm').itertuples(index=False)
        def delta(xt,xc):return Fraction(t.y-xt,t.m)-Fraction(c.y-xc,c.m)
        lo=delta(row.low_bt,row.low_bc);hi=delta(row.high_bt,row.high_bc)
        assert (lo<0<hi)==bool(row.both)
        rows.append(dict(id=row.id,cap_bp=row.bp,strict=int(lo<0<hi),**{'w'+str(w):int(min(-lo,hi)>=Fraction(w,10000)) for w in (10,25,50,100)}))
    y=pd.DataFrame(rows);print(y.drop(columns='id').groupby('cap_bp').sum())
    y.to_csv('results/scale.csv',index=False)
if __name__=='__main__':scale();timing()
