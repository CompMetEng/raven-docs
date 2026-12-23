# 24 cell lines, one random line per lineage, not the five of Hart 2015; metabolic genes of Human-GEM by symbol
import os,random
import pandas as pd
m=pd.read_csv('Model.csv').set_index('ModelID')
dep=pd.read_csv('dep.csv',index_col=0); tpm=pd.read_csv('tpm.csv',index_col=0)
g=pd.read_table(os.environ['HUMANGEM_ROOT']+'/model/genes.tsv',dtype=str); s2e={s.upper():e for s,e in zip(g.geneSymbols.fillna(''),g.genes) if s}
for d in (dep,tpm): d.columns=[c.split(' (')[0].upper() for c in d.columns]
print(len(g),'genes; in CRISPR',len(set(dep.columns)&set(s2e)),'in RNA',len(set(tpm.columns)&set(s2e)))
ok=[i for i in dep.index if i in tpm.index and i in m.index]; m=m.loc[ok]
bad=m.StrippedCellLineName.str.upper().isin(['DLD1','HCT116','HELA','RPE1','HRPE1','HCT15']); m=m[~bad]
r=random.Random(1); sel=[]
lin=sorted(m.groupby('OncotreeLineage').groups.items(),key=lambda x:(-len(x[1]),x[0]))
for l,ix in lin[:24]: sel.append(r.choice(sorted(ix)))
print(len(ok),'lines with both;',len(lin),'lineages'); print(m.loc[sel,['StrippedCellLineName','OncotreeLineage']].to_string())
cols=[c for c in tpm.columns if c in s2e]; T=(2**tpm.loc[sel,cols]-1).T; T=T[~T.index.duplicated()]; T.index=[s2e[c] for c in T.index]; T.columns=m.loc[sel,'StrippedCellLineName']; T.index.name='genes'; T.round(4).to_csv('depmap24_tpm.tsv',sep='\t')
cols=[c for c in dep.columns if c in s2e]; D=dep.loc[sel,cols].T; D=D[~D.index.duplicated()]; D.index=[s2e[c] for c in D.index]; D.columns=T.columns; D.index.name='genes'; D.round(4).to_csv('depmap24_dep.tsv',sep='\t')
E=D>0.5; print('essential metabolic genes per line',E.sum().describe().round(1).to_dict()); print('essential in all',int(E.all(axis=1).sum()),'in some',int(E.any(axis=1).sum()))
