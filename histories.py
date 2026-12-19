"""Alternative data pipeline from raw CSV. Integers and flow feasibility."""
from pathlib import Path
import numpy as np,pandas as pd
from math import erf,sqrt
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from decimal import Decimal
import csv,collections
P=Path('results');P.mkdir(exist_ok=True)
def load():
    variants=collections.defaultdict(set);raw=collections.defaultdict(dict)
    with open('inputs/asos.csv') as f: rows=list(csv.DictReader(f))
    for row in rows: variants[row['experiment_id']].add(row['variant_id'])
    for row in rows:
        i=row['experiment_id']
        if len(variants[i])!=1:continue
        if int(row['metric_id'])!=1:continue
        d=round(float(row['time_since_start']),7)
        g={}
        for h in 'ct':
            n,u,v=[Decimal(row[k+'_'+h]) for k in ('count','mean','variance')]
            if n>0 and 0<=u<=1 and v>=0:
                assert round(n)==n and abs(n*u-round(n*u))<Decimal('0.00001')
                assert abs(v-u*(1-u))<Decimal('0.00000001')
                g[h]=(int(n),round(n*u),float(v/n))
        if len(g)==2 and sum(x[2] for x in g.values())>0:
            assert d not in raw[i]
            raw[i][d]=g
    return {i:dict(sorted(u.items())) for i,u in raw.items() if len(variants[i])==1}
def choose(u,d):return max((x for x in u if d-.5<=x<=d),default=None)
def sg(g):
    a,b,_=g['t'];c,d,_=g['c'];z=b*c-a*d
    return int(z>0)-int(z<0)
def losses(g,d,label):
    a,b,v=g['t'];c,k,w=g['c']
    z=(b/a-k/c)/sqrt(v+w);f=d/14
    return [(0.5*(1+erf(z*sqrt(m/(2*(1-f)))))-label)**2 for m in (1,f)]
def monotone(seq,imm=False):
    for (n,s),(m,a) in zip(seq,seq[1:]):
        if n>m or s>a or imm and m-a<n-s:return False
    return True
def flow(days,seq,d,low,high,cert=None,objective_end=np.inf,interval=False):
    # Assignment transportation LP with one nonresponse destination implicit.
    n,s=np.diff(np.asarray([(0,0)]+seq,dtype=np.int64),axis=0).T
    if n.min()<0 or s.min()<0:return None
    t=np.asarray(days);diff=t[None,:]-t[:,None]
    if interval:
        # Interval endpoints are exact multiples of half a day in the study.
        assert low==0 and np.all(t*2==np.round(t*2))
        prev=np.r_[0,t[:-1]]
        src,dest=np.where((diff==0)|((diff>0)&(prev[None,:]-t[:,None]<high)))
    else:
        src,dest=np.where((diff>=low-1e-8)&(diff<=high+1e-8))
    if not len(src):return None if s.sum() else (0,0)
    z=np.arange(len(src));dims=(len(t),len(z))
    mat=lambda q:coo_matrix((np.ones(len(z)),(q,z)),shape=dims).tocsr()
    obj=((t[src]>d)&(t[dest]<=objective_end)).astype(float);sol=[]
    for mult in [1,-1]:
        res=linprog(mult*obj,A_ub=mat(src),b_ub=n,A_eq=mat(dest),b_eq=s,bounds=(0,None),method='highs')
        if res.status==2:return None
        assert res.success and np.max(np.abs(res.x-res.x.round()))<1e-5
        sol.append(int(round(mult*res.fun)))
        if cert:
            out,i,h=cert
            for srcidx,dstidx,v in zip(src,dest,res.x.round().astype(int)):
                if v:out.append(dict(id=i,arm=h,world='low' if ((h=='t')==(mult==1)) else 'high',
                                entry=days[srcidx],event=days[dstidx],people=int(v)))
    return tuple(sol)
