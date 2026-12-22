# figures of the parameter-tuning pages, one light and one dark SVG each
import json,sys,matplotlib; matplotlib.use('svg'); import matplotlib.pyplot as plt, math
D=json.load(open(sys.argv[1])); O=sys.argv[2]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.hashsalt':'raven','axes.spines.top':False,'axes.spines.right':False})
for mode,(ink,grid,a,b,g) in {'light':('#333333','#d9dfe5','#c8551b','#1f6fce','#8a949e'),'dark':('#d5dade','#3a434c','#ee7d45','#5aa2f2','#8a949e')}.items():
    plt.rcParams.update({k:ink for k in ('text.color','axes.labelcolor','xtick.color','ytick.color','axes.edgecolor')})
    def fig(w,h,n=1): f,ax=plt.subplots(1,n,figsize=(w,h)); f.patch.set_alpha(0); [(x.patch.set_alpha(0),x.grid(color=grid,lw=.6),x.set_axisbelow(True)) for x in (ax if n>1 else [ax])]; return f,ax
    def save(f,n): f.tight_layout(); f.savefig(f'{O}/{n}-{mode}.svg',transparent=True,metadata={'Date':None}); plt.close(f)
    f,ax=fig(6.6,3.4)
    for s,c,m,l in ((1,a,'o','strictness 1: hits that pass in both directions'),(3,b,'s','strictness 3: mutual best hits')):
        p=[x for x in D['hom'] if x['s']==s]; ax.plot([x['rec'] for x in p],[x['prec'] for x in p],color=c,marker=m,label=l)
        for x in p:
            if x['i'] in (25,40,50): ax.annotate(f"{x['i']} %",(x['rec'],x['prec']),xytext=(0,-14 if s==1 else 7),textcoords='offset points',ha='center')
    ax.set_xlabel('Reactions of the curated model found (fraction)'); ax.set_ylabel('Reactions of the draft in\nthe curated model (fraction)'); ax.legend(frameon=False,loc='lower left'); ax.set_ylim(.44,.61); save(f,'homology')
    f,axs=fig(6.8,3.1,2)
    for x,st,t in zip(axs,('sample','new'),('222 organisms in the profiles','11 organisms added later')):
        for gr,c,m in ((.9,a,'o'),(1.0,b,'s')):
            p=sorted((q for q in D['kegg'] if q['set']==st and q['gr']==gr),key=lambda q:-q['e']); x.plot([q['rec'] for q in p],[q['prec'] for q in p],color=c,marker=m,label=f'ratio {gr}')
            q=next(q for q in p if q['e']==-30); x.plot(q['rec'],q['prec'],'o',ms=12,mfc='none',mec=ink)
        x.set_title(t,fontsize=9); x.set_xlabel('Reactions found (fraction)')
    axs[0].set_ylabel('Reactions right (fraction)'); axs[0].legend(frameon=False,loc='lower left'); save(f,'kegg')
    f,ax=fig(6.6,4.4); Rw=[('Another seed',D['seed'],*D['rep'][0]['pyr'],1)]+[(e['n'],e['m'],e['lo'],e['hi'],0) for e in D['eff']]+[('Another cell line',D['lines'],D['lines'],D['lines'],1)]
    for i,(n,m,lo,hi,r) in enumerate(Rw): ax.plot([lo,hi],[-i,-i],color=ink if r else b,lw=1.6); ax.plot(m,-i,'o',color=ink if r else b)
    ax.set_yticks([-i for i in range(len(Rw))],[r[0] for r in Rw]); ax.set_xscale('log'); ax.set_xticks([10,100,1000],['10','100','1000']); ax.set_xlabel('Reactions that differ from the model with the mean as reference'); ax.grid(axis='y',visible=False); save(f,'ftinit-options')
    f,ax=fig(6.6,2.7); p=D['routes']
    ax.barh([-i for i in range(len(p))],[100*q['rec'] for q in p],color=[b if 'KEGG' in q['n'] else g for q in p],height=.65); ax.set_yticks([-i for i in range(len(p))],[q['n'] for q in p]); ax.set_xlabel('Genes of the curated model in the draft (%)'); ax.set_xlim(0,100); ax.grid(axis='y',visible=False)
    for i,q in enumerate(p): ax.text(100*q['rec']+1,-i,f"{100*q['rec']:.0f}",va='center')
    save(f,'draft-sources')
