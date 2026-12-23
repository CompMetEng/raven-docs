% One case per line of the file named by RUNS; the comment of each case has its fields.
A=getenv('WORK'); w=pwd; evalc('setRavenSolver(''gurobi'')'); maxNumCompThreads(str2double(getenv('THREADS')));
L=splitlines(strtrim(fileread(getenv('RUNS'))));
for q=1:numel(L)
 f=strsplit(L{q},';'); t=tic;
 try
  evalc('m=readYAMLmodel(fullfile(w,[f{2} ''.yml'']));'); bio=m.rxns{find(m.c~=0,1)};
  switch f{1}
   case 'fseof' % fseof;model;target;anaerobic;n;solver
    evalc('setRavenSolver(f{6})'); m=medium(m,f{2},str2double(f{4})); evalc('tg=FSEOF(m,bio,f{3},''iterations'',str2double(f{5}),''coefficient'',0.9,''corrThreshold'',0.9);');
    R=struct('amplify',{m.rxns(tg.amplify)},'knockdown',{m.rxns(tg.knockdown)},'knockout',{m.rxns(tg.knockout)}); evalc('setRavenSolver(''gurobi'')');
   case 'ok' % ok;model;target;anaerobic;k;minGrowth;relative
    m=medium(m,f{2},str2double(f{4})); s=solveLP(m); mu=abs(s.f); g=str2double(f{6}); if f{7}=='1', g=g*mu; end
    if g>=mu, R=struct('mu',mu,'g',g,'n',0,'note','minGrowth above the optimum'); else
    evalc('o=runSimpleOptKnock(m,f{3},bio,''maxNumKO'',str2double(f{5}),''minGrowth'',g);'); [bs,bi]=max(o.score); R=struct('mu',mu,'g',g,'n',numel(o.score),'best',bs,'rate',o.prodRate(bi),'growth',o.growthRate(bi),'ko',{o.KO(bi,:)}); if isempty(bs), R=struct('mu',mu,'g',g,'n',0); end; end
   case 'dfba' % dfba;model;X0
    m=setParam(m,'lb','EX_glc__D_e',-10); s=solveLP(m,1); mu=s.f; X0=str2double(f{3}); G0=20; Y=mu/10; td=log(1+G0*Y/X0)/mu; Xe=X0+G0*Y; R=struct('mu',mu,'td',td,'Xe',Xe,'dt',[],'terr',[],'xerr',[]);
    dt=1; for k=1:11, [~,ex]=getExchangeRxns(m); evalc('[C,E,T,X]=runDynamicFBA(m,{''EX_glc__D_e''},G0,X0,dt,ceil(1.5*td/dt)+2,{''EX_glc__D_e''},{''EX_co2_e'',''EX_o2_e'',''EX_h2o_e'',''EX_h_e'',''EX_nh4_e'',''EX_pi_e''});'); c=C(strcmp(E,'EX_glc__D_e'),:); i=find(c<1e-6*G0,1); if isempty(i), i=numel(T); end; R.dt(k)=dt; R.terr(k)=(T(i)-td)/(log(2)/mu); R.xerr(k)=(X(end)-Xe)/Xe; dt=dt/2; end
   case 'blk' % blk;model
    [r0,und]=cone(m); wm=widen(m); R=struct('n',numel(m.rxns),'ref',sum(r0),'und',numel(und)); cs=[1e-8 1e-7 1e-6 1e-5];
    for c=cs, b=~haveFlux(wm,c); R.(['w' num2str(-log10(c))])=[sum(b) sum(b&~r0) sum(~b&r0)]; if c==1e-6, R.falseBlocked=m.rxns(b&~r0); R.falseOpen=m.rxns(~b&r0); end; end
    b=~haveFlux(m,1e-6); R.raw6=[sum(b) sum(b&~r0) sum(~b&r0)]; fid=fopen(fullfile(A,[f{2} '.blk.json']),'w'); fprintf(fid,'%s',jsonencode(struct('ref',{m.rxns(r0)},'def',{m.rxns(~haveFlux(wm,1e-6))}))); fclose(fid);
   case 'ro' % ro;model;rule;inf;minFlux;k;seed;solver
    J=jsondecode(fileread(fullfile(w,[f{2} '.spec.json']))); [~,ix]=ismember(J.rxn,m.rxns); m.lb(ix)=J.lb; m.ub(ix)=J.ub; evalc('setRavenSolver(f{8})'); a={'method','randomObjective','nSamples',200,'nObjectives',str2double(f{6}),'replaceBoundsWithInf',f{4}=='1','minFlux',f{5}=='1','seed',str2double(f{7}),'supressErrors',false};
    if strcmp(f{3},'R2'), g=jsondecode(fileread(fullfile(A,[f{2} '.good.json']))); a=[a {'goodRxns',find(ismember(m.rxns,g))}]; end
    if strcmp(f{3},'def'), a={'method','randomObjective','nSamples',200,'seed',str2double(f{7})}; end
    try, evalc('[X,gr]=randomSampling(m,a{:});'); X=full(X); evalc('setRavenSolver(''gurobi'')'); R=loops(m,X); R.good=numel(gr); catch e2, evalc('setRavenSolver(''gurobi'')'); R=struct('failed',e2.message); end
  end
  R.run=L{q}; R.time=toc(t); fprintf('RES %s\n',jsonencode(R));
 catch e, fprintf('RES %s\n',jsonencode(struct('run',L{q},'error',[e.message ' @' e.stack(1).name ':' num2str(e.stack(1).line)]))); end
