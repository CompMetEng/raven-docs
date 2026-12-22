# Reconstruct a model for a new organism

A reconstruction starts with the protein sequences of an organism and ends with a model that grows on a defined medium and is saved in a repository. The nine steps below run once from start to end on a small network. Each step names what to check before the next one and links to the page that covers it in full.

The example transfers the central carbon metabolism of *Saccharomyces cerevisiae* to *Hansenula polymorpha*. It has 53 reactions and runs in seconds. The result shows the method and is not a model of *H. polymorpha*. [From the example to a complete model](#from-the-example-to-a-complete-model) lists what a complete reconstruction adds.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `getBlast` | `run_blast` | find homologous proteins in two proteomes |
| `getModelFromHomology` | `get_model_from_homology` | transfer the reactions of a template model |
| `addRxnsGenesMets` | `add_reactions_from_model` | copy chosen reactions from another model |
| `gapFillMILP` | `fill_gaps_milp` | find the fewest reactions that allow growth |
| `haveFlux` | `find_blocked_reactions` {bdg-link-secondary}`cobrapy <https://cobrapy.readthedocs.io/en/latest/autoapi/cobra/index.html>` | reactions that can (MATLAB) or cannot (Python) carry flux |
| `canExchange` | `gap_report` | metabolites that the model makes from nothing |
| `exportForGit` | `export_for_git` | save the model for a repository |

## Setup

A reconstruction needs these files and data:

| Input | Used in | In the example |
|---|---|---|
| Protein sequences of the organism (FASTA) | step 1 | [`hanpo.faa`](../data/hanpo.faa), 5177 proteins |
| Curated model of a related organism, the template (SBML or RAVEN YAML) | step 2 | [`smallYeast.yml`](../data/smallYeast.yml) |
| Protein sequences of the template organism (FASTA) | step 1 | [`sce-template.faa`](../data/sce-template.faa), the 61 proteins of the template |
| Composition of the biomass: protein, RNA, DNA, lipids and carbohydrates | step 3 | the composition of the template |
| Growth medium | step 4 | glucose and oxygen |
| Measured growth rates, uptake rates and excretion rates | steps 5 and 8 | none; step 5 uses an assumed growth rate |

The gene identifiers in the FASTA file of the template must equal those in the template model. Several templates can be combined when they use the same identifiers for metabolites, reactions and compartments.

[Reconstruction from KEGG](kegg.md) replaces steps 1 and 2 when no curated model of a related organism exists. The draft from KEGG has one compartment, and its gene rules do not distinguish the subunits of a complex from isozymes.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
template = readYAMLmodel('smallYeast.yml');
template.id = 'sce';
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra
from raven_toolbox.io import read_yaml_model

cobra.Configuration().processes = 1

template = read_yaml_model("smallYeast.yml")
template.id = "sce"
```
:::
::::

## 1. Find homologous proteins

BLAST compares each protein of the organism with each protein of the template, in both directions. The names `hanpo` and `sce` identify the two organisms, and `sce` is also the identifier of the template model.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
hits = getBlast('hanpo', 'hanpo.faa', {'sce'}, {'sce-template.faa'});
nHits = arrayfun(@(h) numel(h.fromGenes), hits);
fprintf('%d and %d hits\n', nHits);
```

```text
BLASTing "sce" against "hanpo"..
BLASTing "hanpo" against "sce"..
159 and 178 hits
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.homology import run_blast

hits = run_blast("hanpo", "hanpo.faa", ["sce"], ["sce-template.faa"])
n_hits = hits.groupby("from_id").size()
print(f"{n_hits['sce']} and {n_hits['hanpo']} hits")
```

```text
159 and 178 hits
```
:::
::::

**Check:** both directions have hits. [Reconstruction from homology](homology.md) explains the two directions and the faster search with DIAMOND.

## 2. Transfer the reactions

A reaction of the template is copied to the draft when at least one of its genes has a homologous gene in the organism.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = getModelFromHomology({template}, hits, 'hanpo');
fprintf('%d of %d reactions\n', numel(model.rxns), numel(template.rxns));

missing = setdiff(template.rxns, model.rxns);
rules = template.grRules(getIndexes(template, missing, 'rxns'));
hasGene = ~cellfun(@isempty, rules);
fprintf('missing, with a gene: %s\n', strjoin(missing(hasGene), ', '));
```

```text
Standardizing grRules of template model with ID "sce" ... done
37 of 53 reactions
missing, with a gene: FRDS2, GPP
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.homology import get_model_from_homology

model = get_model_from_homology([template], hits, "hanpo").model
print(f"{len(model.reactions)} of {len(template.reactions)} reactions")

missing = [r for r in template.reactions if r.id not in model.reactions]
with_gene = sorted(r.id for r in missing if r.genes)
print("missing, with a gene:", ", ".join(with_gene))
```

```text
37 of 53 reactions
missing, with a gene: FRDS2, GPP
```
:::
::::

**Check:** each missing reaction has a reason. Two of the 16 missing reactions have genes without an accepted hit, and step 6 returns to them. The other 14 have no gene in the template, so homology cannot find them.

## 3. Add the biomass and exchange reactions

The biomass reaction and the exchange reactions have no gene. They are copied from the template by name. In MATLAB, `addRxnsGenesMets` also lists every metabolite, which the output on this page shortens to `...`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exchanges = getExchangeRxns(template, 'both');
model = addRxnsGenesMets(model, template, [exchanges; {'GROWTH'}]);
fprintf('%d reactions in the draft\n', numel(model.rxns));
```

```text
...
Number of reactions added to the model:
9
46 reactions in the draft
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.manipulation import add_reactions_from_model

exchanges = [r.id for r in template.boundary]
added = add_reactions_from_model(model, template, exchanges + ["GROWTH"])
print(f"{len(added)} reactions added")
print(f"{len(model.reactions)} reactions in the draft")
```

```text
9 reactions added
46 reactions in the draft
```
:::
::::

The example keeps the biomass composition of the template. For a real organism the composition is replaced by measurements ([Biomass composition](biomass.md)), and [the protocol for *H. polymorpha*](../protocol/biomass.md#origin-of-the-coefficients) shows how each coefficient follows from a measurement or from the genome.

**Check:** the components of the biomass sum to about 1 g/gDW. `smallYeast` has no formula for its biomass, so the example leaves this check out.

## 4. Set the medium and the objective

The medium is glucose, with an uptake of at most 1 mmol/gDW/h, and unlimited oxygen.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = setParam(model, 'ub', {'glcIN', 'o2IN'}, [1 1000]);
model = setParam(model, 'obj', 'biomassOUT', 1);
sol = solveLP(model);
fprintf('growth rate: %.4f h-1\n', abs(sol.f));
```

```text
growth rate: 0.0000 h-1
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
model.reactions.get_by_id("glcIN").upper_bound = 1
model.reactions.get_by_id("o2IN").upper_bound = 1000
model.objective = "biomassOUT"
print(f"growth rate: {abs(model.slim_optimize()):.4f} h-1")
```

```text
growth rate: 0.0000 h-1
```
:::
::::

**Check:** the open uptake reactions are those of the medium and no others. A draft that does not grow yet is expected. [Growth media and conditions](media.md) covers larger media and models in which uptake is a negative flux.

## 5. Fill the gaps

`gapFillMILP` (Python `fill_gaps_milp`) finds the smallest set of template reactions with which the model grows at a chosen rate. The candidates are the template reactions that the draft lacks. The chosen reactions are then copied with a note and with confidence score 1, which marks a reaction that is in the model because the simulation needs it.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
candidates = removeReactions(template, model.rxns);
added = gapFillMILP(model, candidates, 'minGrowth', 0.1, 'verbose', false);
fprintf('added: %s\n', strjoin(sort(added), ', '));

model = addRxnsGenesMets(model, template, added, ...
    'rxnNote', 'Added by gap-filling', 'confidence', 1);
sol = solveLP(model);
fprintf('growth rate: %.4f h-1\n', sol.f);
```

```text
...
added: CO2TRANS, FADHX, NADHX, ShuttleX
...
growth rate: 0.1222 h-1
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.gapfilling import fill_gaps_milp

candidates = template.copy()
present = [r for r in candidates.reactions if r.id in model.reactions]
candidates.remove_reactions(present)
result = fill_gaps_milp(model, candidates, min_growth=0.1, verbose=False)
added = result.added_reactions
print("added:", ", ".join(sorted(added)))

add_reactions_from_model(model, template, added,
                         note="Added by gap-filling", confidence=1)
print(f"growth rate: {model.slim_optimize():.4f} h-1")
```

```text
added: CO2TRANS, FADHX, NADHX, ShuttleX
growth rate: 0.1222 h-1
```
:::
::::

The four reactions are the transport of CO₂ out of the mitochondrion, two reactions of respiration and the transfer of NADH into the mitochondrion.

The chosen growth rate decides what is added. `minGrowth` (Python `min_growth`) is 0.1 h-1 here, in place of a measured growth rate. The default is 10 % of the highest possible growth rate, 0.0122 h-1 in this example. With the default, three reactions are sufficient, and three different sets of three reactions reach that rate. Two of these sets have no reaction that uses NADH for respiration, so the model grows at about 0.03 h-1 and excretes 80 % of the carbon as ethanol, CO₂ and glycerol. For an organism that respires glucose, that model is wrong although the gap-filling succeeded.

**Check:** each added reaction has a reason other than growth in the model, for example a measurement or a publication. [Gap-filling](gap-filling.md) compares the methods.

## 6. Reconsider the missing reactions

Step 2 left out `GPP`, glycerol-3-phosphate phosphatase, whose genes had no accepted hit. A second transfer with a lower limit on the sequence identity, 35 % in place of 40 %, shows whether a weaker hit exists.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
loose = getModelFromHomology({template}, hits, 'hanpo', 'minIde', 35);
extra = setdiff(loose.rxns, model.rxns);
rule = loose.grRules(getIndexes(loose, extra, 'rxns'));
fprintf('%s: %s\n', extra{1}, rule{1});

model = addRxnsGenesMets(model, loose, extra, 'addGene', true, ...
    'rxnNote', 'Homology at 36 % identity', 'confidence', 2);
```

```text
...
GPP: Hanpo2_91928
...
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
loose = get_model_from_homology([template], hits, "hanpo",
                                min_identity=35).model
extra = [r.id for r in loose.reactions if r.id not in model.reactions]
for rxn_id in extra:
    print(f"{rxn_id}: {loose.reactions.get_by_id(rxn_id).gene_reaction_rule}")

new = add_reactions_from_model(model, loose, extra, genes=True,
                               note="Homology at 36 % identity", confidence=2)
```

```text
GPP: Hanpo2_91928
```
:::
::::

`Hanpo2_91928` is 36 % identical to the template gene `YER062C` over 240 residues. The example accepts it, and the model can now make glycerol. In a real reconstruction this decision needs further evidence, such as the measured excretion of glycerol. `FRDS2` stays out, because its hits have at most 28 % identity.

**Check:** the gene rules hold genes of the new organism only. Genes of the template enter with reactions that are copied together with their genes.

## 7. Check the model

A model that grows can still contain errors. The two checks below look for reactions that cannot carry flux and for metabolites that the model makes when every uptake is closed.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
fprintf('blocked: %s\n', strjoin(model.rxns(~haveFlux(model)), ', '));

closed = setParam(model, 'eq', getExchangeRxns(model, 'both'), 0);
fprintf('metabolites from nothing: %d\n', sum(canExchange(closed, 'produce')));
```

```text
blocked: ethIN
metabolites from nothing: 0
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import find_blocked_reactions
from raven_toolbox.gapfilling import gap_report

print("blocked:", ", ".join(find_blocked_reactions(model)))
from_nothing = gap_report(model).can_produce_without_input
print("metabolites from nothing:", len(from_nothing))
```

```text
blocked: ethIN
metabolites from nothing: 0
```
:::
::::

`ethIN` is the uptake of ethanol, which the medium keeps closed.

**Check:** no metabolite is made from nothing, and each blocked reaction is explained. [Quality control](quality-control.md) adds the mass balance and the structure of the model, and [Metabolic tasks](tasks.md) tests functions that the organism is known to have.

## 8. Compare with measurements

The model is compared with cultures that were not used to build it. The uptake rate of the carbon source is set to the measured value, and the predicted growth rate and excretion rates are compared with the measured ones. The example has no measurements. [Comparing a model with measured conditions](experiments.md) runs this comparison for several conditions at once.

**Check:** a large difference leads back to an earlier step. The places to look first are the biomass composition and the maintenance energy (step 3), the medium (step 4) and the added reactions (step 5).

## 9. Save the model

The export writes the model in the folder layout of a Git repository, in which each later change is recorded.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model.id = 'hanpo-example';
model.name = 'Central carbon metabolism, transferred from smallYeast';
exportForGit(model, 'prefix', 'hanpo-example', 'path', 'hanpo-repo', ...
    'formats', {'yml'});

saved = readYAMLmodel('hanpo-repo/model/yml/hanpo-example.yml');
fprintf('%d reactions, %d genes\n', numel(saved.rxns), numel(saved.genes));
```

```text
51 reactions, 55 genes
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import export_for_git

model.id = "hanpo-example"
model.name = "Central carbon metabolism, transferred from smallYeast"
folder = export_for_git(model, "hanpo-repo", prefix="hanpo-example",
                        formats=("yml",))

saved = read_yaml_model(folder / "yml" / "hanpo-example.yml")
print(f"{len(saved.reactions)} reactions, {len(saved.genes)} genes")
```

```text
51 reactions, 55 genes
```
:::
::::

**Check:** the saved file loads and has the same numbers of reactions and genes. [Reading and writing models](io.md) describes the formats, and [Table-driven curation](curation.md) keeps later changes as tables that can be reviewed.

## From the example to a complete model

The order of the steps stays the same for a genome-scale model. The work increases in these parts:

| Part | Example | Complete model | Page |
|---|---|---|---|
| Template | 53 reactions | one or more genome-scale models, the closest organism first | [Reconstruction from homology](homology.md) |
| Biomass | copied | measured or calculated for the organism, with the cost of maintenance | [Biomass composition](biomass.md) |
| Lipids | not in the model | the lipid classes and acyl chains of the organism | [Pooled and SLIME lipid models](lipids.md) |
| Reactions that the template lacks | none | added by hand from the literature, such as methanol metabolism in *H. polymorpha* | [Table-driven curation](curation.md) |
| Gap-filling | 7 candidates | all reactions of the templates that the draft lacks, for which Gurobi is faster than GLPK | [Solvers and configuration](solvers.md) |
| Annotation | none | database identifiers for metabolites, reactions and genes | [Annotation](annotation.md) |

Curation takes the longest. [Thiele and Palsson (2010)](https://doi.org/10.1038/nprot.2009.203) describe a reconstruction in 96 steps, without RAVEN, and estimate days to a week for the draft and months to a year for its refinement.

### A published case

The [reconstruction protocol for *H. polymorpha*](../protocol/index.md) follows a published reconstruction from two yeast templates to a genome-scale draft that grows on methanol. It uses MATLAB, and its commands are not run when this site is built. These pages hold what the example leaves out:

- [Materials and installation](../protocol/materials.md): the input files and where they come from.
- [Biomass composition](../protocol/biomass.md): the origin of the coefficients.
- [Curation of lipid reactions](../protocol/lipid-curation.md): lipid classes and acyl chains.
- [Manual curation](../protocol/manual-curation.md): replacing template genes and adding methanol metabolism.

:::{admonition} Troubleshooting
:class: warning

- The step from homology stops with an error, or the draft has few reactions. The gene identifiers of the FASTA file and of the template model differ, or the identifier of the template model is not the one given to the search ([Reconstruction from homology](homology.md)).
- Gap-filling finds no solution. The medium lacks a nutrient, or no candidate can supply a component of the biomass. When the template grows on the same medium with the same biomass reaction, the medium is sufficient.
- Gap-filling adds an uptake reaction. The candidates contain exchange reactions that the draft lacks. Remove them from the candidates, because an added uptake changes the medium.
- The model has template genes. A reaction was copied with its genes from the template. Replace the genes by those of the organism, or remove them ([Editing an existing model](editing.md)).
:::

## See also

- [What is a genome-scale model?](genome-scale-models.md): the parts of a model and a first growth rate.
- [Context-specific models with ftINIT](init.md): a model of one tissue or cell line, made from an existing model.
- [Comparing models](comparing.md): the differences between a draft and its template.
