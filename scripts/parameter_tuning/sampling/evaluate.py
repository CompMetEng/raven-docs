# evaluate.py <model>: the sampling runs of one model against the rules that were set before the runs.
import sys,os,json,glob,re,itertools; import numpy as np; from scipy.io import loadmat; from scipy.special import kolmogorov
A=os.environ['WORK']; n=sys.argv[1]; F=loadmat(f'{A}/{n}.fb.mat'); c=F['c'].ravel()-1; W=(F['mx'].ravel()-F['mn'].ravel())[c]
D={}
def L(t):
    if t not in D:
        p=f'{A}/s/{n}__{t}.mat'
        if not os.path.exists(p): return None
        d=loadmat(p); D[t]=(d['x'].astype('float64'),d['growth'].ravel().astype('float64'))
    return D[t]
def grp(p,ss): return [x for x in (L(p+str(s)) for s in ss) if x is not None]
def splitR(X):  # X list of reactions x samples
    k=min(x.shape[1] for x in X)//2; H=np.stack([h for x in X for h in (x[:,:k],x[:,k:2*k])]); m=H.mean(2); w=H.var(2,ddof=1).mean(0); b=k*m.var(0,ddof=1)
    with np.errstate(all='ignore'): r=np.sqrt(((k-1)/k*w+b/k)/w)
    r[(w==0)&(b==0)]=1; return np.nan_to_num(r,nan=1,posinf=99)
def Z(a,b): v=a.var(1,ddof=1)+b.var(1,ddof=1); d=b.mean(1)-a.mean(1); return np.where(v>0,d/np.sqrt(np.where(v>0,v,1)),np.where(abs(d)<1e-12,0,100))
def ess(x):  # per reaction, Geyer initial positive sequence through FFT
    k=x.shape[1]; y=x-x.mean(1,keepdims=True); f=np.fft.rfft(y,2*k,axis=1); a=np.fft.irfft(f*np.conj(f),axis=1)[:,:k]; v=a[:,:1].copy(); v[v==0]=1; a=a/v; p=a[:,0:-1:2]+a[:,1::2]; ok=np.cumprod(p>0,axis=1); return np.minimum(k/np.maximum(-1+2*(p*ok).sum(1),1/k),k)
def summ(X):
    g=[x[1] for x in X]; X=[x[0] for x in X]
    if len(X)<2: return None
    r=splitR(X); z=np.concatenate([abs(Z(a,b)) for a,b in itertools.combinations(X,2)]); e=np.mean([ess(x) for x in X],0)
    return dict(runs=len(X),n=X[0].shape[1],rhat101=float((r<1.01).mean()),rhat105=float((r<1.05).mean()),rhat_med=float(np.median(r)),rhat_max=float(r.max()),z99=float(np.percentile(z,99)),zmax=float(z.max()),ess_med=float(np.median(e)),ess_min=float(e.min()),growth=[float(np.median(v)) for v in g])
Q=[5,50,95]; qs=lambda x: np.percentile(x,Q,axis=1)/W
def shift(a,b): return abs(qs(a)-qs(b)).max(0)
def ks(a,b):  # KS with effective sizes
    ea,eb=ess(a),ess(b); d=np.empty(len(a))
    for i in range(len(a)):
        x=np.sort(a[i]); y=np.sort(b[i]); al=np.concatenate([x,y]); d[i]=abs(np.searchsorted(x,al,'right')/len(x)-np.searchsorted(y,al,'right')/len(y)).max()
    m=ea*eb/(ea+eb); return d,kolmogorov(np.sqrt(m)*d)
def bh(p,q=.05): s=np.sort(p); k=np.nonzero(s<=q*np.arange(1,len(p)+1)/len(p))[0]; return 0 if len(k)==0 else int(k[-1]+1)
R=dict(model=n,compared=len(c)); S={}
for t,p,ss in [('ref','ref',range(101,109)),('crhmc','crhmc-s',range(1,5)),('crhmc4000','crhmc4000-s',range(1,5))]+[(k,k+'-s',range(1,5)) for k in('achr100','achr1000','achr10000','chrr100','chrr1000','py-crhmc','py-achr100','py-achr1000','py-achr10000')]:
    g=grp(p,ss); s=summ(g) if g else None
    if s: S[t]=s
R['conv']=S; ref=grp('ref',range(101,109))
if len(ref)>=4:
    P=np.concatenate([x[0] for x in ref],1); gp=np.concatenate([x[1] for x in ref]); R['refGrowth']=float(np.median(gp)); R['refAccepted']=S['ref']['rhat101']
    # noise floor: one reference run against the other ones
    nul=np.stack([shift(r[0],np.concatenate([q[0] for q in ref if q is not r],1)) for r in ref]); fl=np.percentile(nul,99); R['floor']=float(fl); C={}
    for t,p,ss in [(k,k+'-s',range(1,5)) for k in('crhmc','achr100','achr1000','achr10000','chrr100','chrr1000','py-crhmc','py-chrr1000','py-achr100','py-achr1000','py-achr10000')]:
        g=grp(p,ss)
        if g:
            x=np.concatenate([q[0] for q in g],1); sh=shift(x,P); d,pv=ks(x[:, ::max(1,x.shape[1]//4000)],P[:, ::8]); C[t]=dict(within=float((sh<=fl).mean()),shift_med=float(np.median(sh)),shift95=float(np.percentile(sh,95)),shift_max=float(sh.max()),ks_med=float(np.median(d)),ks_rej=bh(pv),growth=float(np.median(np.concatenate([q[1] for q in g]))))
    R['vsRef']=C
# languages
R['lang']={}
for k in('crhmc','achr100','achr1000','achr10000'):
    a,b=grp(k+'-s',range(1,5)),grp('py-'+k+'-s',range(1,5))
    if a and b: x=np.concatenate([q[0] for q in a],1); y=np.concatenate([q[0] for q in b],1); d,pv=ks(x,y); R['lang'][k]=dict(ks_med=float(np.median(d)),rej=bh(pv),z99=float(np.percentile(abs(Z(x,y)),99)))
# minFluxWidth and solverThreshold
b=grp('thin1e-7-s',range(1,6))
if len(b)>=3:
    X=[x[0] for x in b]; P=np.concatenate(X,1); nul=np.concatenate([shift(X[i],np.concatenate(X[:i]+X[i+1:],1)) for i in range(len(X))]); fl=np.percentile(nul,99); gn=[float(np.median(x[1])) for x in b]
    r=splitR(X); R['thin']=dict(ref_rhat101=float((r<1.01).mean()),ref_rhat_max=float(r.max()),null99=float(fl),null_growth=[min(gn),max(gn)],values={})
    for k in('thin1e-6','thin1e-5','thin1e-4','thr1e-2'):
        g=grp(k+'-s',range(1,4))
        if g: sh=np.stack([shift(x[0],P) for x in g]); R['thin']['values'][k]=dict(above=[float((q>fl).mean()) for q in sh],median_above=float((np.median(sh,0)>fl).mean()),max=float(sh.max()),growth=[float(np.median(x[1])) for x in g])
print('RES '+json.dumps(R))