end
function m=medium(m,n,an)
if startsWith(n,'iML')||startsWith(n,'e_coli'), m=setParam(m,'lb','EX_glc__D_e',-10); if an, m=setParam(m,'lb','EX_o2_e',0); end; end
if strcmp(n,'yeast-GEM'), m=setParam(m,'lb','r_1714',-10); end
if strcmp(n,'ecYeastGEM'), m=setParam(m,'lb','r_1714',-10); end
end
function wm=widen(m)
b=abs([m.lb;m.ub]); W=max([1000;b(isfinite(b))]); wm=m; r=m.lb<0; f=m.ub>0; wm.lb(r)=max(m.lb(r)*1000,-W); wm.ub(f)=min(m.ub(f)*1000,W);
end
function [bl,und]=cone(m)
n=numel(m.rxns); p.A=sparse(m.S); p.rhs=zeros(size(m.S,1),1); p.sense='='; p.lb=zeros(n,1); p.ub=zeros(n,1); p.lb(m.lb<0)=-Inf; p.ub(m.ub>0)=Inf; p.modelsense='max'; o.OutputFlag=0; o.FeasibilityTol=1e-9; o.NumericFocus=3; o.Threads=1; bl=true(n,1); und=[];
parfor i=1:n, [bl(i),u]=one(p,i,o); if u, und=[und i]; end; end
end
function [b,u]=one(p,i,o)
b=true; u=false; for d=[1 -1], if d==1&&p.ub(i)==0||d==-1&&p.lb(i)==0, continue; end; q=p; q.obj=zeros(numel(p.lb),1); q.obj(i)=d; if d==1, q.ub(i)=1; else, q.lb(i)=-1; end; r=gurobi(q,o); if ~isfield(r,'objval'), u=true; continue; end; if r.objval>1-1e-6, b=false; u=false; return; elseif r.objval>1e-9, u=true; end; end
end
function R=loops(m,X)
% a sample has a loop when the internal flux can be lowered with the same exchange fluxes and signs
[~,ex]=getExchangeRxns(m); in=setdiff(1:numel(m.rxns),ex); p.A=sparse(m.S); p.rhs=zeros(size(m.S,1),1); p.sense='='; o.OutputFlag=0; o.FeasibilityTol=1e-9; k=0; ns=size(X,2); red=zeros(ns,1); fail=0;
for j=1:ns, v=X(:,j); if all(abs(v)<1e-9), fail=fail+1; continue; end; p.lb=min(v,0)-1e-9; p.ub=max(v,0)+1e-9; p.lb(ex)=v(ex)-1e-9; p.ub(ex)=v(ex)+1e-9; p.obj=sign(v); p.obj(ex)=0; r=gurobi(p,o); if isfield(r,'objval'), red(j)=sum(abs(v(in)))-r.objval; else, fail=fail+1; end; end
R=struct('n',ns,'loop',mean(red>1e-3),'redMedian',median(red),'zero',fail,'atBound',mean(any(abs(X)>=999,1)),'cover',mean(max(X,[],2)-min(X,[],2)>1e-6));
end
