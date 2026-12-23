# One case: fseof;model;target;anaerobic;levels;solver, blk;model;tolerance;open_exchanges or ro;model;seed
import os
import sys
import json,time,warnings,logging,traceback; logging.disable(40); warnings.filterwarnings('ignore')
import numpy as np
def main():
    import cobra; from raven_toolbox.io.yaml import read_yaml_model
    f=sys.argv[1].split(';'); t=time.time(); sol=f[5] if f[0]=='fseof' else 'gurobi'
    if sol=='highs': from raven_toolbox.utils.solver import set_default_solver
    cobra.Configuration().solver=sol; cobra.Configuration().processes=int(os.environ.get('THREADS','2'))
    n=f[1]; m=read_yaml_model(n+'.yml'); R={}
    if f[0]=='fseof':
        from raven_toolbox.analysis.flux_scanning import fseof
        an=f[3]=='1'
        if n in('iML1515','e_coli_core'):
            m.reactions.EX_glc__D_e.lower_bound=-10
            if an: m.reactions.EX_o2_e.lower_bound=0
        else: m.reactions.r_1714.lower_bound=-10
        bio=[r.id for r in m.reactions if r.objective_coefficient][0]
        x=fseof(m,f[2],biomass_rxn=bio,n_steps=int(f[4]),max_fraction=.9,correlation_threshold=.9).targets
        c=[k for k in x.columns if 'react' in k.lower()][0]
        R={k:sorted(x[x.target_type==k][c]) for k in('amplify','knockdown','knockout')}
    elif f[0]=='blk':
        from raven_toolbox.manipulation.simplify import remove_no_flux_reactions as q
        ref=json.load(open(os.environ['WORK']+f'/{n}.blk.json')); ref0=set(ref['ref']); md=set(ref['def']); m.tolerance=float(f[2])
        b=set(q(m,open_exchanges=f[3]=='1')); R=dict(n=len(b),false_blocked=sorted(b-ref0),false_open=sorted(ref0-b),not_matlab=sorted(b-md),only_matlab=sorted(md-b))
    elif f[0]=='ro':
        from raven_toolbox.analysis.sampling import random_sampling; import gurobipy as gp
        J=json.load(open(n+'.spec.json'))
        for r,l,u in zip(J['rxn'],J['lb'],J['ub']): m.reactions.get_by_id(r).bounds=(l,u)
        X=random_sampling(m,200,method='random_objective',seed=int(f[2])).samples.reindex(columns=[r.id for r in m.reactions]).to_numpy()
        S=cobra.util.array.create_stoichiometric_matrix(m,array_type='lil').tocsr(); ex=np.array([r.boundary for r in m.reactions]); red=[]; fail=0
        env=gp.Env(empty=True); env.setParam('OutputFlag',0); env.start()
        for v in X:
            if (abs(v)<1e-9).all(): fail+=1; continue
            lo=np.where(ex,v,np.minimum(v,0))-1e-9; hi=np.where(ex,v,np.maximum(v,0))+1e-9
            g=gp.Model(env=env); g.Params.FeasibilityTol=1e-9; g.Params.Threads=1; y=g.addMVar(len(v),lb=lo,ub=hi,obj=np.where(ex,0,np.sign(v))); g.addMConstr(S,y,'=',np.zeros(S.shape[0])); g.optimize()
            if g.Status==2: red.append(abs(v[~ex]).sum()-g.ObjVal)
            else: fail+=1
        red=np.array(red); R=dict(n=len(X),loop=float((red>1e-3).mean()),zero=fail,atBound=float((abs(X)>=999).any(1).mean()),cover=float((np.ptp(X,axis=0)>1e-6).mean()))
    print('RES '+json.dumps(dict(run=sys.argv[1],time=time.time()-t,**R)),flush=True)
if __name__=='__main__':
    try: main()
    except Exception as e: print('RES '+json.dumps(dict(run=sys.argv[1],error=(type(e).__name__+': '+str(e))[:300]))); traceback.print_exc()
