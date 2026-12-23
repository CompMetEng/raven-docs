# compare_fseof.py <folder>: shared targets between numbers of levels, solvers and toolboxes
import json,glob,sys
B=sys.argv[1]; R={}  # folder with the output files
for f in glob.glob(B+'/python*.txt'):
    for l in open(f,errors='replace'):
        if not l.startswith('RES {'): continue
        r=json.loads(l[4:])
        if r['run'].startswith('fseof'): R[('py',)+tuple(r['run'].split(';')[1:])]={k:set(r.get(k) or []) for k in('amplify','knockdown','knockout')}
for f in glob.glob(B+'/matlab*.txt'):
    for l in open(f,errors='replace'):
        if l.startswith('RES {'):
            r=json.loads(l[4:]); 
            if r['run'].startswith('fseof') and 'error' not in r: R[('ml',)+tuple(r['run'].split(';')[1:])]={k:set([r[k]] if isinstance(r.get(k),str) else r.get(k) or []) for k in('amplify','knockdown','knockout')}
def J(a,b): a={(k,x) for k in a for x in a[k]}; b={(k,x) for k in b for x in b[k]}; return len(a&b)/len(a|b) if a|b else 1
C=sorted({k[1:4] for k in R})
for c in C:
    for la in('py','ml'):
        g=lambda n,s:R.get((la,)+c+(n,s))
        if g('10','gurobi') is None: continue
        print(c,la,'n',{k:len(v) for k,v in g('10','gurobi').items()},'10/50 %.3f 20/50 %.3f | gurobi/highs %.3f'%(J(g('10','gurobi'),g('50','gurobi')),J(g('20','gurobi'),g('50','gurobi')),J(g('10','gurobi'),g('10','highs'))),'| py/ml %.3f'%J(R[('py',)+c+('10','gurobi')],R[('ml',)+c+('10','gurobi')]) if ('ml',)+c+('10','gurobi') in R else '')
