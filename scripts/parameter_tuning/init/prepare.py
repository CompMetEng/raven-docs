import sys,pickle,functools,cobra,time,os
sys.setrecursionlimit(100000); cobra.Configuration().solver='gurobi'; cobra.Configuration().processes=1
import estimateEssentialGenes as e
from raven_toolbox.tasks.tasklist import parse_task_list
from raven_toolbox.init import prep_init_model
from raven_toolbox.io.yaml import read_yaml_model
scale=sys.argv[1]=='1'
e.prep_init_model=functools.partial(prep_init_model,processes=16,scale=scale)
if __name__=='__main__':
    t=time.time(); m=read_yaml_model(os.environ['HUMANGEM_ROOT']+'/model/Human-GEM.yml'); p=e._prep_human_model_for_ftinit(m,parse_task_list(os.environ['HUMANGEM_ROOT']+'/data/metabolicTasks/metabolicTasks_Essential.txt'))
    pickle.dump(p,open(sys.argv[2],'wb')); print('prep',time.time()-t,len(p.min_model.reactions),len(p.essential_rxns),len(p.tasks))
