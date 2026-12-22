# compare_eukaryotes.py : change of the F0.5 per lineage, from eukaryotes-*.tsv
import pandas as pd,numpy as np,glob
D=pd.concat(pd.read_table(f,float_precision='round_trip') for f in glob.glob('eukaryotes-*.tsv')); D['e']=np.log10(D.max_evalue).round(); print(len(D),'errors',D.get('error',pd.Series(dtype=str)).notna().sum(),sorted(D.target.unique()))
L=dict(sce='yeast',hsa='mammals',mmu='mammals',cge='mammals',tcr='trypanosome',pfa='malaria parasite',pti='diatom'); D['lin']=D.target.map(L); D['tl']=D.template.map(L)
g=lambda s,i,l,e:D[(D.strictness==s)&(D.min_identity==i)&(D.min_align_len==l)&(D.e==e)].set_index(['target','template'])
a=g(1,40,100,-30); S={'3,25,50,1e-10 (proposed)':g(3,25,50,-10),'3,25,100,1e-30':g(3,25,100,-30),'3,40,100,1e-30 (strictness alone)':g(3,40,100,-30),'1,25,100,1e-30 (identity alone)':g(1,25,100,-30),'1,35,100,1e-30':g(1,35,100,-30),'1,40,50,1e-10 (length, E-value)':g(1,40,50,-10)}
far=a.lin!=a.tl; C=['f05','rrec','rprec','grec','gprec']; rng=np.random.default_rng(1)
def lin(x): return x[far].groupby([a.lin[far],a.tl[far]]).mean().groupby(level=0).mean()
print('median identity',a.sim.round(0).unstack().to_string()); print('default, far pairs\n',pd.DataFrame({c:lin(a[c]) for c in C}).round(3).to_string())
for n,b in S.items():
    d=lin(b.f05-a.f05); bt=[rng.choice(d.values,len(d)).mean() for _ in range(10000)]
    print('\n==',n,'mean dF0.5 %.3f (%.3f to %.3f)'%(d.mean(),*np.percentile(bt,[2.5,97.5])),'mammal pairs %.3f'%(b.f05-a.f05)[~far].mean()); print(pd.DataFrame({'dF05':d,**{c:lin(b[c]) for c in C}}).round(3).to_string())
print('\nmammal pairs default',a[~far][C].mean().round(3).to_dict(),'proposed',S['3,25,50,1e-10 (proposed)'][~far][C].mean().round(3).to_dict())
A=pd.concat([lin(x[1].set_index(['target','template']).f05).rename(x[0]) for x in D.groupby(['strictness','min_identity','min_align_len','e'])],axis=1).mean().sort_values(ascending=False); print(A.head(8).round(3).to_string()); print('default rank',list(A.index).index((1,40,100,-30))+1,'of',len(A))
