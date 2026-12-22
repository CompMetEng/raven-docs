# share of reactions that each flux cut-off calls blocked, against the answer without any cut-off
import sys,json,cobra,numpy as np,pandas as pd,os,pickle
from cobra.flux_analysis import flux_variability_analysis as fva
cobra.Configuration().solver='gurobi'; name=sys.argv[1]
def load():
    if name=='yeast-GEM': from raven_toolbox.io.yaml import read_yaml_model; return read_yaml_model('yeast-GEM.yml')
    if name=='Human-GEM': from raven_toolbox.io.yaml import read_yaml_model; return read_yaml_model(os.environ['HUMANGEM_ROOT']+'/model/Human-GEM.yml')
    return cobra.io.load_json_model(name+'.json')
def zero_forced(m):
    for r in m.reactions:
        if r.lower_bound>0: r.lower_bound=0
        if r.upper_bound<0: r.upper_bound=0
if __name__=='__main__':
    m=load(); zero_forced(m); ex=[r for r in m.exchanges]; growth=m.slim_optimize(); rows=[]
    # truth for a medium: every open direction gets the same large bound, so only the directions count
    for med in ('as shipped','main uptake 1','main uptake 10','all exchanges open'):
        with m:
            if med=='all exchanges open':
                for r in ex: r.bounds=(-1000,1000)
            elif med!='as shipped':
                fin=[r for r in ex if r.lower_bound<0 and r.lower_bound>-900 and any('C' in (x.elements or {}) for x in r.metabolites)]
                for r in fin: r.lower_bound=-float(med.split()[-1])
            f=fva(m,fraction_of_optimum=0,processes=16); a=f.abs().max(axis=1)
            up=max([-r.lower_bound for r in ex if -900<r.lower_bound<0] or [1000])
        with m:
            if med=='all exchanges open':
                for r in ex: r.bounds=(-1000,1000)
            for r in m.reactions: r.bounds=(-1000 if r.lower_bound<0 else 0, 1000 if r.upper_bound>0 else 0)
            t=fva(m,fraction_of_optimum=0,processes=16).abs().max(axis=1)>1e-4
        for c in (1,0.1,1e-3,1e-5,1e-6,1e-8):
            b=a>c; rows.append(dict(model=name,medium=med,cut=c,n=len(a),truth_blocked=int((~t).sum()),called_blocked=int((~b).sum()),wrongly_blocked=int((~b&t).sum()),wrongly_open=int((b&~t).sum()),uptake=up,growth=growth))
    pd.DataFrame(rows).to_csv(f"{os.environ['WORK']}/blk-{name}.tsv",sep='\t',index=False)
