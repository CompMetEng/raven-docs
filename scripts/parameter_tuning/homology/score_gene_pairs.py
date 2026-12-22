import tarfile,gzip,io,json,sys,itertools,glob,os,collections
import numpy as np,pandas as pd
from multiprocessing import Pool
C=['q','s','ev','id','len','bit','cov']
def ref(o,kind):
    if kind=='ec': return {g:set(e) for g,e in json.load(open(o+'.ec.json')).items()}
    d=collections.defaultdict(set)
    for l in open(o+'.ko'): g,k=l.split(); d[g].add(k)
    return d
def seqlen(o):
    d={};g=None
    for l in open(o+'.faa'):
        if l[0]=='>': g=l[1:].strip(); d[g]=0
        else: d[g]+=len(l.strip())
    return d
def one(p):
    a,b=os.path.basename(p)[:-4].split('_'); t=tarfile.open(p); R=[];band=[]
    rd=lambda n: pd.read_csv(gzip.open(t.extractfile(n)),sep='\t',names=C,dtype={'q':str,'s':str})
    REF={}
    for k in ('ec','ko'):
        A,Bb=ref(a,k),ref(b,k); inv=collections.defaultdict(set)
        for g,e in Bb.items():
            for x in e: inv[x].add(g)
        REF[k]=(A,Bb,{(g,h) for g,e in A.items() for x in e for h in inv.get(x,())})
    L=seqlen(b)
    for tool in ('bl','dm500','dm25'):
        f,r=rd(f'{tool}_{a}_{b}.tsv.gz'),rd(f'{tool}_{b}_{a}.tsv.gz'); r=r.rename(columns={'q':'s','s':'q'})
        # keep only hits between genes that a reference judges
        ga=set().union(*[set(REF[k][0]) for k in REF]); gb=set().union(*[set(REF[k][1]) for k in REF]); f=f[f.q.isin(ga)&f.s.isin(gb)]; r=r[r.q.isin(ga)&r.s.isin(gb)]
        def pairs(ide,ln,ev,strict,bit=None):
            x=[]
            for h,side in ((f,'q'),(r,'s')):
                h=h[(h.id>=ide)&(h.len>=ln)&((h.ev<ev) if bit is None else (h.bit>=bit))]
                if strict==3: h=h[h.bit==h.groupby(side).bit.transform('max')]
                x.append(set(zip(h.q,h.s)))
            return x[0]&x[1]
        S=[(i,l,e,s,None) for i in (20,25,30,35,40,45,50,60) for l in (0,50,100,150,200) for e in (1e-3,1e-5,1e-10,1e-20,1e-30,1e-50) for s in (1,3)]
        S+=[(i,l,0,s,bt) for i in (0,25,30,35,40) for l in (0,) for s in (1,3) for bt in (50,80,100,130,200)]
        if tool!='bl': S=[x for x in S if x[1]==100 and x[2]==1e-30]
        for i,l,e,s,bt in S:
            P=pairs(i,l,e,s,bt)
            for k,(A,Bb,T) in REF.items():
                J={x for x in P if x[0] in A and x[1] in Bb}; tp=len(J&T)
                R.append((a,b,tool,k,i,l,e,s,bt,len(J),tp,len(T)))
        if tool=='bl':
            f2=f.sort_values('bit').drop_duplicates(['q','s'],keep='last')
            for k,(A,Bb,T) in REF.items():
                j=f2[f2.q.isin(A)&f2.s.isin(Bb)]; ok=[(x in T) for x in zip(j.q,j.s)]
                j=j.assign(ok=ok,sl=j.s.map(L)); j=j[j.ev<1e-5]
                g=j.groupby([pd.cut(j.id,[0,20,25,30,35,40,45,50,60,70,100]),pd.cut(j.sl,[0,100,150,300,1e5])],observed=False).ok.agg(['size','sum']).reset_index(); g.columns=['id','slen','n','ok']; g.insert(0,'ref',k); g.insert(0,'b',b); g.insert(0,'a',a); band.append(g)
                # how many pairs pass identity and length and fail the E-value
                q=j[(j.id>=40)&(j.len>=100)]; q2=j[(j.id>=40)&(j.len>=50)]; R.append((a,b,'evcheck',k,40,100,1e-30,0,None,len(q),int((q.ev>=1e-30).sum()),int((q[q.ev>=1e-30].ok).sum()))); R.append((a,b,'evcheck',k,40,50,1e-30,0,None,len(q2),int((q2.ev>=1e-30).sum()),int((q2[q2.ev>=1e-30].ok).sum())))
    return R,pd.concat(band),t.extractfile('times').read().decode()
if __name__=='__main__':
    F=sorted(glob.glob(sys.argv[1]+'/*.tar'))
    with Pool(12) as p: X=p.map(one,F,chunksize=1)
    pd.DataFrame([r for x in X for r in x[0]],columns='a b tool ref ide len ev strict bit n tp truth'.split()).to_csv(sys.argv[2]+'/hom.tsv',sep='\t',index=False); pd.concat([x[1] for x in X]).to_csv(sys.argv[2]+'/homband.tsv',sep='\t',index=False); open(sys.argv[2]+'/homtimes.txt','w').write(''.join(x[2] for x in X)); print(len(F))
