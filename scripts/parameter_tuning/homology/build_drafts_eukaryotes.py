# build_drafts_eukaryotes.py <target> <processes> : drafts of one organism from each other one; reactions and genes against its curated model
import cobra,pandas as pd,re,warnings,logging,sys,os,itertools; from multiprocessing import Pool
warnings.filterwarnings('ignore'); logging.disable(40); cobra.Configuration().solver='glpk'
from raven_toolbox.reconstruction.homology import get_model_from_homology
M=dict(sce='iMM904',hsa='Recon3D',mmu='iMM1415',cge='iCHOv1',tcr='iIS312',pfa='iAM_Pf480',pti='iLB1027_lipid'); T=sys.argv[1]; TD='.'; mod={}
for o,f in M.items():
    m=cobra.io.load_json_model(f'models/{f}.json'); m.id=o
    for r in m.reactions:
        if r.id.lower() in ('st','free','inf','end','bin','int','gen','bounds'): r.id+='_'
        if '_AT' in r.gene_reaction_rule: r.gene_reaction_rule=re.sub(r'_AT\d+\b','',r.gene_reaction_rule)
    cobra.manipulation.remove_genes(m,[g for g in list(m.genes) if not g.reactions],remove_reactions=False); mod[o]=m
ids={o:{l[1:].strip() for l in open(f'prot/{o}.faa') if l[0]=='>'} for o in M}
C='from_gene to_gene evalue identity align_len bitscore ppos'.split()
def H(a,b): d=pd.read_csv(f'{TD}/hits/{a}_{b}.csv.gz',names=C,dtype={'from_gene':str,'to_gene':str}); d.insert(0,'to_id',b); d.insert(0,'from_id',a); return d
h={x:(H(T,x),H(x,T)) for x in M if x!=T}; sim={x:v[0].sort_values('bitscore').drop_duplicates('from_gene',keep='last').identity.median() for x,v in h.items()}
g=mod[T]; G={x.id for x in g.genes if x.reactions}&ids[T]; R={x.id for x in g.reactions if x.genes and not x.boundary and {y.id for y in x.genes}&ids[T]}
def job(j):
    x,s,i,l,e=j
    try:
        m=get_model_from_homology([mod[x]],pd.concat(h[x]),T,strictness=s,min_identity=i,min_align_len=l,max_evalue=e).model; P={y.id for y in m.genes if not y.id.startswith('OLD')}&ids[T]; Q={r.id for r in m.reactions if r.genes}; a=len(Q&R); p,q=a/max(1,len(Q)),a/len(R); t=len(P&G)
        r=dict(rxns=len(Q),rprec=p,rrec=q,f05=1.25*p*q/(.25*p+q) if p+q else 0,genes=len(P),gprec=t/max(1,len(P)),grec=t/len(G))
    except Exception as ex: r=dict(error=str(ex)[:150])
    return dict(target=T,template=x,sim=sim[x],strictness=s,min_identity=i,min_align_len=l,max_evalue=e,ref_rxns=len(R),ref_genes=len(G),**r)
J=[(x,s,i,l,e) for x in h for s in (1,3) for i in (20,25,30,35,40,45,50) for l in (50,100) for e in (1e-10,1e-30)]
if __name__=='__main__':
    with Pool(int(sys.argv[2])) as p: pd.DataFrame(p.map(job,J,chunksize=1)).to_csv(f'{TD}/eukaryotes-{T}.tsv',sep='\t',index=False)
