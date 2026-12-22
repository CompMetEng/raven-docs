# A published reconstruction: *Hansenula polymorpha*

The published protocol builds `hanpo-GEM`, a genome-scale model of the methylotrophic yeast *Hansenula polymorpha* (also named *Ogataea polymorpha*), from two yeast models. The steps are those of [Reconstruct a model for a new organism](../guide/reconstruction.md), which runs them in both languages on a small network. The sections below hold what a complete model needs in addition: the input files, the origin of the biomass coefficients, the lipid reactions, the gap-filling with two templates and the reactions added by hand.

> Zorrilla F, Kerkhoven EJ (2022). *Reconstruction of Genome-Scale Metabolic Model for* Hansenula polymorpha *Using RAVEN.* In: *Yeast Metabolic Engineering: Methods and Protocols*, Methods in Molecular Biology vol. 2513, pp. 271–290. <https://doi.org/10.1007/978-1-0716-2399-2_16>

The protocol uses MATLAB and was written for RAVEN 2. The commands below differ in minor details from the published version, to match RAVEN 3. The build of this site does not run them, because several steps take hours. All scripts and data are in the [hanpo-GEM](https://github.com/SysBioChalmers/hanpo-GEM) repository, and [`code/reconstructionProtocol.m`](https://github.com/SysBioChalmers/hanpo-GEM/blob/main/code/reconstructionProtocol.m) holds the complete script, which repeats the reconstruction. The commands below leave out file locations, the parsing of the input files and a clean-up of the model before it is saved.

## Input files

| File | Organism | Used for | Source |
|---|---|---|---|
| Model (SBML) | *Saccharomyces cerevisiae* (ascomycete) | primary template | [yeast-GEM v8.3.0](https://github.com/SysBioChalmers/yeast-GEM/releases/tag/v8.3.0) |
| Model (SBML) | *Rhodotorula toruloides* (basidiomycete) | complementary template | [rhto-GEM v1.1.2](https://github.com/SysBioChalmers/rhto-GEM) |
| Protein FASTA | *S. cerevisiae* | BLAST | hanpo-GEM `data/genomes/sce.faa` |
| Protein FASTA | *R. toruloides* | BLAST | hanpo-GEM `data/genomes/rhto.faa` |
| Protein FASTA | *H. polymorpha* | BLAST | [JGI Hanpo2](https://genome.jgi.doe.gov/portal/Hanpo2/Hanpo2.home.html) |
| DNA FASTA | *H. polymorpha* | nucleotide ratios of DNA | NCBI `GCF_001664045.1_Hanpo2` |
| GenBank | *H. polymorpha* | nucleotide ratios of RNA | NCBI `GCF_001664045.1_Hanpo2` |

A clone of hanpo-GEM holds all files for *H. polymorpha*. A literature search adds the macromolecule fractions of the biomass, essential and non-essential genes, usable nutrients and growth rates. Values of related organisms can replace missing ones.

## Matching identifiers

Two sets of identifiers have to match before the search for homologous genes:

- The templates use the same identifiers for metabolites, reactions and compartments. yeast-GEM and rhto-GEM share them.
- The gene identifiers of each template model equal those of its protein FASTA file, for example `YML001W` for *S. cerevisiae*. Annotations in the header of a FASTA file are removed with `sed -i 's/ .*$//' sce.faa`, which keeps the text before the first space, such as `>YAL001C`.

yeast-GEM 8.3.0 also has the compartment at the end of each metabolite identifier. RAVEN stores the compartment in `model.metComps`, so the suffix is removed:

```matlab
modelSce = importModel('yeastGEM.xml');
modelSce.mets = regexprep(modelSce.mets, '\[[a-z]+\]$', '');
modelSce.id = 'sce';

modelRhto = importModel('rhto.xml', true);
modelRhto.id = 'rhto';
```

## Draft from homology

The proteome is compared with those of both templates in one call, and both templates contribute to the draft ([Reconstruction from homology](../guide/homology.md)).

```matlab
blast = getBlast('hanpo', 'hanpo.faa', {'sce', 'rhto'}, {'sce.faa', 'rhto.faa'});
model = getModelFromHomology({modelSce, modelRhto}, blast, 'hanpo', ...
    {'sce', 'rhto'}, 1, false, 10^-30, 150, 35);
model = contractModel(model);   % merge identical reactions with different grRules
```

The largest E-value is `1e-30`, which is the default. The shortest alignment is 150 residues (default 100), and the lowest identity is 35 % (default 40 %). In the [calibration study](../parameter-tuning/studies/homology-cutoff-calibration.md), an alignment length of 150 scored at most 0.003 lower than 100.

Exchange reactions have no gene, so those of the medium are copied by identifier. They are ammonium, CO₂, glycerol, H⁺, iron, O₂, phosphate, sulfate, water and biomass:

```matlab
mediumComps = {'r_1654', 'r_1672', 'r_1808', 'r_1832', 'r_1861', ...
               'r_1992', 'r_2005', 'r_2060', 'r_2100', 'r_2111'};
model = addRxnsGenesMets(model, modelSce, mediumComps);
```

## Origin of the biomass coefficients

*H. polymorpha* has poly-unsaturated fatty acids, as does *R. toruloides*, so the biomass pseudoreactions are copied from rhto-GEM. One pseudoreaction makes each macromolecule, and another one combines the macromolecules into biomass.

```matlab
biomassRxns = modelRhto.rxns(endsWith(modelRhto.rxnNames, 'pseudoreaction'));
model = addRxnsGenesMets(model, modelRhto, biomassRxns);
% exchange of unused lipid backbones and chains, and maintenance (needed by scaleLipids)
extraRxns = {'r_4062', 'r_4064', 'r_4046'};
model = addRxnsGenesMets(model, modelRhto, extraRxns);
model = setParam(model, 'ub', extraRxns, 1000);
model = setParam(model, 'lb', extraRxns, 0);
```

Each coefficient combines the total fraction of a macromolecule with the ratio of its constituents. A spreadsheet in `data/biomass/` of the repository holds the calculations.

| Component | Total fraction | Ratio of the constituents |
|---|---|---|
| DNA | scaled from yeast-GEM, 0.24 % for the smaller genome | nucleotide frequencies in the DNA FASTA file |
| RNA | 6 % of the biomass, as in yeast-GEM | nucleotide frequencies of the coding sequences in the GenBank file |
| Protein | measured protein content | amino-acid frequencies in the protein FASTA file |
| Carbohydrate | measured glucan, mannan, trehalose and glycogen | levels reported for *H. polymorpha* |
| Lipids | measured lipid classes and acyl chains | [Lipid reactions](#lipid-reactions) |

`sed` and `grep` count the bases in the DNA FASTA file:

```bash
sed 's/>.*$//' hanpo.fna > hanpo_modified.fa
for i in {A,T,G,C}; do
    echo -n "$i "; grep -oi $i hanpo_modified.fa | wc -l;
done
```

The frequencies, the pairing of A with T and of C with G, and the molecular weights give the amount of each deoxyribonucleotide per gram of biomass. The ribonucleotides follow from the coding sequences in the same way, and the amino acids from the protein FASTA file. `changeRxns` writes the coefficients of each pseudoreaction, here those of DNA:

```matlab
DNA.mets        = {'s_0584', 's_0589', 's_0615', 's_0649', 's_3720'};
DNA.stoichCoeffs = [-0.00189, -0.00174, -0.00174, -0.00189, 1];
model = changeRxns(model, 'r_4050', DNA, 1);
```

RNA (`r_4049`), protein (`r_4047`), carbohydrate (`r_4048`), the lipid backbones (`r_4063`) and the lipid chains (`r_4065`) are changed with the same call.

## Lipid reactions

The lipid reactions of the draft are replaced by reactions for the lipids that were measured. The SLIME formalism (Split Lipids Into Measurable Entities) accepts measurements of lipid classes, such as triacylglycerol, and of acyl chains, such as 16:0. Each lipid species is split into a backbone and its chains, and these are collected in the measured groups:

```text
phosphatidylcholine (1–16:0, 2–18:0) → phosphatidylcholine backbone
                                       + C16:0 chain + C18:0 chain
phosphatidylcholine backbone + triglyceride backbone + … → lipid backbone
C16:0 chain + C18:0 chain + C18:1 chain + …             → lipid chain
lipid backbone + lipid chain                            → lipid
```

The protocol uses two functions of the hanpo-GEM repository. `template` holds three files of `data/reconstruction/`: `lipidTemplates.txt`, `lipidTransport.txt` and `SLIMERtemplates.txt`. The script first removes the lipid reactions that these files replace. The files hold a subset of the possible combinations of acyl chains.

```matlab
model = addLipidReactions(template, model, modelSce);   % lipid and transport reactions
model = addSLIMEreactions(template, model, modelSce);   % SLIME split reactions
```

RAVEN 3 has the functions `slimer` and `setLipidComposition` for this conversion ([Pooled and SLIME lipid models](../guide/lipids.md)).

The measured classes and the measured chains do not agree with each other, so one of them is scaled. The protocol takes the classes as the more reliable measurement and scales the chains with `scaleLipids(model, 'tails')`. The scaling needs a model that grows, so it runs after the gap-filling. The lipid reactions change what the gap-filling adds, so they are curated before it.

## Gap-filling

The model has to make a small amount of biomass, and the uptake of glycerol is raised to keep the fluxes above the tolerance of the solver:

```matlab
model = setParam(model, 'obj', 'r_4041', 1);
model = setParam(model, 'lb', 'r_4041', 0.01);   % force biomass production
model = setParam(model, 'lb', 'r_1808', -10);    % allow glycerol uptake
```

Three groups of reactions are removed from the copies of the templates that supply the candidates. An exchange reaction could add a carbon source, a biomass pseudoreaction could replace the composition of *H. polymorpha*, and a reaction that both templates share would make the problem larger.

```matlab
modelSce2  = removeReactions(modelSce,  getExchangeRxns(modelSce, 'both'), true, true, true);
modelRhto2 = removeReactions(modelRhto, getExchangeRxns(modelRhto, 'both'), true, true, true);
pseudoRxns = @(m) m.rxns(endsWith(m.rxnNames, 'pseudoreaction'));
modelSce2  = removeReactions(modelSce2,  pseudoRxns(modelSce2),  true, true, true);
modelRhto2 = removeReactions(modelRhto2, pseudoRxns(modelRhto2), true, true, true);
modelSce2  = removeReactions(modelSce2, 'r_4264', true, true, true);   % succinate:NAD+ oxidoreductase
rxns       = intersect(modelSce2.rxns, modelRhto2.rxns);
modelRhto2 = removeReactions(modelRhto2, rxns);

[~, ~, addedRxns, model] = fillGaps(model, {modelSce2, modelRhto2}, false, true);
```

The third argument, `allowNetProduction`, is `false`, so each product is consumed or exported. The fourth argument, `useModelConstraints`, is `true`, so the added reactions have to support the forced biomass flux. The lipids are then scaled, and the bounds are set back:

```matlab
model = scaleLipids(model, 'tails');
model = setParam(model, 'lb', 'r_1808', -1);   % glycerol uptake of 1 mmol/gDW/h
model = setParam(model, 'lb', 'r_4041', 0);
model = deleteUnusedGenes(model);
```

[Gap-filling](../guide/gap-filling.md) compares the methods. `model.metNames(~canExchange(model, 'produce'))` lists the metabolites that the model cannot make, and a biomass component in this list shows where a gap is.

## Saving the model

hanpo-GEM has the function `newCommit` for saving. It is run from the folder `code/`, writes the model to `model/` and stops with an error on the branch `main`. It calls a function `git` that neither RAVEN nor hanpo-GEM contains. This call writes the same files without it:

```matlab
exportForGit(model, 'hanpo-GEM', '../model/', {'txt', 'xml', 'yml'}, false, false);
```

[Reading and writing models](../guide/io.md) describes the formats. The metadata, such as `taxonomy`, `givenName` and `email`, are fields of `model.annotation` that are set before the export ([YAML file format](../yaml-format.md#keys)).

## Manual curation

### Genes of the templates

The gap-filling adds reactions with the genes of the templates. These genes are replaced by the homologous genes of *H. polymorpha*. `find(contains(model.grRules, 'RHTO'))` finds the reactions with a gene of *R. toruloides*. For example, BLAST found `Hanpo2_15704` as the homolog of `RHTO_03911`, the gene of oleoyl-CoA desaturase (`y300009`):

```matlab
model = changeGrRules(model, 'y300009', 'Hanpo2_15704', true);
model = deleteUnusedGenes(model);
```

### Methanol metabolism

*H. polymorpha* grows on methanol, and the draft lacks part of the pathway, which has five reactions. Formate dehydrogenase, peroxisomal catalase and dihydroxyacetone kinase are in the draft, and methanol oxidase and dihydroxyacetone synthase are added:

```matlab
rxnsToAdd.rxns      = {'MOX', 'DAS'};
rxnsToAdd.equations = {'methanol[p] + oxygen[p] => formaldehyde[p] + hydrogen peroxide[p]', ...
                       'formaldehyde[p] + D-xylulose 5-phosphate[p] => glyceraldehyde 3-phosphate[p] + glycerone[p]'};
rxnsToAdd.rxnNames  = {'methanol oxidase', 'dihydroxyacetone synthase'};
rxnsToAdd.lb        = [0, 0];
rxnsToAdd.ub        = [1000, 1000];
rxnsToAdd.eccodes   = {'1.1.3.13', '2.2.1.3'};
rxnsToAdd.grRules   = {'Hanpo2_76277', 'Hanpo2_95557'};
rxnsToAdd.rxnNotes  = {'Methanol metabolism reaction added by manual curation', ...
                       'Methanol metabolism reaction added by manual curation'};
model = addRxns(model, rxnsToAdd, 3, '', true, true);
```

The pathway also needs the exchange of methanol, the diffusion of O₂ and H₂O into the peroxisome, and the transport of the intermediates between cytoplasm and peroxisome. The exchange of glucose is added with them:

```matlab
model = addRxnsGenesMets(model, modelSce, {'r_4494', 'r_4391', 'r_1714', 'r_1980', 'r_2098'});
% yeast-GEM only exports methanol, so make both methanol reactions reversible
model = setParam(model, 'rev', {'r_4494', 'r_4391'}, 1);
model = setParam(model, 'lb', {'r_4494', 'r_4391'}, -1000);
model = addTransport(model, 'c', 'p', {'D-xylulose 5-phosphate' 'methanol' ...
    'glycerone' 'glyceraldehyde 3-phosphate'}, true, false, 't_');
```

The last step closes the uptake of glycerol and glucose and tests growth on methanol:

```matlab
model = setParam(model, 'eq', {'r_1808', 'r_1714'}, 0);   % no glycerol, no glucose
model = setParam(model, 'lb', 'r_4494', -1);              % methanol uptake
sol = solveLP(model, 1);
printFluxes(model, sol.x);
```

The draft grows on methanol, as the organism does.

## See also

- [Reconstruct a model for a new organism](../guide/reconstruction.md): the same steps in both languages, with every example executed.
- [Biomass composition](../guide/biomass.md): reading and changing the composition of an existing model.
- [Pooled and SLIME lipid models](../guide/lipids.md): the conversion between the two formulations.
