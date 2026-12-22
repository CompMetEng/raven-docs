# ft.py <config json> : one ftINIT build and its task-essential genes; prints one JSON line
import os,sys,json,pickle,gzip,time,warnings,random,math
import numpy as np,pandas as pd,cobra
sys.setrecursionlimit(100000); cobra.Configuration().solver='gurobi'; cobra.Configuration().processes=1
from raven_toolbox.init import ftinit
from raven_toolbox.init.score import gene_scores_from_expression,score_reactions_from_genes
def main():
    c=json.loads(sys.argv[1]); t0=time.time()
    prep=pickle.load(open(f"prep-{c.get('prep',1)}.pkl",'rb'))
    T=pd.read_table({'hart':os.environ['HUMANGEM_ROOT']+'/data/datasets/Hart2015_RNAseq.txt','dep':'depmap24_tpm.tsv'}[c['data']],index_col=0).astype(float).fillna(0)
    model_genes={g.id for g in prep.ref_model.genes}; T=T[T.index.isin(model_genes)]
    lev=T[c['line']].copy()
    if c.get('noise'):
        r=np.random.default_rng(c.get('draw',0)); lev=lev*np.exp(r.normal(0,c['noise'],len(lev)))
    ref=c['ref']
    if ref=='mean': cols=c.get('table') or list(T.columns); base=T[cols].copy(); base[c['line']]=lev; R=base.mean(axis=1)
    elif ref=='median': R=T.median(axis=1)
    elif isinstance(ref,str) and ref[0]=='p': R=pd.Series(np.percentile(lev[lev>0],float(ref[1:])),index=lev.index)
    else: R=pd.Series(float(ref),index=lev.index)
    gs=gene_scores_from_expression(lev.to_dict(),R.to_dict())
    if c.get('perm') is not None:
        k=sorted(gs); v=[gs[x] for x in k]; random.Random(c['perm']).shuffle(v); gs=dict(zip(k,v))
    opt=dict(c.get('opt',{})); ngs=opt.pop('no_gene_score',-2.0)
    rs=score_reactions_from_genes(prep.ref_model,gs,no_gene_score=ngs)
    with warnings.catch_warnings(record=True) as W:
        warnings.simplefilter('always'); m=ftinit(prep,rxn_scores=rs,gene_scores=gs,**opt)
    t1=time.time(); out=dict(c,build_s=round(t1-t0),n_rxns=len(m.reactions),rxns=[r.id for r in m.reactions],genes=[g.id for g in m.genes],
        warn=sorted({str(w.message)[:110] for w in W if 'ftINIT' in str(w.message) or 'tie' in str(w.message).lower() or 'task' in str(w.message).lower()}))
    if c.get('ess',True):
        from taskEssentialGenes import find_task_essential_genes
        out['ess']=sorted(find_task_essential_genes(m,prep.tasks,processes=1))
    out['total_s']=round(time.time()-t0); print('RES '+json.dumps(out),flush=True)
if __name__=='__main__': main()
