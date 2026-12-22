"""F-score and bootstrap interval of a mean, resampled over groups such as organisms or cell lines."""
import pandas as pd,numpy as np,random
def F(tp,n,t,b):
    p=tp/max(n,1); r=tp/max(t,1); return (1+b*b)*p*r/(b*b*p+r) if p+r else 0
def ci(d,cl=None,B=4000,seed=1):
    r=np.random.default_rng(seed); d=np.asarray(d,float)
    if cl is None: m=[d[r.integers(0,len(d),len(d))].mean() for _ in range(B)]
    else:
        g={}; 
        for x,c in zip(d,cl): g.setdefault(c,[]).append(x)
        k=list(g); m=[np.mean(np.concatenate([g[k[i]] for i in r.integers(0,len(k),len(k))])) for _ in range(B)]
    return d.mean(),np.percentile(m,2.5),np.percentile(m,97.5)
