"""Post-plan sensitivity. Condition on all readings, objective held fixed at H."""
from histories import load,flow,choose
import pandas as pd
from bisect import bisect_left,bisect_right
def necessary(u,h):
    days=list(u);n,s=zip(*(q[h][:2] for q in u.values()))
    best=(0.,0.,0.,0,0,h)
    for j,start in enumerate(days):
        prev=s[j-1] if j else 0
        first=bisect_left(days,start-1-1e-8)
        for k in range(j,len(days)):
            demand=s[k]-prev
            if demand<=0:continue
            last=bisect_right(n,n[k]-demand,hi=j)
            req=round(start-days[last],7)
            cap=n[k]-(n[first-1] if first else 0)
            best=max(best,(req,start,days[k],demand,cap,h))
    return best
def main():
    rows=[];witness=[]
    for i,u in sorted(load().items()):
        d,k,H=[choose(u,a) for a in (3,7,14)]
        if None in (d,k,H):continue
        minimum,j,kend,Q,C,arm=max(necessary(u,h) for h in 'ct')
        for mode,L in [('grid',v) for v in (1,2,3,7,14)]+[('unlimited',max(u)),('at_least_one',max(1.,minimum)),('minimum',minimum)]:
            arms={}
            for h in 'ct':
                seq=[q[h][:2] for q in u.values()]
                m=u[H][h][0]-u[d][h][0]
                a=flow(list(u),seq,d,0,L,(witness,i,h) if mode=="at_least_one" else None,H)
                if a:arms[h]=[x/m for x in a]
            assert (len(arms)==2)==(L>=minimum)
            row=dict(id=i,L=L,mode=mode,feasible=len(arms)==2,minimum=minimum,arm=arm,start=j,end=kend,demand=Q,capacity_at_1=C)
            if len(arms)==2:
                c,t=arms['c'],arms['t']
                row.update(lo=100*(t[0]-c[1]),hi=100*(t[1]-c[0]),ambiguous=t[0]<c[1] and t[1]>c[0])
            rows.append(row)
    x=pd.DataFrame(rows);x.to_csv('results/extension.csv',index=False,float_format='%.12g')
    pd.DataFrame(witness).to_csv('results/full_witness.csv',index=False)
    print(x.groupby("mode").get_group("grid").groupby('L')[['feasible','ambiguous']].sum())
    print(x[x['mode']=='minimum'].groupby('L')[['feasible','ambiguous']].sum());print(x[(x['mode']=='grid')&(x.L==1)&(~x.feasible)].to_string(index=False))
if __name__=='__main__':main()
