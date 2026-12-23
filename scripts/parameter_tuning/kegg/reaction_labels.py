import warnings,logging; warnings.filterwarnings('ignore'); logging.disable(40)
import cobra,pandas as pd,gzip,tempfile,os,re
from raven_toolbox.io.yaml import read_yaml_model
m=read_yaml_model('kegg120_reference_model.yml.gz'); fl=pd.read_table('kegg120_rxn_flags.tsv.gz',dtype=str); kr=pd.read_table('kegg120_ko_reaction.tsv.gz',dtype=str); K=set(kr.iloc[:,1])|set(kr.iloc[:,0])
idc=fl.columns[0]; print(list(fl.columns),len(m.reactions))
def form(x):
    f=x.formula
    if not f:
        i=x.annotation.get('inchi'); i=i[0] if isinstance(i,list) else i
        f=i.split('/')[1] if i and '/' in i else None
    if not f or re.search(r'[(*]|(?<![A-Z])n|R(?![a-z])',f): return None
    e={}
    for part in f.split('.'):
        k=re.match(r'^(\d*)(.*)',part); q=int(k[1] or 1)
        for a,c in re.findall(r'([A-Z][a-z]?)(\d*)',k[2]): e[a]=e.get(a,0)+q*int(c or 1)
    return e
def bal(r):
    e={}
    for x,v in r.metabolites.items():
        f=form(x)
        if f is None: return 'undefined'
        for k,q in f.items(): e[k]=e.get(k,0)+q*v
    return 'balanced' if not {k for k,q in e.items() if abs(q)>1e-6 and k!='H'} else 'unbalanced'
F={c:set(fl[idc][fl[c].str.lower().isin(['1','true'])]) for c in fl.columns[1:]}
al=set().union(*F.values()); F['no label']={r.id for r in m.reactions}-al; rows=[]
for c,s in F.items():
    R=[m.reactions.get_by_id(i) for i in s if i in m.reactions]; b=pd.Series([bal(r) for r in R]).value_counts().to_dict(); rows.append(dict(label=c,n=len(R),with_KO=sum(r.id in K for r in R),**{k:round(100*v/max(1,len(R)),1) for k,v in b.items()}))
print(pd.DataFrame(rows).to_string(index=False)); pd.DataFrame(rows).to_csv(os.environ['OUT']+'/labels.tsv',sep='\t',index=False)

odd=[x for x in m.metabolites if not re.match('^[CG]\\d{5}',x.id)]; print('odd metabolites',[(x.id,[r.id for r in x.reactions][:4]) for x in odd[:6]],len(odd))
