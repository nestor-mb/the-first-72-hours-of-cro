"""Generate manuscript figures and tables directly from the released results."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np,pandas as pd
Path('figures').mkdir(exist_ok=True)
def tab(n):return pd.read_csv('results/'+n+'.csv',dtype={'id':str})
navy='#143248';green='#00776D';red='#AC482B';gray='#486074';mist='#EDF2F5'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.spines.right':False,'axes.labelcolor':navy,'xtick.color':gray,'ytick.color':gray,'xtick.major.size':0,'ytick.major.size':0,'font.size':10})
def save(f,name):
    for typ in ['pdf','png']:f.savefig('figures/'+name+'.'+typ,dpi=240,facecolor='white')
    plt.close(f)
r=tab('coupling');a=tab('lags');e=tab('extension')
g=r.groupby('bp')[['feasible','forced','possible','both']].sum()
assert (g.possible-g.forced==g.both).all()
f,ax=plt.subplots(figsize=(7.1,3.55));f.subplots_adjust(left=.16,right=.97,bottom=.15,top=.81)
left=np.zeros(len(g));y=np.arange(len(g))
for vals,col,tc in [(g.forced,green,'white'),(g.both,'#D6E1E9',navy),(43-g.possible,red,'white')]:
    ax.barh(y,vals,left=left,color=col,height=.70)
    for k,n in enumerate(vals):
        if n:ax.text(left[k]+n/2,k,str(n),color=tc,ha='center',va='center',fontsize=8.6,fontweight='bold')
    left+=vals.to_numpy()
ax.set(yticks=y,yticklabels=[str(n)+' bp' for n in g.index[:-1]]+['No cap'],xticks=[],ylim=(6.55,-.55),xlim=(0,43))
for x,txt,col in [(.05,'Forced match',green),(.35,'Both signs possible',navy),(.73,'Forced mismatch',red)]:f.text(x,.90,txt,color=col,weight='bold',fontsize=10)
f.text(.5,.04,'Allowed gap in completion shares of units pending at the cutoff',fontsize=9.7,ha='center',color=gray)
save(f,'sensitivity')
b=a[a.delay==1].merge(e.query("mode=='grid' and L==1")[['id','feasible']],on='id',suffixes=['','_later'])
b=b.assign(width=b.upper-b.lower).sort_values('width',ascending=False).reset_index(drop=True)
f,axes=plt.subplots(1,2,figsize=(7.2,4.65),sharey=True);f.subplots_adjust(left=.078,right=.972,top=.86,bottom=.17,wspace=.20)
for ax,k,lim,title in zip(axes,[10000,10],[7.35,.8],['A    Separate arm allocations','B    At most 10 bp apart']):
    w=b[['id','feasible_later']].merge(r[r.bp==k],on='id');y=w.index
    if k==10:lim=max(abs(w.lo.min()),abs(w.hi.max()))*1.07
    ax.set_xlim(-lim,lim);ax.set_ylim(43,-1)
    ax.set_title(title,loc='left',fontsize=10,pad=12,color=navy,weight='bold')
    ax.axvline(0,color=gray,lw=.85,zorder=1)
    for j in np.arange(0,43,2):ax.axhspan(j-.5,j+.5,fc='#f3f6f9',zorder=0)
    ax.hlines(y,w.lo,w.hi,color=navy,lw=1.05)
    for v,col,marker in [(w.lo,red,'<'),(w.hi,green,'>')]:ax.scatter(v,y,s=10,color=col,marker=marker,zorder=4)
    ax.set_yticks([0,9,19,29,39,42],['1','10','20','30','40','43'])
    ax.tick_params(labelsize=8);ax.set_xlabel('Later-entrant difference (pp)',fontsize=9,labelpad=6)
    if k==10:ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'))
    else:ax.set_xticks([-6,-3,0,3,6])
f.text(.08,.02,'Rows are ordered by width in A. Horizontal scales differ. Triangles mark attainable endpoints.',fontsize=8.6,color=gray)
save(f,'ranges')
ranks=b[['id','lower','upper','feasible_later']].merge(r[r.bp==10][['id','lo','hi']],on='id');ranks.insert(0,'rank',range(1,44))
ranks.to_csv('results/figure_order.csv',index=False)
def tex(name,rows):
    Path('figures/'+name+'.tex').write_text(''.join(' & '.join(map(str,row))+r'\\'+'\n' for row in rows)[:-3])
rows=[]
for d,w in a.groupby('delay'):
    rows.append([f'{d:g}',int(w.feasible.sum()),int(w.forced.sum()),int(w.possible.sum()),f'{(w.upper-w.lower).median():.2f}'])
tex('lag',rows)
tex('gap',[[str(k) if k<10000 else 'Unrestricted',j.forced,43-j.possible,j.both,j.forced,j.possible] for k,j in g.iterrows()])
tex('conflicts',[[r.id,r.arm.upper(),f'{r.start:g}'+(f'--{r.end:g}' if r.start!=r.end else ''),f'{r.demand:,}',f'{r.capacity_at_1:,}',f'{r.minimum:g}'] for r in e.query("mode=='grid' and L==1 and not feasible").itertuples()])
tex('rank',[[r.rank,r.id,f'{r.lower:+.3f}',f'{r.upper:+.3f}',f'{r.lo:+.3f}',f'{r.hi:+.3f}','Yes' if r.feasible_later else 'No'] for r in ranks.itertuples()])
scale=tab('scale').drop(columns='id').groupby('cap_bp').sum()
tex('scale',[[k if k<10000 else 'No cap',*row] for k,row in scale.iterrows()])
# Version 2: margin over the allowance for chance, and tables for the linked check
b=tab('breakdown');b['one']=b.gap_one_bp/b.chance_one;b['any']=b.gap_any_bp/b.chance_any
b=b.sort_values('one',ascending=False).reset_index(drop=True);floor=.02
f,ax=plt.subplots(figsize=(7.1,4.7));f.subplots_adjust(left=.075,right=.975,top=.87,bottom=.17)
ax.axvspan(1,60,color='#ECF5F4',zorder=0);ax.axvline(1,color=gray,lw=1,zorder=1)
one,free=b['one'].clip(lower=floor),b['any'].clip(lower=floor)
ax.hlines(b.index,np.minimum(one,free),np.maximum(one,free),color='#C9D5DE',lw=1.4,zorder=2)
ax.scatter(free,b.index,s=26,marker='D',facecolor='white',edgecolor=red,lw=1.2,zorder=3)
ax.scatter(one,b.index,s=34,color=green,edgecolor='white',lw=.6,zorder=4)
ax.set_xscale('log');ax.set_xlim(floor*.8,60);ax.set_ylim(43,-1)
ax.set_xticks([.02,.1,1,10],['≤0.02','0.1','1','10']);ax.minorticks_off()
ax.set_yticks([0,9,19,29,42],['1','10','20','30','43']);ax.tick_params(labelsize=8)
ax.set_xlabel('Gap needed to reverse the increment sign, divided by the chance allowance',fontsize=9.3,labelpad=6)
for x,mk,fc,ec,txt in [(.085,'o',green,green,'Delay up to one day'),(.33,'D','white',red,'No limit on delay')]:
    f.add_artist(plt.Line2D([x],[.945],marker=mk,ls='',ms=6,mfc=fc,mec=ec));f.text(x+.018,.945,txt,fontsize=9.3,color=navy,va='center')
f.text(.075,.02,'One row per experiment. Shaded: sign settled if treatment leaves late completion unchanged.',fontsize=8.6,color=gray)
save(f,'breakdown')
q=pd.read_csv('results/robust.csv').pivot(index='relative',columns='delay',values=['settled','match','mismatch'])
tex('robust',[[f'{100*k:g}\\%']+[int(q.loc[k,(v,w)]) for w in ['one','any'] for v in ['settled','match','mismatch']] for k in q.index])
l=pd.read_csv('results/linked.csv');l['scenario']=l.scenario.str.replace('No effect, actual customers split at random','No effect, actual customers')
cols=['early_cum','early_new','cum_new','inc_new']
for d,name in [(3,'linked'),(7,'linked_long')]:
    tex(name,[[r.scenario]+[f'{getattr(r,c):.1f}' for c in cols] for r in l[l.d==d].itertuples()])
tex('screen',[[f'{r.d}/{r.H}',r.scenario]+[f'{getattr(r,c):.1f}' for c in ['settled_0','wrong_0']]+[f'{r.settled_01:.1f}'] for r in l.rename(columns={'settled_0.1':'settled_01'}).itertuples() if r.settled_0==r.settled_0])
c=tab('carryover').pivot(index='id',columns='arm');s=c['share'].min(axis=1);s=s[s>0].sort_values(ascending=False)
tex('carry',[[i]+[f'{c.loc[i,(v,h)]:{fm}}' for h in 'tc' for v,fm in [('cut','g'),('responses',','),('entrants',',')]]+[f'{100*s[i]:.1f}\\%'] for i in s.index])
