"""Sharp bounds for a difference cap, with integer arithmetic throughout."""
import pandas as pd,numpy as np
from itertools import product
from types import SimpleNamespace
def optimize(t,c,bp):
    # The integer cross-product difference is at most floor(bp*eT*eC/10^4).
    D=(bp*int(t.e)*int(c.e))//10000
    lim=np.iinfo(np.int64).max
    assert 0<t.e and 0<c.e and 2*int(t.e)*int(c.e)<lim and 2*int(t.m)*int(c.m)<lim
    x=np.arange(t.Bmin,t.Bmax+1,dtype=np.int64)
    lo=np.maximum(c.Bmin,(x*c.e-D+t.e-1)//t.e)
    hi=np.minimum(c.Bmax,(x*c.e+D)//t.e)
    ok=lo<=hi
    if not ok.any():return
    x=x[ok];lo=lo[ok];hi=hi[ok]
    values=lambda b: (t.y-x)*c.m-(c.y-b)*t.m
    small=values(lo);large=values(hi)
    i,j=small.argmin(),large.argmax()
    return tuple(map(int,(small[i],large[j],x[i],lo[i],x[j],hi[j])))
def test():
    rng=np.random.default_rng(312)
    for _ in range(500):
        def arm():
            e,m=map(int,rng.integers(1,21,2));a,b=sorted(map(int,rng.integers(0,min(e,m)+1,2)))
            return SimpleNamespace(e=e,m=m,Bmin=a,Bmax=b,y=m)
        t,c=arm(),arm()
        bp=int(rng.choice([1,100,1000,2500,10000]))
        truth=[(t.y-x)*c.m-(c.y-y)*t.m for x,y in product(range(t.Bmin,t.Bmax+1),range(c.Bmin,c.Bmax+1)) if 10000*abs(x*c.e-y*t.e)<=bp*t.e*c.e]
        opt=optimize(t,c,bp)
        assert (opt[:2]==(min(truth),max(truth)) if truth else opt is None)
def run():
    test()
    a=pd.read_csv('results/arms.csv',dtype={'id':str})
    g=pd.read_csv('results/histories.csv',dtype={'id':str}).set_index('id').g
    rows=[]
    for i,w in a.groupby('id'):
        c,t=w.sort_values('arm').itertuples(index=False)
        for bp in [1,5,10,25,50,100,10000]:
            opt=optimize(t,c,bp)
            row=dict(id=i,bp=bp,feasible=int(opt is not None))
            if opt:
                low,high,xt,xc,yt,yc=opt
                row.update(lo=100*low/(t.m*c.m),hi=100*high/(t.m*c.m),low_bt=xt,low_bc=xc,high_bt=yt,high_bc=yc,
                           forced=int(min(low*g[i],high*g[i])>0),possible=int(max(low*g[i],high*g[i])>0),both=int(low<0<high))
                if bp==10000:assert (xt,xc,yt,yc)==(t.Bmax,c.Bmin,t.Bmin,c.Bmax)
            rows.append(row)
    x=pd.DataFrame(rows)
    x.to_csv('results/coupling.csv',index=False,float_format='%.12g')
    print(x.groupby('bp')[['feasible','forced','possible','both']].sum())
if __name__=='__main__':run()
