import gzip,re,collections,pandas as pd,numpy as np,random
MAP={**{k:'c' for k in('cytoplasm','cytosol')},**{k:'n' for k in('nucleus','nucleoplasm')},**{k:'m' for k in('mitochondrion','mitochondria','mitochondrial')},'peroxisome':'p','endoplasmic reticulum':'er','golgi apparatus':'g','golgi':'g','vacuole':'v','lysosome/vacuole':'v','lysosome':'v','extracellular':'e','extracellular space':'e','extracellular region':'e','secreted':'e','cell membrane':'ce','plasma membrane':'ce','cell envelope':'ce','lipid particle':'lp','lipid droplet':'lp','chloroplast':'h','plastid':'h'}
def ref(sp):
    R={};nonexp={}
    for e in gzip.open(f'up_{sp}.txt.gz','rt').read().split('\n//\n'):
        gn=set(re.findall(r'(?:Name|OrderedLocusNames|Synonyms|ORFNames)=([^;]+);',' '.join(l[5:] for l in e.split('\n') if l.startswith('GN'))))
        g=set()
        for x in gn: g|={re.sub(r' ?\{.*?\}','',y).strip().upper() for y in x.split(',')}
        m=re.search(r'-!- SUBCELLULAR LOCATION: (.*?)(?=CC   -!-|CC   ---|\n[^C])',e,re.S)
        if not m: continue
        t=re.sub(r'\nCC\s+',' ',m[1]); t=t.split('Note=')[0]; a=set()
        if t.startswith('['): continue
        for s in re.split(r'\.\s|;\s|\.$',t):
            if 'ECO:0000269' not in s: continue
            w=re.sub(r'\{.*?\}','',s).strip().rstrip('.').lower().split(',')[0].strip()
            for k,c in MAP.items():
                if re.match(rf'{re.escape(k)}\b',w): a.add(c)
        if a:
            for x in g: R[x]=a
    return R
rows=[];rnd=random.Random(1)
for sp in ('yeast','human','mouse','arabidopsis'):
    R=ref(sp)
    for ch in ('integrated','textmining','predictions'):
        d=pd.read_csv(f'f_{sp}_{ch}.gz',sep='\t',names=['id','sym','term','s'],dtype={'id':str,'sym':str}).dropna(); d['s']=pd.to_numeric(d.s,errors='coerce'); d=d.dropna()
        d['g']=np.where(d.sym.str.upper().isin(R),d.sym.str.upper(),d.id.str.upper())
        for mp in ('default','without cytoplasm'):
            q=d if mp=='default' else d[d.term!='cytoplasm']; q=q.assign(c=q.term.map(MAP))
            for mc in (0,1,2,3):
                w=q[q.s>=mc].groupby(['g','c']).s.max().unstack(fill_value=0)
                n_all=len(w); w=w[w.index.isin(R)]
                if not len(w): continue
                mx=w.max(axis=1); T=w.eq(mx,axis=0); ties=T.sum(axis=1)>1; tc=ties&(T['c'] if 'c' in T else False)
                ok=[]; f=collections.Counter()
                for g,row in T.iterrows():
                    best=list(row.index[row]); t=R[g]; ok.append(sum(b in t for b in best)/len(best))
                    for b in best: f[('tp' if b in t else 'fp',b)]+=1/len(best)
                    if not set(best)&t: 
                        for x in t: f[('fn',x)]+=1/len(t)
                F=[]
                for c in set(MAP.values()):
                    tp,fp,fn=f['tp',c],f['fp',c],f['fn',c]
                    if tp+fn>=10: F.append(2*tp/(2*tp+fp+fn))
                b=[np.mean(rnd.choices(ok,k=len(ok))) for _ in range(300)]
                rows.append(dict(species=sp,channel=ch,map=mp,minconf=mc,ref=len(R),genes=len(w),coverage=len(w)/len(R),ties=ties.mean(),ties_with_c=np.mean(tc),right=np.mean(ok),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),macroF1=np.mean(F)))
                if mc==0 and mp=='default':
                    z=w.div(mx,axis=0)
                    for t in (.3,.45,.5,.55,.7,.9): P=(z>t); k=[(len(set(r.index[r])&R[g]),int(r.sum()),len(R[g])) for g,r in P.iterrows()]; a=np.array(k); p=a[:,0].sum()/a[:,1].sum(); rr=a[:,0].sum()/a[:,2].sum(); rows.append(dict(species=sp,channel=ch,map=f'second compartment above {t}',minconf=0,ref=len(R),genes=len(w),coverage=a[:,1].mean(),ties=p,right=rr,macroF1=2*p*rr/(p+rr)))
pd.DataFrame(rows).to_csv('loc.tsv',sep='\t',index=False,float_format='%.4f')
