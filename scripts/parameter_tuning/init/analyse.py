import gzip,glob,json,sys,itertools,collections,math
import numpy as np,pandas as pd
sys.path.insert(0,sys.argv[1]+'/code/test'); sys.path.insert(0,str(__import__('pathlib').Path(__file__).parents[1]))
import evaluateHart2015Essentiality as E
from intervals import ci
R=[json.loads(l) for f in glob.glob('builds/*.jsonl.gz') for l in gzip.open(f,'rt')]
print(len(R),'builds',collections.Counter(r['study'] for r in R))
H=['DLD1','GBM','HCT116','HELA','RPE1']
genes=[l.split('\t')[0].strip('"') for l in open(sys.argv[1]+'/model/genes.tsv')][1:]
st=E.experimental_status(genes,H); dep=pd.read_table('depmap24_dep.tsv',index_col=0)
def truth(r):
    if r['data']=='hart': return st[r['line']]['scored'],st[r['line']]['essential']
    d=dep[r['line']].dropna(); return set(d.index),set(d.index[d>.5])
def score(r):
    sc,es=truth(r); P=set(r['ess'])&sc; tp=len(P&es); fp=len(P-es); fn=len(es-P); tn=len(sc)-tp-fp-fn
    m=E._metrics(tp,tn,fp,fn); return dict(tp=tp,fp=fp,fn=fn,mcc=m['MCC'],f1=m['F1'],sens=m['sensitivity'],prec=tp/max(1,tp+fp))
D=pd.DataFrame([dict(study=r['study'],arm=r['arm'],data=r['data'],line=r['line'],ref=str(r['ref']),seed=r['opt'].get('seed'),draw=r.get('draw'),n=r['n_rxns'],g=len(r['genes']),ness=len(r.get('ess') or []),build=r['build_s'],warn=len(r['warn']),**(score(r) if isinstance(r.get('ess'),list) else {})) for r in R]); D.to_csv('ft-summary.tsv',sep='\t',index=False)
pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
X={i:(set(r['rxns']),set(r.get('ess') or [])) for i,r in enumerate(R)}
def diffs(sel):
    return [(len(X[a][0]^X[b][0]),len(X[a][1]^X[b][1])) for a,b in itertools.combinations(sel,2)]
idx=lambda **k:[i for i,r in enumerate(R) if all((r.get(a) if a!='seed' else r['opt'].get('seed'))==v for a,v in k.items())]
print('\nREPRODUCIBILITY (python): differences between seeds'); rep=[]
for a in ('default','resolve','resolve+prove'):
    per=[]
    for l in H:
        q=diffs(idx(study='repro',arm=a,line=l)); 
        if q: per.append((np.median([x for x,_ in q]),np.median([y for _,y in q]),max(x for x,_ in q),max(y for _,y in q),l))
    if per: t=D[(D.study=='repro')&(D.arm==a)]; print(a,per,'median rxn',np.median([p[0] for p in per]),'genes',np.median([p[1] for p in per]),'time',t.build.median(),'warn',(t.warn>0).mean(),'n',len(t))
ln=[]
for a in ('default','resolve','resolve+prove'):
    s=[i for l in H for i in idx(study='repro',arm=a,line=l,seed=1234)]; q=diffs(s); 
    if q: print('between lines',a,np.median(q,axis=0),len(q))
base={r['line']:i for i,r in enumerate(R) if r['study']=='repro' and r['arm']=='resolve+prove' and r['opt'].get('seed')==1234}
def vs(study,arm=None,tab=None):
    rows=[]
    for i,r in enumerate(R):
        if r['study']==study and (arm is None or r['arm']==arm) and r['line'] in base and r['data']=='hart':
            a,b=X[base[r['line']]],X[i]; rows.append((r['arm'],r['line'],len(a[0]^b[0]),len(a[1]^b[1]),r['n_rxns'],len(b[1])))
    return pd.DataFrame(rows,columns=['arm','line','rxn','ess','n','ness'])
E1=pd.concat([vs('effect'),vs('table'),vs('noise'),vs('ref-hart')]); print('\nEFFECT vs default (resolve+prove)'); print(E1.groupby('arm').agg(n=('rxn','size'),rxn=('rxn','median'),rmin=('rxn','min'),rmax=('rxn','max'),ess=('ess','median'),size=('n','median'),ness=('ness','median')).sort_values('rxn')); E1.to_csv('ft-effects.tsv',sep='\t',index=False)
print('\nESSENTIALITY'); 
for s in ('repro','ref-hart','effect','ref-dep','perm-dep','table'):
    t=D[D.study==s]; 
    if len(t): print(s); print(t.groupby('arm')[['mcc','f1','sens','prec','tp','fp','n','g','ness','build']].mean().round(3).assign(k=t.groupby('arm').size()))
W=D[D.study.isin(['ref-dep','perm-dep'])].assign(k=lambda x:x.study+' '+x.arm).pivot_table(index='line',columns='k',values='mcc'); print(W.round(3)); W.to_csv('ft-dep-mcc.tsv',sep='\t')
for a,b in (('ref-dep 1','ref-dep mean'),('ref-dep 5','ref-dep mean'),('ref-dep p25','ref-dep mean'),('ref-dep mean','perm-dep mean'),('ref-dep 1','perm-dep 1'),('ref-dep p25','ref-dep 1'),('ref-dep 5','ref-dep 1')):
    if a in W and b in W: z=(W[a]-W[b]).dropna(); print(a,'-',b,'%.3f [%.3f, %.3f]'%ci(z),'lines',len(z),'better',(z>0).sum())
