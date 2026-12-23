import cobra,pandas as pd,itertools,gzip,collections,warnings,re,logging
warnings.filterwarnings('ignore'); logging.disable(40); cobra.Configuration().solver='glpk'
from multiprocessing import Pool
from raven_toolbox.reconstruction.homology import get_model_from_homology
from raven_toolbox.reconstruction.kegg.query import assign_kos
M=dict(eco='iML1515',bsu='iYO844',mtu='iEK1008',hpy='iIT341',tma='iLJ478',ppu='iJN1463',stm='STM_v1_0',ype='iPC815',cdf='iCN900',sce='iMM904')
mod={}
for o,f in M.items(): m=cobra.io.load_json_model(f+'.json'); m.id=o; [setattr(r,'id',r.id+'_') for r in list(m.reactions) if r.id.lower() in ('st','free','inf','end','bin','int','gen','bounds')]; mod[o]=m
ids={o:{l[1:].strip() for l in open(f'prot/{o}.faa') if l[0]=='>'} for o in M}
C='from_gene to_gene evalue identity align_len bitscore ppos'.split()
def H(a,b): d=pd.read_csv(f'hits/{a}_{b}.csv',names=C,dtype={'from_gene':str,'to_gene':str}); d.insert(0,'to_id',b); d.insert(0,'from_id',a); return d
sim={}
for a,b in itertools.permutations(M,2):
    h=H(a,b); sim[a,b]=h.sort_values('bitscore').drop_duplicates('from_gene',keep='last').identity.median()
def score(t,genes,rx=None):
    g=mod[t]; G={x.id for x in g.genes if x.reactions}&ids[t]; P=set(genes)&ids[t]; tp=len(P&G); r=dict(genes=len(P),gprec=tp/max(1,len(P)),grec=tp/len(G))
    if rx is not None:
        T={x.id for x in g.reactions if x.genes and not x.boundary}; Q=set(rx); r.update(rxns=len(Q),rprec=len(Q&T)/max(1,len(Q)),rrec=len(Q&T)/len(T))
    return r
def homo(t,tmpl,**k):
    h=pd.concat([H(a,b) for x in tmpl for a,b in ((t,x),(x,t))]); res=get_model_from_homology([mod[x] for x in tmpl],h,t,**k); m=res.model
    return {g.id for g in m.genes if not g.id.startswith('OLD')},{r.id for r in m.reactions if r.genes}
def kegg(t,c=1e-30,g=.9):
    d=pd.read_csv(f'hm/{t}.tsv',sep='\t',names=['gene','ko','evalue','bit'],dtype={'gene':str}); a=assign_kos(d[['ko','gene','evalue']],cutoff=c,min_score_ratio_g=g); return {x for v in a.values() for x in v}
def job(j):
    kind,t,tm,k=j
    try:
        if kind=='homology': g,r=homo(t,tm,**k); s=score(t,g,r)
        elif kind=='kegg': s=score(t,kegg(t,**k))
        else: g,r=homo(t,tm,**k); s=score(t,g|kegg(t)); 
    except Exception as e: s=dict(error=str(e)[:100])
    return dict(kind=kind,target=t,templates='+'.join(tm),n_templates=len(tm),sim=max([sim[t,x] for x in tm] or [0]),opt=str(k),**{a:k.get(a) for a in ('min_identity','strictness','max_evalue','min_align_len','complex_policy')},c=k.get('c'),g=k.get('g'),**s)
J=[]
for t in M:
    rank=sorted((x for x in M if x!=t),key=lambda x:-sim[t,x])
    for x in rank: J+=[('homology',t,(x,),dict(min_identity=i,strictness=s,max_evalue=e,min_align_len=l)) for i in (20,25,30,35,40,45,50) for s in (1,3) for e in (1e-10,1e-30) for l in (50,100)]
    for x in rank[:1]: J+=[('homology',t,(x,),dict(complex_policy=p)) for p in ('flag','keep','drop')]
    for n in (2,3,5,9): J+=[('homology',t,tuple(rank[:n]),k) for k in (dict(),dict(preferred_order=rank[:n]),dict(preferred_order=rank[:n],min_identity=35),dict(preferred_order=rank[:n],min_identity=25,strictness=3))]
    J+=[('kegg',t,(),dict(c=c,g=g)) for c in (1e-10,1e-30,1e-50,1e-70) for g in (.8,.9,.95,1.0)]
    J+=[('merged',t,tuple(rank[:n]),{}) for n in (1,3)]
    J+=[('merged',t,tuple(rank[:1]),dict(min_identity=35))]
if __name__=='__main__':
    with Pool(32) as p: R=p.map(job,J,chunksize=2)
    pd.DataFrame(R).to_csv('route.tsv',sep='\t',index=False); print(len(R),sum('error' in r for r in R),[r['error'] for r in R if 'error' in r][:5])
