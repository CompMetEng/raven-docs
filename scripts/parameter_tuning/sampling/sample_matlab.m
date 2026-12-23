% One run per line of the file named by RUNS: model;tag;method;name=value,...
% The method prep calculates the flux ranges and selects the compared reactions.
A=getenv('WORK'); w=pwd; evalc('setRavenSolver(''gurobi'')'); maxNumCompThreads(str2double(getenv('THREADS')));
L=splitlines(strtrim(fileread(getenv('RUNS')))); cur='';
for q=1:numel(L)
 f=strsplit(L{q},';'); n=f{1};
 try
  if ~strcmp(cur,n)
   J=jsondecode(fileread(fullfile(w,[n '.spec.json']))); evalc('model=readYAMLmodel(fullfile(w,[n ''.yml'']));'); [~,ix]=ismember(J.rxn,model.rxns); assert(all(ix>0)); model.lb(ix)=J.lb; model.ub(ix)=J.ub; cur=n;
  end
  if strcmp(f{3},'prep')
   t=tic; [mn,mx]=getAllowedBounds(model,'verifyEnds',true); s=solveLP(model); wd=mx-mn; c=find(wd>=1e-4); rng(1); if numel(c)>1500, c=sort(c(randperm(numel(c),1500))); end
   g=find(strcmp(model.rxns,J.obj)); rxns=model.rxns; save(fullfile(A,[n '.fb.mat']),'mn','mx','c','g','rxns','-v7'); fid=fopen(fullfile(A,[n '.cmp.json']),'w'); fprintf(fid,'%s',jsonencode(struct('rxns',{model.rxns(c)},'growth',J.obj))); fclose(fid);
   fprintf('RES {"model":"%s","tag":"prep","growth":%g,"free":%d,"blocked":%d,"compared":%d,"time":%g}\n',n,s.f,sum(wd>1e-9),sum(wd<=1e-9),numel(c),toc(t)); continue
  end
  F=load(fullfile(A,[n '.fb.mat'])); o=struct2cell(struct()); o={}; k=strsplit(f{4},','); for i=1:numel(k), z=strsplit(k{i},'='); o(end+1:end+2)={z{1},str2double(z{2})}; end
  lastwarn(''); t=cputime; tt=tic; args=[{'method',f{3}},o]; if strcmp(f{3},'crhmc'), args=[args {'fluxBounds',[F.mn(:) F.mx(:)],'threads',str2double(getenv('THREADS'))}]; end
  [log,X,info]=evalc('localrun(model,args)'); cpu=cputime-t; el=toc(tt); X=full(X); x=single(X(F.c,:)); growth=X(F.g,:); res=max(abs(model.S*X),[],'all');
  R=struct('model',n,'tag',f{2},'method',f{3},'opt',f{4},'n',size(X,2),'cpu',cpu,'time',el,'res',full(res),'low',max(max(model.lb-X,[],'all'),0),'warn',lastwarn); if ~isempty(info)&&isfield(info,'terminateReason'), R.term=info.terminateReason; R.rhat=info.rhatMax; R.fixed=numel(info.fixedRxns); R.thin=numel(info.thinFreeRxns); R.fb=info.fallback; R.dim=info.dimension; R.fixedR=model.rxns(info.fixedRxns); R.thinR=model.rxns(info.thinFreeRxns); end
  save(fullfile(A,'s',[n '__' f{2} '.mat']),'x','growth','-v7'); fprintf('RES %s\n',jsonencode(R));
 catch e, fprintf('RES %s\n',jsonencode(struct('model',n,'tag',f{2},'error',e.message))); end
end
function [X,info]=localrun(model,args)
[X,~,info]=randomSampling(model,args{:});
end