def classify(lo,hi):return 1 if lo>0 else -1 if hi<0 else 0
def run():
    witness=[];data=load();hh=[];sc=[];lag=[];arms=[];selection=[]
    for i,u in sorted(data.items()):
        d,k,H,w=[choose(u,a) for a in [3,7,14,28]]
        selection.append(dict(id=i,d=d,k=k,H=H,w=w,last=max(u)))
        if None in [d,k,H]:continue
        days=[a for a in u if a<=H];seq={h:[u[j][h][:2] for j in days] for h in 'ct'}
        g=sg(u[d]);tar=sg(u[H]);loss=np.array(losses(u[d],d,int(tar>0)))-losses(u[k],k,int(tar>0))
        row=dict(id=i,d=d,k=k,H=H,g=g,t14=tar,t7=sg(u[k]),hit=g*tar>0,
                 hit7=sg(u[k])*tar>0,last=max(u),hitlast=g*sg(u[max(u)])>0,
                 hit28=int(g*sg(u[w])>0) if w else '',contrast=loss[0]-loss[1])
        for label,pred in [('pre',lambda j:j<=d),('window',lambda j:d<=j<=H),('prefix',lambda j:j<=H),('full',lambda j:True)]:
            for im in [0,1]:
                row[label+str(im)]=all(monotone([u[j][h][:2] for j in u if pred(j)],im) for h in 'ct')
        hh.append(row)
        counts={}
        for h in 'tc':
            n,s,_=u[d][h];N,S,_=u[H][h];m=N-n;y=S-s
            r=max(b-s-(a-n) for j,(a,b) in zip(days,seq[h]) if j>=d)
            counts[h]=(m,max(0,y-n+s),y-r)
            sc.append(dict(id=i,arm=h,m=m,L=max(0,y-n+s),U=y-r,old=n-s,added=y))
        mt,lt,ut=counts['t'];mc,lc,uc=counts['c']
        assert lt*mc-uc*mt<0<ut*mc-lc*mt
        for delay in [0,.5,1,2,3,5,7,14]:
            ab=[flow(days,seq[h],d,0,delay,(witness,i,h) if delay==1 else None) for h in 'tc']
            z=dict(id=i,delay=delay,feasible=int(None not in ab))
            if None not in ab:
                (a,b),(c,f)=ab
                assert lt<=a<=b<=ut and lc<=c<=f<=uc
                if delay==1:
                    for h,(amin,amax) in zip('tc',ab):
                        n,s,_=u[d][h];N,S,_=u[H][h]
                        arms.append(dict(id=i,arm=h,n=n,s=s,N=N,S=S,e=n-s,m=N-n,y=S-s,Amin=amin,Amax=amax,Bmin=S-s-amax,Bmax=S-s-amin))
                lo=a*mc-f*mt;hi=b*mc-c*mt
                z.update(lower=100*lo/(mt*mc),upper=100*hi/(mt*mc),sign=classify(lo,hi),
                    forced=int(min(g*lo,g*hi)>0),possible=int(max(g*lo,g*hi)>0))
                if delay==14:assert (a,b,c,f)==(lt,ut,lc,uc)
            if delay==14:assert bool(z['feasible'])==row['prefix0']
            lag.append(z)
    a=pd.DataFrame(hh);arr=a.contrast.to_numpy()
    print('Eligible',len(data),len(a),'hits',a.hit.sum(),a.hit7.sum(),a.hitlast.sum(),a.contrast.mean())
    print('alternative bootstrap',np.quantile(np.random.default_rng(11721).choice(arr,(50000,len(arr))).mean(axis=1),[.025,.975]))
    print(a.filter(regex='[01]$').sum());print('Incompatible',a[~a.prefix1].id.tolist())
    sel=pd.DataFrame(selection)
    print(sel.notna().sum(),sel[sel.d.notna()&sel.H.notna()].shape)
    print('exact',a.query('d==3 and k==7 and H==14')[['hit','hit7','contrast']].mean())
    print(a[a.hit28!=''][['hit','hit28']].sum())
    lag=pd.DataFrame(lag);print(lag.groupby('delay')[['feasible','forced','possible']].sum())

    for f,rows in [('witness',witness),('coverage',sel),('histories',a),('supports',sc),('lags',lag),('arms',arms)]:
        pd.DataFrame(rows).to_csv(P/(f+'.csv'),index=False,float_format='%.12g')
if __name__=='__main__':run()
