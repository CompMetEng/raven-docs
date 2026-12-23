import urllib.request,zipfile,io,re,time,os
A=dict(l.split()[:2] for l in """lser GCF_051521515.1
nlt GCF_056320005.1
hprs GCF_041222555.1
ecal GCF_041429995.1
cchi GCF_015680905.1
ptau GCF_031772625.1
lmio GCF_053477565.2
acaj GCF_043228905.1
dsz GCF_047967505.1
slib GCA_014083905.1
stbb GCA_015680775.2""".split('\n'))
for o,a in A.items():
    for i in range(4):
        try:
            z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/{a}/download?include_annotation_type=PROT_FASTA&include_annotation_type=CDS_FASTA',timeout=600).read())); break
        except Exception as e: print(o,e); time.sleep(10)
    n=z.namelist(); p=[x for x in n if x.endswith('protein.faa')]; c=[x for x in n if 'cds' in x and x.endswith('.fna')]
    if not p or not c: print(o,n); continue
    P={}
    for b in z.read(p[0]).decode().split('>')[1:]: h,s=b.split('\n',1); P[h.split()[0]]=s.replace('\n','')
    best={}
    for l in z.read(c[0]).decode().split('\n'):
        if l.startswith('>'):
            pid=re.search(r'\[protein_id=([^\]]+)',l); gi=re.search(r'GeneID:(\d+)',l); lt=re.search(r'\[locus_tag=([^\]]+)',l)
            g=gi[1] if gi else lt[1] if lt else None
            if pid and g and len(P.get(pid[1],''))>len(best.get(g,'')): best[g]=P[pid[1]]
    ko={l.split('\t')[0].split(':')[1] for l in open(f'ko_{o}.tsv') if ':' in l}
    open(f'new/{o}.faa','w').write(''.join(f'>{k}\n{v}\n' for k,v in best.items())); print(o,len(best),'KO genes',len(ko),'found',len(ko&set(best)),flush=True)
