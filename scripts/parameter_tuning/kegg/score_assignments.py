# grid of cut-offs on stored hmmsearch tables; one row per organism and setting
import gzip,json,glob,os,re,sys,itertools,collections
import numpy as np,pandas as pd
from multiprocessing import Pool
rx=pd.read_table('kegg120_ko_reaction.tsv.gz',dtype=str); kr=rx.groupby(rx.columns[0])[rx.columns[1]].apply(set).to_dict()
samp={x[0]:g for g,o in json.load(open('sample3.json')) for x in o}
want=set(samp)|{'sce','eco','cme','mge'}
gk=collections.defaultdict(set); kos=set()
for l in gzip.open('kegg120_organism_gene_ko.tsv.gz','rt'):
    o,g,k=l.rstrip('\n').split('\t'); kos.add(k)
    if o in want: gk[o].add((g,k))
NEW='lser nlt hprs ecal cchi ptau lmio acaj dsz slib stbb'.split()
for o in NEW:
    ids=set(gzip.open(f'ids_{o}.gz','rt').read().split())
    gk[o]={(a.split(':')[1],b.split(':')[1].strip()) for a,b in (l.split('\t') for l in open(f'ko_{o}.tsv') if '\t' in l) if b.split(':')[1].strip() in kos and a.split(':')[1] in ids}
CUT=[1e-10,1e-20,1e-30,1e-40,1e-50,1e-60,1e-70,1e-80,1e-100,1e-120,1e-150]; G=[0.7,0.8,0.9,0.95,1.0]; K=[0,0.3,0.5]; BITS=[100,150,200,250,300,400,500]
ALL={}
for p in glob.glob('koall/*.gz'):
    d=collections.defaultdict(set)
    for l in gzip.open(p,'rt'):
        if '\t' in l: a,b=l.rstrip().split('\t'); d[a.split(':')[1]].add(b.split(':')[1])
    ALL[os.path.basename(p)[:-3]]=d
def why(P,T,o):
    A=ALL.get(o,{}); w=collections.Counter()
    for g,k in P-T:
        a=A.get(g); w['none' if not a else 'same' if k in a else 'metabolic' if a&kos else 'outside']+=1
    return {'w_'+x:w[x] for x in ('none','same','metabolic','outside')}
def met(P,T):
    tp=len(P&T); p=tp/len(P) if P else 0; r=tp/len(T); f=lambda b:(1+b*b)*p*r/(b*b*p+r) if p+r else 0
    RP=set().union(*[kr.get(k,set()) for _,k in P]) if P else set(); RT=set().union(*[kr.get(k,set()) for _,k in T]); rtp=len(RP&RT)
    return dict(n=len(P),prec=p,rec=r,f05=f(.5),f1=f(1),rprec=rtp/len(RP) if RP else 0,rrec=rtp/len(RT),rnovel=len(RP-RT))
def one(a):
    o,txt=a; lines=txt.split('\n'); h=lines[0]; lib='euk' if 'eukaryotes' in h else 'prok'; nseq=int(re.search(r'seqs=(\d+)',h)[1])
    T=gk.get(o)
    if not T: return []
    f=[l.split('\t') for l in lines[1:] if l]; gene=np.array([x[0].split(':')[-1] for x in f]); ko=np.array([x[1] for x in f]); ev=np.array([float(x[2]) for x in f]); bit=np.array([float(x[3]) for x in f])
    inl=np.isin(ko,list(kos)); gene,ko,ev,bit=gene[inl],ko[inl],ev[inl],bit[inl]
    gi,g=np.unique(gene,return_inverse=True); ki,k=np.unique(ko,return_inverse=True)
    base=dict(org=o,lib=lib,nseq=nseq,set='new' if o in NEW else 'old4' if o in('sce','eco','cme','mge') else 'sample',grp='|'.join(samp.get(o,['','',o])[1:]),truth=len(T)); R=[]
    def run(s,keep,kr_,gr_,larger): # s larger = better
        i=np.flatnonzero(keep)
        if len(i)==0: return set()
        b=np.zeros(len(ki)); np.maximum.at(b,k[i],s[i]); i=i[s[i]/b[k[i]]>=kr_-1e-12]
        b=np.zeros(len(gi)); np.maximum.at(b,g[i],s[i]); i=i[s[i]/b[g[i]]>=gr_-1e-12]
        return {(gi[x],ki[y]) for x,y in zip(g[i],k[i])}
    nprof={'euk':2724,'prok':4246}[lib]
    for conv,E in (('matlab',ev),('python',ev*nprof/nseq)):
        fl=min([1e-250]+list(E[E>0])); s=-np.log(np.maximum(E,fl))
        for c,kk,gg in itertools.product(CUT,K,G):
            if conv=='python' and (kk!=0.3 or gg!=0.9 or c!=1e-30): continue
            R.append(dict(base,rule=conv,cut=c,kr=kk,gr=gg,**(lambda P:{**met(P,T),**why(P,T,o)})(run(s,E<=c,kk,gg,1))))
    for c,gg in itertools.product(BITS,G): R.append(dict(base,rule='bits',cut=c,kr=0.3,gr=gg,**(lambda P:{**met(P,T),**why(P,T,o)})(run(bit,bit>=c,0.3,gg,1))))
    return R
if __name__=='__main__':
    import tarfile; D=sys.argv[1]; A={}
    for p in glob.glob(D+'/part-*.tar'):
        for m in tarfile.open(p):
            if m.isfile(): A[os.path.basename(m.name)[:-7]]=gzip.decompress(tarfile.open(p).extractfile(m).read()).decode()
    for p in glob.glob(D+'/*.tsv.gz'):
        o=os.path.basename(p)[:-7]
        if o in NEW: A[o]=gzip.open(p,'rt').read()
    with Pool(16) as ex: R=[r for x in ex.imap_unordered(one,A.items()) for r in x]
    d=pd.DataFrame(R); d.to_csv(sys.argv[2],sep='\t',index=False,float_format='%.5g'); print(len(A),'organisms',len(d),'rows')
