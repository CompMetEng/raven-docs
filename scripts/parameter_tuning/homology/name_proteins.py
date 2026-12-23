# name_proteins.py <GenBank protein.faa> <genomic.gff> : proteins of the eukaryotes with the gene names of the BiGG models
# reads <organism>.tsv.gz from UniProt (accession, reviewed, gene_names, xref_geneid, length, sequence) and the models as JSON
import json,re,gzip,csv,os,sys,io
csv.field_size_limit(10**9); os.makedirs('prot',exist_ok=True); F,GF=sys.argv[1:]
M=dict(hsa='Recon3D',mmu='iMM1415',cge='iCHOv1',pfa='iAM_Pf480',pti='iLB1027_lipid',sce='iMM904',tcr='iIS312')
for o,m in M.items():
    G={re.sub(r'_AT\d+$','',g['id']) for g in json.load(open(m+'.json'))['genes']}; best={}; n=0
    def add(ids,rev,s):
        for x in ([x for x in ids if x in G] or ids[:1]):
            v=(rev,len(s),s)
            if x not in best or v>best[x]: best[x]=v
    if o=='tcr':
        L={}
        for l in open(GF):
            if '\tCDS\t' in l:
                a=dict(x.split('=',1) for x in l.rstrip().split('\t')[8].split(';') if '=' in x); L[a.get('protein_id')]=a.get('locus_tag')
        for b in open(F).read().split('>')[1:]:
            n+=1; h,s=b.split('\n',1); p=h.split()[0]; add([L.get(p,p)],False,s.replace('\n',''))
    else:
        for r in csv.DictReader(io.StringIO(gzip.open(o+'.tsv.gz','rt').read()),delimiter='\t'):
            n+=1; g=[x for x in (r['GeneID'].split(';') if o in('hsa','mmu','cge') else re.split(r'[ /;]',r['Gene Names'])) if x]
            if o=='sce': g=[x.replace('-','_') for x in g if re.match(r'(Y[A-P][LR]\d{3}[WC](-[A-Z])?|Q\d{4}|R\d{4}[WC])$',x)] or g
            if g: add(g,r['Reviewed']=='reviewed',r['Sequence'])
    open(f'prot/{o}.faa','w').write(''.join(f'>{x}\n{v[2]}\n' for x,v in best.items())); print(o,'entries',n,'proteins',len(best),'model genes',len(G),'with protein',len(G&set(best)),sorted(G-set(best))[:5],flush=True)
