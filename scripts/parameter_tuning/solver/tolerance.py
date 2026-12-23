import os,sys,json,time,random,warnings,logging; warnings.filterwarnings('ignore'); logging.disable(40)
import raven_toolbox,cobra
from raven_toolbox.io.yaml import read_yaml_model
name,solver,tol,sbml=sys.argv[1],sys.argv[2],float(sys.argv[3]),0
cobra.Configuration().processes=1
def load():
    if name=='yeast-GEM': return read_yaml_model('yeast-GEM.yml')
    if name=='ecYeastGEM': return read_yaml_model('ecYeastGEM.yml')
    if name=='Human-GEM': return read_yaml_model(os.environ['HUMANGEM_ROOT']+'/model/Human-GEM.yml')
    return cobra.io.load_json_model(name+'.json')
def main():
    m=load(); m.solver=solver; m.tolerance=tol
    if name=='Human-GEM':
        for r in m.exchanges: r.bounds=(-1,1000)
    t=time.time(); out=dict(model=name,solver=solver,tol=tol); g=m.slim_optimize(error_value=None); out['growth']=g; out['status']=m.solver.status
    rnd=random.Random(1); obj=[r for r in m.reactions if r.objective_coefficient][0]
    ko={}; genes=sorted(x.id for x in m.genes)
    for x in rnd.sample(genes,min(150,len(genes))):
        with m:
            m.genes.get_by_id(x).knock_out(); v=m.slim_optimize(error_value=None); ko[x]=[v,m.solver.status]
    fva={}
    with m:
        if g: obj.lower_bound=0.999*g
        for r in rnd.sample(sorted(x.id for x in m.reactions),100):
            q=[]
            for d in ('min','max'):
                m.objective=m.reactions.get_by_id(r); m.objective_direction=d; q+= [m.slim_optimize(error_value=None),m.solver.status]
            fva[r]=q
    # largest production of each biomass component on its own, demand scaled to 1
    bc={}
    with m:
        for x,c in obj.metabolites.items():
            if c<0:
                d=m.add_boundary(x,type='demand',reaction_id='DMt_'+x.id) if 'DM_'+x.id not in m.reactions else m.reactions.get_by_id('DM_'+x.id); m.objective=d; m.objective_direction='max'; bc[x.id]=[m.slim_optimize(error_value=None),m.solver.status]
    out.update(ko=ko,fva=fva,bc=bc,time=round(time.time()-t,1)); print('RES '+json.dumps(out),flush=True)
main()
