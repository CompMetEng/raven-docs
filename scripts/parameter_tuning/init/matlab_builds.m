% The seed is read from the environment variable FTSEED, which ftINIT.m and optimizeProb.m use in a copy of RAVEN
% in place of the fixed seeds 1234 and 1. BMODEL selects the setting and BLINE the cell line.
hg=getenv('HUMANGEM_ROOT'); addpath(genpath(fullfile(hg,'code'))); evalc('setRavenSolver(''gurobi'')'); d=getenv('WORK');
load(fullfile(d,'prepData.mat'),'prep'); x=readtable(fullfile(hg,'data','datasets','Hart2015_RNAseq.txt'),'FileType','text','Delimiter','\t'); L=x.Properties.VariableNames(2:end); k=str2double(getenv('BLINE')); arm=getenv('BMODEL');
s=struct('genes',{x.gene},'tissues',{L},'levels',table2array(x(:,2:end))); if strcmp(arm,'tpm1'), s.threshold=1; end
o={}; steps=getHumanGEMINITSteps('1+1');
if strcmp(arm,'resolve'), o={'resolveTies',true}; elseif strcmp(arm,'prove'), o={'resolveTies',true,'proveAbsGap',1}; for i=1:numel(steps), steps{i}.MILPParams{1}.TimeLimit=900; end; end
seeds={'1','7','1234'}; if strcmp(arm,'tpm1'), seeds=seeds(1); end
for q=1:numel(seeds)
 setenv('FTSEED',seeds{q}); t=tic;
 try
  log=evalc('m=ftINIT(prep,L{k},[],[],s,{},steps,true,true,o{:});');
  r=struct('study','matlab','arm',arm,'line',L{k},'seed',str2double(seeds{q}),'build_s',round(toc(t)),'n_rxns',numel(m.rxns),'rxns',{m.rxns(:)'},'gr',{m.grRules(:)'},'tl',numel(strfind(log,'time limit')),'warn',numel(strfind(log,'Warning')));
  fprintf('RES %s\n',jsonencode(r));
 catch e
  fprintf('RES %s\n',jsonencode(struct('study','matlab','arm',arm,'line',L{k},'seed',str2double(seeds{q}),'error',e.message)));
 end
end
