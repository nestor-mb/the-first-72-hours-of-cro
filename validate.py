"""Cross-check every reported allocation under a coupling constraint by integer max flow."""
import hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from histories import load,choose
from coupling import optimize
def tab(n):return pd.read_csv('results/'+n+'.csv',dtype={'id':str})
def certify(u,h,d,H,B):
    time=[j for j in u if j<=H];k=len(time)
    n,s=np.diff([(0,0)]+[u[v][h][:2] for v in time],axis=0).T
    # source 0, old and new quota nodes 1 and 2, k entry nodes, k response nodes, sink.
    M=np.zeros((4+2*k,4+2*k),dtype=np.int64)
    M[0,1]=u[d][h][1]+B;M[0,2]=u[H][h][1]-M[0,1]
    for j,t in enumerate(time):
        M[1+int(t>d),3+j]=n[j]
        M[3+k+j,-1]=s[j]
        for a,b in enumerate(time):
            if 0<=b-t<=1:M[3+j,3+k+a]=min(n[j],s[a])
    assert M.min()>=0 and M.max()<2**31
    assert maximum_flow(csr_matrix(M),0,len(M)-1).flow_value==u[H][h][1]
def main():
    assert hashlib.sha256(Path('inputs/asos.csv').read_bytes()).hexdigest()=='aa0cc3f8304fac545f232ec0bc363373f932919f6e72e28908958bc10651ce22'
    a=tab('arms');h=tab('histories');r=tab('coupling');x=tab('extension');s=tab('lags')
    raw=pd.read_csv('inputs/asos.csv')
    assert len(raw)==24153 and raw.experiment_id.nunique()==78 and len(raw[['experiment_id','variant_id']].drop_duplicates())==99
    assert len(h)==43 and h.hit.sum()==36 and h.hit7.sum()==37 and h.hitlast.sum()==27
    assert h.groupby('d').hit.sum().tolist()==[16,20] and (h.d==3).sum()==24
    assert h.groupby(['g','t14']).size().tolist()==[19,3,4,17]
    assert len(h.dropna(subset=['hit28']))==35 and h.hit28.sum()==24
    assert h.dropna(subset=['hit28']).hit.sum()==29
    assert h.query('d==3 and k==7 and H==14').hit.sum()==20 and (h.H==13.5).sum()==19
    assert (h.prefix1.sum(),h.full1.sum())==(41,28) and h.full0.all()
    assert a.Bmin.eq(0).all() and len(a)==86 and (a.m.min(),a.m.median(),a.m.max())==(50069,1905135,16615449)
    assert s.groupby('delay').feasible.sum().tolist()==[41]+[43]*7
    assert s.groupby('delay').forced.sum().tolist()==[27,16]+[0]*6
    assert s.groupby('delay').possible.sum().tolist()==[27,34]+[43]*6
    q=s[s.delay==1];assert (q.lower<0).all() and (q.upper>0).all()
    z=x.query("mode=='grid' and L==1")
    assert z.feasible.sum()==38 and z.loc[z.feasible,'ambiguous'].all()
    assert (z.loc[~z.feasible,'demand']>z.loc[~z.feasible,'capacity_at_1']).all()
    assert x[x['mode']=='at_least_one'].ambiguous.all()
    assert r.groupby('bp').both.sum().tolist()==[9,20,28,33,38,39,43]
    assert r.groupby('bp').forced.sum().tolist()==[26,18,14,9,5,4,0]
    assert r.groupby('bp').possible.sum().tolist()==[35,38,42,42,43,43,43]
    data=load();count=0;total=0
    for i,w in a.groupby('id'):
        u=data[i];d=choose(u,3);H=choose(u,14)
        count+=sum(day<=H for day in u);total+=len(u)
        c,t=w.sort_values('arm').itertuples(index=False)
        for row in r[r.id==i].itertuples():
            rev=optimize(c,t,row.bp)
            for xt,xc,val,opp in [(row.low_bt,row.low_bc,row.lo,-rev[1]),(row.high_bt,row.high_bc,row.hi,-rev[0])]:
                assert abs(xt*c.e-xc*t.e)*10000<=row.bp*c.e*t.e
                assert (t.y-xt)*c.m-(c.y-xc)*t.m==opp
                assert abs(val-100*opp/(t.m*c.m))<1e-8
                for arm,B in [('c',xc),('t',xt)]:certify(u,arm,d,H,B)
    assert count==796 and total==2586
    print('Verified paper counts and 1,204 arm endpoints by independent integer maximum flow.')
if __name__=='__main__':main()

if __name__=='__main__':
    s=tab('scale').groupby('cap_bp')[['strict','w10','w25','w50','w100']].sum()
    assert s.loc[10].tolist()==[28,0,0,0,0] and s.loc[10000].tolist()==[43,43,41,30,25]
    z=tab('intervals').groupby(['horizon','L'])[['feasible','both']].sum()
    assert z.values.tolist()==[[28,0],[38,38],[38,38],[41,0],[43,43],[43,43]]
    assert not (tab('coupling').lo.eq(0)|tab('coupling').hi.eq(0)).any()
    print('Revision 1.1 regression checks passed.')

if __name__=='__main__':
    b=tab('breakdown');q=pd.read_csv('results/robust.csv');c=tab('carryover').pivot(index='id',columns='arm',values='share').min(axis=1)
    assert (b.sign==b.g).sum()==29 and (b.z14.abs()>1.96).sum()==9 and round(b.overlap_match.sum(),1)==29.2
    assert q.settled.tolist()==[24,20,16,7,5,9,6,3,1,0] and q.match.tolist()==[18,16,13,6,5,7,6,3,1,0]
    assert (c>0).sum()==11 and (c>.8).sum()==3 and b.r.max()<.9
    assert b.gap_one_bp.quantile([.25,.5,.75]).round(1).tolist()==[1.8,5.4,23.8] and round(b.gap_any_bp.median(),1)==4.6
    w=pd.read_csv('results/linked_windows.csv');m=w.groupby('d').share_from_earlier.median()
    assert w.groupby('d').size().tolist()==[48,48] and m.round(2).tolist()==[.56,.54]
    l=pd.read_csv('results/linked.csv').query("d==3").set_index('scenario')
    assert l.loc['No effect',['early_cum','early_new','settled_0','wrong_0']].round(1).tolist()==[57.7,49.8,4.8,2.2]
    assert l.loc['Same effect, all entrants',['settled_0','wrong_0']].round(1).tolist()==[98.7,.4]
    assert l.loc['Effect reverses for later entrants',['early_cum','early_new','wrong_0']].round(1).tolist()==[74.8,11.9,89.4]
    assert l.loc['Treatment also speeds up responses',['inc_new','wrong_0']].round(1).tolist()==[.5,99.4]
    print('Version 2.0 checks passed.')
