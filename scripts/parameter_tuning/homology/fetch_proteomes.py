import urllib.request,urllib.parse,gzip,time,os,json,re
O='sce spo ani cal hsa mmu dre dme cel ath osa cre eco bsu pae mtu sau sey ddi pfa mja sso cgl syn hpy tma cneo'.split()
def get(u):
    for i in range(9):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=600); return r.read()
        except Exception as e:
            err=e; w=getattr(e,'headers',None); time.sleep(float((w and w.get('Retry-After')) or 10*(i+1)))
    raise err
for o in O:
    if os.path.exists(f'prot/{o}.faa'): continue
    q=urllib.parse.quote(f'xref:kegg-{o}*')
    b=gzip.decompress(get(f'https://rest.uniprot.org/uniprotkb/stream?query={q}&fields=accession,reviewed,xref_kegg,sequence&format=tsv&compressed=true')).decode().split('\n')[1:]
    s={};rev={}
    for l in b:
        f=l.split('\t')
        if len(f)<4: continue
        for x in f[2].split(';'):
            if x.startswith(o+':'):
                i=x[len(o)+1:]
                if (f[1]=='reviewed',len(f[3]))>(rev.get(i,False),len(s.get(i,''))): s[i]=f[3]; rev[i]=f[1]=='reviewed'
    # EC numbers with experimental evidence, read from the flat text (evidence ECO:0000269)
    q=urllib.parse.quote(f'(xref:kegg-{o}*) AND (reviewed:true) AND (ec:*)')
    t=gzip.decompress(get(f'https://rest.uniprot.org/uniprotkb/stream?query={q}&format=txt&compressed=true')).decode(); ec={}
    for e in t.split('\n//\n'):
        ids=re.findall(rf'^DR   KEGG; {o}:([^;]+);',e,re.M); de=' '.join(l[5:].strip() for l in e.split('\n') if l.startswith('DE   ')); de=de.split('Contains:')[0]
        E={m[1] for m in re.finditer(r'EC=(\d+\.\d+\.\d+\.\d+) ?(\{[^}]*\})?',de) if m[2] and 'ECO:0000269' in m[2]}
        for i in ids:
            if E: ec[i]=sorted(E)
    open(f'prot/{o}.faa','w').write(''.join(f'>{k}\n{v}\n' for k,v in s.items())); json.dump(ec,open(f'prot/{o}.ec.json','w')); print(o,len(s),'exp EC',len(ec),flush=True)
