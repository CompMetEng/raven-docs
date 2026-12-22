import gzip,glob,json,pandas as pd,numpy as np
R={}
for f in glob.glob('tolerance/*.jsonl.gz'):
    for l in gzip.open(f,'rt'): d=json.loads(l); R[d['model'],d['solver'],d['tol']]=d
rows=[]
for (m,s,t),d in sorted(R.items()):
    b=R.get((m,'gurobi',1e-9)); g0=b['growth'] or 0
    call=lambda x,r: (x[0] or 0)<r*g0
    bad=lambda x: x is not None and x!='optimal'
    rows.append(dict(model=m,solver=s,tol=t,growth_rel=None if d['growth'] is None else (d['growth']-g0)/g0,
     fail=sum(q[1] not in('optimal','infeasible') for q in d['ko'].values())+sum((x not in('optimal',)) for q in d['fva'].values() for x in q[1::2])+sum(q[1]!='optimal' for q in d['bc'].values()),
     n=len(d['ko'])+200+len(d['bc']),ko1e6=sum(call(d['ko'][k],1e-6)!=call(b['ko'][k],1e-6) for k in b['ko']),ko01=sum(call(d['ko'][k],.01)!=call(b['ko'][k],.01) for k in b['ko']),ko1=sum(call(d['ko'][k],.1)!=call(b['ko'][k],.1) for k in b['ko']),
     fva=sum(any(abs((x or 0)-(y or 0))>1e-3*max(1,abs(y or 0)) for x,y in zip(d['fva'][k][::2],b['fva'][k][::2])) for k in b['fva']),
     bio=sum(((d['bc'][k][0] or 0)>1e-6)!=((b['bc'][k][0] or 0)>1e-6) for k in b['bc']),time=d['time']))
pd.set_option('display.width',200); D=pd.DataFrame(rows); print(D.to_string(index=False)); D.to_csv('lp-summary.tsv',sep='\t',index=False)
