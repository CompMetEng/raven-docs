# one random organism per taxonomic group of KEGG, proteins with a KEGG gene name from UniProt
import json,random,urllib.request,urllib.parse,re,os,time,collections,gzip,sys
from concurrent.futures import ThreadPoolExecutor
org=json.load(open('org.json')); rnd=random.Random(1)
grp=collections.defaultdict(list)
for k,(t,p,n) in org.items(): grp[tuple(p[:3])].append(k)
have=collections.Counter(l.split('\t')[0] for l in gzip.open('kegg120_organism_gene_ko.tsv.gz','rt'))
def get(u):
    for i in range(9):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=300); return r.read(),r.headers
        except Exception as e:
            err=e; w=getattr(e,'headers',None); time.sleep(float((w and w.get('Retry-After')) or 10*(i+1)))
    raise err
kog=collections.defaultdict(set)
for l in gzip.open('kegg120_organism_gene_ko.tsv.gz','rt'):
    f=l.rstrip('\n').split('\t'); kog[f[0]].add(f[1])
def one(item):
    out=[]
    g,os_=item; os_=sorted(os_); random.Random(str(g)).shuffle(os_)
    for o in [x for x in os_ if have[x]>100][:25]:
        if len(out)==3: break
        if os.path.exists(f'prot3/{o}.faa') and os.path.getsize(f'prot3/{o}.faa'):
            s={x.split('\n')[0] for x in open(f'prot3/{o}.faa').read().split('>')[1:]}; out.append((o,len(s),have[o],round(len(kog[o]&s)/len(kog[o]),2))); continue
        q=urllib.parse.quote(f'xref:kegg-{o}*')
        b,h=get(f'https://rest.uniprot.org/uniprotkb/search?query={q}&size=1&fields=accession&format=tsv')
        n=int(h.get('x-total-results',0))
        if n<400: continue
        if len(out)==3: break
        b,_=get(f'https://rest.uniprot.org/uniprotkb/stream?query={q}&fields=accession,xref_kegg,sequence&format=tsv&compressed=true')
        s={}
        for l in gzip.decompress(b).decode().split('\n')[1:]:
            f=l.split('\t')
            if len(f)<3: continue
            for x in f[1].split(';'):
                if x.startswith(o+':'):
                    i=x[len(o)+1:]
                    if len(f[2])>len(s.get(i,'')): s[i]=f[2]
        cov=len(kog[o]&set(s))/len(kog[o])
        if cov<0.7: continue
        open(f'prot3/{o}.faa','w').write(''.join(f'>{k}\n{v}\n' for k,v in s.items()))
        out.append((o,len(s),have[o],round(cov,2)))
    print(g,out,flush=True); return g,out
with ThreadPoolExecutor(2) as ex: res=list(ex.map(one,grp.items()))
json.dump(res,open('sample3.json','w'))

