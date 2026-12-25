"""Known-truth check with linked purchase records and simulated random arms.

Enrollment: first purchase day on or after a window start. Response: the next
purchase day. Entry dates and delays are observed. Arms and effects are ours.
"""
import numpy as np,pandas as pd
SCENARIOS={ # relative change for: early responses, late responses of pending units, later entrants
    'No effect':(0,0,0),
    'Same effect, all entrants':(.03,.03,.03),
    'Effect reverses for later entrants':(.03,.03,-.03),
    'Treatment also speeds up responses':(None,-.10,.03)}
def windows(d,H,step=7,minimum=30):
    x=pd.read_csv('inputs/online_retail_days.csv')
    people=[g.to_numpy() for _,g in x.groupby('customer').day];out=[]
    for start in range(0,x.day.max()-H+2,step):
        rows=[]
        for v in people:
            v=v[v>=start]-start
            if len(v) and v[0]<H:rows.append((v[0],v[1] if len(v)>1 else 10**6))
        e,r=np.array(rows).T;old=e<d
        cell=np.array([(old&(r<d)).sum(),(old&(r>=d)&(r<H)).sum(),(old&(r>=H)).sum(),(~old&(r<H)).sum(),(~old&(r>=H)).sum()])
        if old.sum()<minimum or cell[0]==0:continue
        # Last column: customers with any purchase before the start, a check on what "entry" means here.
        out.append((start,*cell,np.mean([v[0]<start for v in people if ((v>=start)&(v<start+H)).any()])))
    return pd.DataFrame(out,columns=['start','early','late','pending_none','new_yes','new_none','seen_before'])
def contrasts(T,C):
    """Early, cumulative, later-entrant and increment contrasts for five cell counts per arm."""
    out=[]
    for a in (T,C):
        a=a.astype(float);n=a[...,:3].sum(-1);m=a[...,3:].sum(-1)
        out.append(np.stack([a[...,0]/n,(a[...,0]+a[...,1]+a[...,3])/(n+m),a[...,3]/m,(a[...,1]+a[...,3])/m,a[...,1]/(n-a[...,0])],-1))
    return out[0]-out[1]
def agree(z):
    e,c,new,inc=np.sign(np.moveaxis(z[...,:4],-1,0))
    def rate(a,b):
        ok=(a!=0)&(b!=0);return 100*(a[ok]==b[ok]).mean()
    return dict(early_cum=rate(e,c),early_new=rate(e,new),cum_new=rate(c,new),inc_new=rate(inc,new))
def screen(T,C,relative):
    """Apply the margins-only rule of breakdown.py to simulated arms, with no limit on delay."""
    n,m,early,y=[],[],[],[]
    for a in (T,C):
        a=a.astype(float);n.append(a[...,:3].sum(-1));m.append(a[...,3:].sum(-1));early.append(a[...,0]);y.append(a[...,1]+a[...,3])
    e=[n[k]-early[k] for k in (0,1)];D=y[0]/m[0]-y[1]/m[1];r=[e[k]/m[k] for k in (0,1)]
    q=np.maximum(*[np.minimum(e[k],y[k])/e[k] for k in (0,1)])
    # The gap needed is linear in the control share, so [0,q] endpoints give a lower bound on it.
    lead=np.where(D>0,r[0],r[1]);other=np.where(D>0,r[1],r[0])
    need=np.maximum(0,np.minimum(abs(D)/lead,(abs(D)+other*q)/lead-q))
    v=np.where(q>.5,.25,q*(1-q))
    ok=need>relative*q+1.96*np.sqrt(v*(1/e[0]+1/e[1]))
    wrong=ok&(np.sign(D)!=np.sign(T[...,3]/m[0]-C[...,3]/m[1]))
    return 100*ok.mean(),100*wrong.sum()/max(ok.sum(),1)
def shift(p,s):
    early,late,new=SCENARIOS[s];q=p.copy()
    if early is None:q[0]+=-late*p[1];q[1]*=1+late   # responses moved before the cutoff
    else:q[0]*=1+early;q[1]*=1+late
    q[3]*=1+new;q[2]=p[:3].sum()-q[0]-q[1];q[4]=p[3:].sum()-q[3]
    assert q.min()>=0 and abs(q.sum()-1)<1e-12
    return q
def run(M=500_000,R=1000,seed=20261225):
    rng=np.random.default_rng(seed);desc=[];rows=[]
    for d,H in [(3,14),(7,28)]:
        w=windows(d,H);cells=w.iloc[:,1:6].to_numpy()
        w['d']=d;w['H']=H;w['share_from_earlier']=w.late/(w.late+w.new_yes);w['completion']=w.late/(w.late+w.pending_none)
        w['ratio']=(w.late+w.pending_none)/(w.new_yes+w.new_none);desc.append(w)
        # Actual customers, each assigned to an arm by a fair coin.
        z=[]
        for c in cells:
            T=rng.binomial(c,.5,size=(R,5));C=c-T;z.append(contrasts(T,C)[(T[:,0]+C[:,0]>0)&(T[:,3:].sum(1)>0)&(C[:,3:].sum(1)>0)])
        rows.append(dict(d=d,H=H,scenario='No effect, actual customers split at random',windows=len(w),**agree(np.concatenate(z))))
        for s in SCENARIOS:
            ps=[c/c.sum() for c in cells]
            T=np.stack([rng.multinomial(M,shift(p,s),size=R) for p in ps]);C=np.stack([rng.multinomial(M,p,size=R) for p in ps])
            row=dict(d=d,H=H,scenario=s,windows=len(w),**agree(contrasts(T,C)))
            for lam in (0,.1):
                row[f'settled_{lam:g}'],row[f'wrong_{lam:g}']=screen(T,C,lam)
            rows.append(row)
    desc=pd.concat(desc);rows=pd.DataFrame(rows)
    desc.to_csv('results/linked_windows.csv',index=False,float_format='%.10g')
    rows.to_csv('results/linked.csv',index=False,float_format='%.6g')
    return desc,rows
if __name__=='__main__':
    a,b=run()
    print(a.groupby('d')[['share_from_earlier','completion','ratio','seen_before']].describe(percentiles=[.5]).T.round(3).to_string());print(a.groupby('d').size())
    print(b.round(1).to_string(index=False))
