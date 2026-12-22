# gap.py <model> <seed> <loss> <foreign> : draft with a known loss, template with the lost and foreign reactions; every method once
import sys,json,time,random,os,cobra,re,warnings,signal
warnings.filterwarnings('ignore'); import logging; logging.disable(40)
name,seed,loss,foreign=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]); SOLV=(sys.argv[5] if len(sys.argv)>5 else 'gurobi'); import raven_toolbox; cobra.Configuration().solver='gurobi'; cobra.Configuration().processes=1
from raven_toolbox.gapfilling import connect_blocked_reactions,fill_gaps_fast_lp,fill_gaps_milp
from cobra.flux_analysis import flux_variability_analysis as fva
rnd=random.Random(f'{name}{seed}{loss}')
class TO(Exception): pass
def alarm(*a): raise TO()
signal.signal(signal.SIGALRM,alarm)
def openf(m,ids,cut=1e-6):
    ids=[i for i in ids if i in m.reactions]
    if not ids: return set()
    f=fva(m,reaction_list=ids,fraction_of_optimum=0,processes=1).abs().max(axis=1); return set(f.index[f>cut])
def main():
    full=cobra.io.load_json_model(name+'.json')
    for r in full.reactions:
        if r.lower_bound>0: r.lower_bound=0
    bio=[r for r in full.reactions if r.objective_coefficient][0]; g0=full.slim_optimize()
    medium='open' if loss.endswith('-open') else 'shipped'
    if medium=='open':
        for r in full.exchanges: r.bounds=(-1000,1000)
        g0=full.slim_optimize()
    internal=[r.id for r in full.reactions if len(r.compartments)>=1 and not r.boundary and r.id!=bio.id]
    act=openf(full,internal)          # only reactions that can carry flux in the curated model can be judged
    if loss.startswith('random'): lost=set(rnd.sample(sorted(act),round(.05*len(act))))
    else:
        lost=set(); genes=sorted(g.id for g in full.genes); rnd.shuffle(genes); gone=set()
        for g in genes:
            gone.add(g)
            lost={r.id for r in full.reactions if r.id in act and r.genes and not r.gpr.eval(gone)}
            if len(lost)>=.05*len(act): break
    draft=full.copy(); draft.id='draft'; draft.remove_reactions(sorted(lost),remove_orphans=False)
    tm=cobra.Model('template'); tm.add_reactions([full.reactions.get_by_id(i).copy() for i in sorted(lost)])
    bad={'st','free','inf','end','bin','int','gen','bounds','infinity'}
    U=json.load(open('universal.json')); U['reactions']=[r for r in U['reactions'] if r['id'].lower() not in bad]; comps=set(full.compartments); have={r.id for r in full.reactions}
    pool=[r for r in U['reactions'] if r['id'] not in have and len(r['metabolites'])>1 and all(re.sub('.*_','',m) in comps for m in r['metabolites']) and not re.search('BIOMASS|^EX_|^DM_|^SK_',r['id'],re.I)]
    # a foreign reaction with the same stoichiometry as a reaction of the model is not foreign
    st=lambda d: frozenset((k,round(v,4)) for k,v in d.items()); own={st({m.id:v for m,v in r.metabolites.items()}) for r in full.reactions}; own|={frozenset((k,-v) for k,v in s) for s in own}
    pool=[r for r in pool if st(r['metabolites']) not in own]; k=min(len(pool),int(foreign*len(full.reactions))); fr=rnd.sample(sorted(pool,key=lambda r:r['id']),k)
    mets={m.id:m.copy() for m in full.metabolites}; add=[]
    for r in fr:
        q=cobra.Reaction(r['id'],lower_bound=-1000 if r['lower_bound']<0 else 0,upper_bound=1000); q.add_metabolites({mets.setdefault(x,cobra.Metabolite(x,compartment=re.sub('.*_','',x))):v for x,v in r['metabolites'].items()}); add.append(q)
    tm.add_reactions(add)
    for x in (draft,tm):
        for m in x.metabolites: m.name=m.id      # models are merged on the name; the identifier is exact here
    if os.environ.get('EXPORT'):
        from raven_toolbox.io.yaml import write_yaml_model
        t=f"{os.environ['EXPORT']}/{name}-{seed}-{loss}-{foreign:g}"; write_yaml_model(draft,t+'-draft.yml'); write_yaml_model(tm,t+'-template.yml'); json.dump(dict(lost=sorted(lost),bio=bio.id,g0=g0),open(t+'.json','w'))
        if len(sys.argv)>7: return
    ids=[r.id for r in draft.reactions]; dopen=openf(draft,ids); mg=draft.copy(); mg.add_reactions([r.copy() for r in tm.reactions]); mopen=openf(mg,ids); resc=mopen-dopen
    gd=draft.slim_optimize(error_value=0) or 0
    check=draft.copy()
    if SOLV.endswith('9'):
        for q in (draft,tm,check): q.tolerance=1e-9
    if not SOLV.startswith('gurobi'): cobra.Configuration().solver=SOLV; draft.solver=SOLV; tm.solver=SOLV
    def rec(method,f,growth=False):
        t=time.time(); e=None; added=None
        signal.alarm(1500); status=None
        try:
            added=f()
            if hasattr(added,'added_reactions'): status=getattr(added,'exit_status',None); added=added.added_reactions
        except TO: e='time limit 1500 s'
        except Exception as x: e=type(x).__name__+': '+str(x)[:90]
        signal.alarm(0)
        o=dict(model=name,seed=seed,loss=loss,foreign=foreign,solver=SOLV,method=method,n=len(ids),lost=len(lost),rescuable=len(resc),draft_growth=gd,growth_full=g0,time=round(time.time()-t,1),error=e,status=status)
        if added is not None:
            added={a for a in added}; cobra.Configuration().solver='gurobi'; z=check.copy(); z.add_reactions([tm.reactions.get_by_id(a).copy() for a in added if a in tm.reactions]); zo=openf(z,sorted(resc)); g=z.slim_optimize(error_value=0) or 0; cobra.Configuration().solver=SOLV.rstrip('9')
            o.update(added=len(added),right=len(added&lost),connected=len(zo&resc),growth=g,unknown=len([a for a in added if a not in tm.reactions]))
        print('RES '+json.dumps(o),flush=True)
    only=len(sys.argv)>6
    if not only:
        rec('connect, cut-off 1 (default)',lambda:connect_blocked_reactions(draft,tm).added_reactions)
        rec('connect, cut-off 1e-3',lambda:connect_blocked_reactions(draft,tm,threshold=1e-3,min_flux=1e-3).added_reactions)
        rec('fast LP',lambda:fill_gaps_fast_lp(draft,tm,verbose=False,n_proc=3).added_reactions)
        rec('random, same number',lambda:rnd.sample(sorted(r.id for r in tm.reactions),min(len(lost),len(tm.reactions))))
        rec('whole template',lambda:[r.id for r in tm.reactions])
    if gd<0.1*g0:
        for fl in (0.01,0.1,0.9):
            rec(f'growth MILP, floor {fl:g}',lambda:fill_gaps_milp(draft,tm,min_growth=fl*g0,verbose=False),True)
if __name__=='__main__': main()
