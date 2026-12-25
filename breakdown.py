"""How different must the arms be before the dashboard increment has the wrong sign?

Uses published margins only. D is the difference in added responses per later
entrant. The later-entrant contrast equals D minus the difference in B/m.
"""
import numpy as np,pandas as pd
from math import asin,pi,sqrt
from histories import load,choose
def table(n):return pd.read_csv('results/'+n+'.csv',dtype={'id':str})
def breakdown(D,rt,rc,xmax,zmax):
    """Smallest |x-z|, with 0<=x<=xmax and 0<=z<=zmax, reaching D-rt*x+rc*z=0.

    x and z are the shares of pending units that respond by H in T and C.
    The gap along the line is linear in z, so its extremes and zero suffice.
    """
    if D<0:return breakdown(-D,rc,rt,zmax,xmax)
    lo=max(0.,-D/rc);hi=min(zmax,(rt*xmax-D)/rc)
    if lo>hi:return np.inf
    gap=lambda z:(D+rc*z)/rt-z
    a,b=gap(lo),gap(hi)
    return 0. if a*b<=0 else min(abs(a),abs(b))
def test():
    rng=np.random.default_rng(72)
    for _ in range(200):
        rt,rc=rng.uniform(.1,1.5,2);x,z=rng.uniform(.05,1,2);D=rng.uniform(-.3,.3)
        zz=np.linspace(0,z,20001);xx=(D+rc*zz)/rt;ok=(xx>=0)&(xx<=x)
        brute=np.abs(xx-zz)[ok].min() if ok.any() else np.inf
        fast=breakdown(D,rt,rc,x,z)
        assert (np.isinf(brute) and (np.isinf(fast) or min(z*rc,x*rt)<abs(D)+.001)) or abs(brute-fast)<1e-3
def carryover(u,h):
    """Largest share of later responses that later entrants cannot supply, over all cuts."""
    t=list(u);n=[u[x][h][0] for x in t];s=[u[x][h][1] for x in t];best=(0.,t[0],0,0)
    for j in range(len(t)-1):
        y=s[-1]-s[j];m=n[-1]-n[j]
        if y>0:best=max(best,((y-m)/y,t[j],y,m))
    return best
def run():
    test()
    a=table('arms');h=table('histories').set_index('id');cap=table('coupling')
    data=load();rows=[];carry=[]
    for i,w in a.groupby('id'):
        c,t=w.sort_values('arm').itertuples(index=False)
        D=t.y/t.m-c.y/c.m;rt,rc=t.e/t.m,c.e/c.m
        one=breakdown(D,rt,rc,t.Bmax/t.e,c.Bmax/c.e)
        free=breakdown(D,rt,rc,min(t.e,t.y)/t.e,min(c.e,c.y)/c.e)
        for k in cap[(cap.id==i)&(cap.bp<10000)].itertuples():
            assert (one*1e4<k.bp)==bool(k.both)
        row=dict(id=i,D=100*D,g=h.g[i],sign=int(np.sign(D)),r=max(rt,rc),gap_one_bp=1e4*one,gap_any_bp=1e4*free)
        info=lambda x,y:x*y/(x+y)
        row['overlap_match']=.5+asin(sqrt(info(t.n,c.n)/info(t.N,c.N)))/pi
        # Completion shares of pending units: largest under one day and with any delay.
        for name,q in [('one',max(t.Bmax/t.e,c.Bmax/c.e)),('any',max(min(t.e,t.y)/t.e,min(c.e,c.y)/c.e))]:
            v=.25 if q>.5 else q*(1-q)
            row['share_'+name]=q;row['chance_'+name]=1e4*1.96*sqrt(v*(1/t.e+1/c.e))
        p,q=t.y/t.m,c.y/c.m
        row['se']=100*sqrt(p*(1-p)/t.m+q*(1-q)/c.m) if max(p,q)<1 else np.nan
        P,Q=t.S/t.N,c.S/c.N
        row['z14']=(P-Q)/sqrt(P*(1-P)/t.N+Q*(1-Q)/c.N);row['rel14']=100*(P/Q-1)
        rows.append(row)
        for arm in 'tc':
            f,cut,y,m=carryover(data[i],arm)
            carry.append(dict(id=i,arm=arm,share=max(f,0),cut=cut,last=max(data[i]),responses=y,entrants=m))
    x=pd.DataFrame(rows);x.to_csv('results/breakdown.csv',index=False,float_format='%.10g')
    pd.DataFrame(carry).to_csv('results/carryover.csv',index=False,float_format='%.10g')
    out=[]
    for name in ['one','any']:
        for lam in [0,.01,.02,.05,.10]:
            tol=x['chance_'+name]+1e4*lam*x['share_'+name];ok=x['gap_'+name+'_bp']>tol
            out.append(dict(delay=name,relative=lam,settled=int(ok.sum()),match=int((ok&(x.sign==x.g)).sum()),mismatch=int((ok&(x.sign!=x.g)).sum())))
    y=pd.DataFrame(out);y.to_csv('results/robust.csv',index=False)
    return x,y,pd.DataFrame(carry)
def report(x,y,c):
    p=x.overlap_match;dist=np.ones(1)
    for v in p:dist=np.convolve(dist,[1-v,v])
    print('expected cumulative matches from overlap alone',round(p.sum(),2),'P(36+)',round(dist[36:].sum(),4))
    print('early sign = increment sign',(x.g==x.sign).sum(),'|z14|>1.96',(x.z14.abs()>1.96).sum())
    print('breakdown gap, bp',x[['gap_one_bp','gap_any_bp']].quantile([.25,.5,.75]).round(2).to_string())
    print('completion shares',x[['share_one','share_any','chance_one','chance_any','rel14']].abs().describe().round(4).to_string())
    print(y.to_string(index=False))
    both=x['gap_one_bp']>x.chance_one
    print('settled at zero relative change and |D|>1.96 se',(both&(x.D.abs()>1.96*x.se)).sum(),' |D|>1.96 se',(x.D.abs()>1.96*x.se).sum())
    m=c.pivot(index='id',columns='arm',values='share').min(axis=1)
    print('certified carry-over in both arms',(m>0).sum(),'over half',(m>.5).sum())
if __name__=='__main__':report(*run())
