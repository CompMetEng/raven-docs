evalc('setRavenSolver(''gurobi'')'); w=getenv('PROBLEMS'); F=dir(fullfile(w,'*.json')); cutv=getenv('BMODEL');
for i=1:numel(F)
 b=F(i).name(1:end-5); J=jsondecode(fileread(fullfile(w,F(i).name))); evalc('d=readYAMLmodel(fullfile(w,[b ''-draft.yml'']));t=readYAMLmodel(fullfile(w,[b ''-template.yml'']));'); d.id='draft'; t.id='template';
 dOpen=haveFlux(d,1e-6); evalc('mg=mergeModels({d,t},''metNames'',true);'); mo=haveFlux(mg,1e-6,d.rxns); resc=d.rxns(mo(:)&~dOpen(:));
 for a={'reference','fastLP','gapfillMILP'}
  tic; try
   evalc('[nc,cc,add,nm,ef]=fillGaps(d,{t},''algorithm'',a{1},''verbose'',false,''supressWarnings'',true);');
   o=haveFlux(nm,1e-6,resc); s=solveLP(nm); g=0; if ~isempty(s.f), g=abs(s.f); end
   fprintf('RES %s\n',jsonencode(struct('problem',b,'cut',cutv,'method',a{1},'lost',numel(J.lost),'rescuable',numel(resc),'added',numel(add),'right',sum(ismember(add,J.lost)),'connected',sum(o),'growth',g,'full',J.g0,'flag',ef,'time',toc)));
  catch e, fprintf('RES %s\n',jsonencode(struct('problem',b,'cut',cutv,'method',a{1},'error',e.message))); end
 end
end
