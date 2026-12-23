# One run: model;tag;method;name=value,... It saves the same reactions as sample_matlab.m.
import sys,json,time,os,warnings,logging,traceback; logging.disable(40)
import numpy as np
def main():
    import raven_toolbox,cobra; from scipy.io import savemat
    from raven_toolbox.io.yaml import read_yaml_model
    from raven_toolbox.analysis.sampling import random_sampling
    from raven_toolbox.analysis.crhmc import sample_crhmc
    A=os.environ['WORK']; n,tag,method,opt=sys.argv[1].split(';'); cobra.Configuration().solver='gurobi'; cobra.Configuration().processes=int(os.environ.get('THREADS','2'))
    m=read_yaml_model(n+'.yml'); J=json.load(open(n+'.spec.json')); C=json.load(open(f'{A}/{n}.cmp.json'))
    for r,l,u in zip(J['rxn'],J['lb'],J['ub']): m.reactions.get_by_id(r).bounds=(l,u)
    o={k:(int(v) if v.lstrip('-').isdigit() else float(v)) for k,v in (x.split('=') for x in opt.split(','))}; info=None; w=[]
    if method=='prep_good':
        from raven_toolbox.analysis.sampling import find_good_reactions
        t=time.time(); g=find_good_reactions(m); json.dump(sorted(g),open(f'{A}/{n}.good.json','w')); print('RES '+json.dumps(dict(model=n,tag=tag,good=len(g),time=time.time()-t))); return
    t=time.time(); c0=time.process_time()
    with warnings.catch_warnings(record=True) as W:
        warnings.simplefilter('always')
        if method=='crhmc': X,info=sample_crhmc(m,**o); X=np.asarray(X); X=X if X.shape[0]==len(m.reactions) else X.T
        else: X=random_sampling(m,method=method,**o).samples.reindex(columns=[r.id for r in m.reactions]).to_numpy().T
        w=sorted({str(q.message)[:120] for q in W})[:3]
    el=time.time()-t; cpu=time.process_time()-c0; ix={r.id:i for i,r in enumerate(m.reactions)}; St=cobra.util.array.create_stoichiometric_matrix(m,array_type='lil').tocsr()
    R=dict(model=n,tag=tag,method=method,opt=opt,n=X.shape[1],time=el,cpu=cpu,res=float(np.abs(St@X).max()),warn=w)
    if info is not None: R.update(term=info.terminate_reason,rhat=float(info.rhat_max),fixed=len(info.fixed_rxns),thin=len(info.thin_free_rxns),fb=info.fallback,dim=info.dimension,fixedR=list(info.fixed_rxns),thinR=list(info.thin_free_rxns))
    savemat(f'{A}/s/{n}__{tag}.mat',dict(x=X[[ix[r] for r in C['rxns']]].astype('float32'),growth=X[ix[C['growth']]]),do_compression=True); print('RES '+json.dumps(R),flush=True)
if __name__=='__main__':
    try: main()
    except Exception as e: print('RES '+json.dumps(dict(run=sys.argv[1],error=(type(e).__name__+': '+str(e))[:300]))); traceback.print_exc()
