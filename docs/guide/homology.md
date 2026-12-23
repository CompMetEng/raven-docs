# Reconstruction from homology

Homology-based reconstruction builds a draft model for an organism without one, with a curated model of a related organism as the source of reactions. Genes of the new organism are matched to genes of the template by sequence similarity, and a template reaction is copied when its genes have an accepted match.

The reconstruction has two steps. A sequence search produces a table of hits, and a transfer step selects the hits that are sufficient to support a reaction. The cut-offs of the transfer step determine the size and the reliability of the draft.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `getBlast` | `run_blast` | bidirectional BLASTP between two proteomes |
| `getDiamond` | `run_diamond` | the same search with DIAMOND, which is faster and less sensitive |
| `getModelFromHomology` | `get_model_from_homology` | transfer reactions on the basis of the hits |
| `makeFakeBlastStructure` | `make_ortholog_hits` | supply orthologs that are available already |

## Setup

The setup uses two proteomes and a template model. The template is `smallYeast.yml` with 53 reactions and 61 genes, and `sce-template.faa` holds the sequences of these 61 *S. cerevisiae* genes. The organism to reconstruct is *Hansenula polymorpha*, whose proteome of 5177 proteins is in `hanpo.faa`. The three files are in [`docs/data/`](../data/README.md): [`smallYeast.yml`](../data/smallYeast.yml), [`sce-template.faa`](../data/sce-template.faa) and [`hanpo.faa`](../data/hanpo.faa).

The identifier of the template model must match the identifier used for the BLAST. The transfer step uses this identifier to find the template model of each hit.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
template = readYAMLmodel('smallYeast.yml');
template.id = 'sce';
fprintf('template: %d rxns, %d genes\n', numel(template.rxns), numel(template.genes));
```

```text
template: 53 rxns, 61 genes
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
print(f"template: {len(template.reactions)} rxns, {len(template.genes)} genes")
```

```text
template: 53 rxns, 61 genes
```
:::
::::

## BLAST in both directions

Both toolboxes run BLASTP twice: the proteome of the new organism against the proteome of the template, and the proteome of the template against the proteome of the new organism.

The second direction makes orthology testable. A search in one direction gives for each new gene the template gene that it resembles most, and the most similar sequence is not always the corresponding gene. A gene duplicated in the template, or a conserved domain shared across a family, attracts hits from genes with a different function. By default, a pair of genes is accepted when the hits in both directions pass the cut-offs. The pair need not be the best hit of each gene. `strictness` 3 requires that each gene is the best hit of the other, which is stronger evidence of orthology ([Hit cut-offs](#hit-cut-offs)).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
blastStructure = getBlast('hanpo', 'hanpo.faa', {'sce'}, {'sce-template.faa'});
for i = 1:numel(blastStructure)
    fprintf('%s -> %s: %d hits\n', blastStructure(i).fromId, ...
        blastStructure(i).toId, numel(blastStructure(i).fromGenes));
end
```

```text
BLASTing "sce" against "hanpo"..
BLASTing "hanpo" against "sce"..
sce -> hanpo: 159 hits
hanpo -> sce: 178 hits
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.homology import run_blast

hits = run_blast("hanpo", "hanpo.faa", ["sce"], ["sce-template.faa"])
print(f"{len(hits)} hits total")
print(hits.groupby(["from_id", "to_id"]).size().to_string())
```

```text
337 hits total
from_id  to_id
hanpo    sce      178
sce      hanpo    159
```
:::
::::

The two directions return different counts because they answer different questions, and neither count is a count of genes, as each line of BLAST output is one alignment. The 159 alignments from the template to *H. polymorpha* come from 60 of the 61 template genes, and the 178 alignments in the other direction come from 106 *H. polymorpha* genes. Neither number is the number of orthologs. The next step determines that from the pairs that occur in both directions.

The result has a different shape in the two toolboxes. RAVEN returns a struct array with one entry per direction. Each entry has `fromId`, `toId`, `fromGenes`, `toGenes` and per-hit vectors `evalue`, `aligLen` and `identity`. raven-toolbox returns one `pandas` DataFrame with the columns `from_id` and `to_id`, which holds both directions and can be filtered with DataFrame operations before it is passed on.

Both call the same BLAST+ executables with the same parameters, so the hit counts agree. [Download data and binaries](../installation/data-and-binaries.md) describes where the executables come from.

In Python, `run_blast` and `run_diamond` use every CPU that the process can run on unless `threads` is given. In MATLAB, `getBlast` and `getDiamond` use the cores assigned to MATLAB (`feature('numcores')`), and only `runSuppOrth` has a `threads` option.

`getDiamond` (Python `run_diamond`) searches with DIAMOND, which is faster than BLASTP on complete proteomes and finds fewer weak hits. With the same cut-offs, the gene pairs from the two programs agreed equally well with the reference annotation ([Homology cut-off calibration](../parameter-tuning/studies/homology-cutoff-calibration.md)). Both keep up to 500 hits per protein.

`makeFakeBlastStructure` (Python `make_ortholog_hits`) puts orthology assignments from another source (OrthoFinder, OMA or a published table) into the structure that the transfer step expects, and no search is run.

## From hits to a draft

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
draft = getModelFromHomology({template}, blastStructure, 'hanpo');
fprintf('draft: %d rxns, %d mets, %d genes\n', ...
    numel(draft.rxns), numel(draft.mets), numel(draft.genes));
```

```text
Standardizing grRules of template model with ID "sce" ... done
draft: 37 rxns, 49 mets, 54 genes
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.reconstruction.homology import get_model_from_homology

result = get_model_from_homology([template], hits, "hanpo")
draft = result.model
print(f"draft: {len(draft.reactions)} rxns, {len(draft.metabolites)} mets, "
      f"{len(draft.genes)} genes")
```

```text
draft: 37 rxns, 49 mets, 54 genes
```
:::
::::

The transfer works reaction by reaction. Each template gene is replaced by its accepted counterpart in the new organism. A reaction is left out when none of its genes has a counterpart, and a reaction with isozymes keeps the isozymes that have one. For a complex with a missing subunit, `complexPolicy` (Python `complex_policy`) sets the result:

| Policy | `a and b`, where `na` is the counterpart of `a` and `b` has none |
|---|---|
| `flag` (default) | `na and OLD_<model>_b` |
| `keep` | `na` |
| `drop` | the complex is removed, and the reaction too when no other complex remains |

A search of the draft for `OLD_` finds the complexes to check.

Several templates are used in the order of the call, or in that of `preferredOrder` (Python `preferred_order`). A template gene that maps to a new gene which an earlier template already maps has its mappings removed and counts as a missing subunit, so the policy applies to it. The value `'all'` combines all templates without an order. An example of the policy: the rule `(a and b) or x` with `a` taken gives `(OLD_<model>_a and nb) or nx` under `flag`, `nb or nx` under `keep` and `nx` under `drop`. The metabolites that a transferred reaction needs are transferred with it.

In MATLAB, the line `Standardizing grRules` shows that the rules of the template are rewritten in a canonical form before the substitution, so one rule written in two ways is handled identically.

In Python, `get_model_from_homology` returns a `HomologyResult`, which holds more than the model:

- `.model` is the draft.
- `.gene_map` maps, per template model, each template gene to the new genes that replace it (`{model_id: {template_gene: [new_gene, ...]}}`). It traces a reaction back to the evidence that placed it in the draft.
- `.candidates` is filled when `review_identity=` is given. `review_identity` is a second, lower identity cut-off, for example 25. The table lists the reactions that transfer at this identity and not at `min_identity`.

In MATLAB, `getModelFromHomology` returns the draft and its hit genes as two separate outputs.

Of the 16 template reactions that the draft lacks, 14 have no gene in the template, and two have a gene without an accepted counterpart. Reactions without a gene, such as exchange, spontaneous and biomass reactions and some transport reactions, are left out unless `keepGeneFree` (Python `keep_gene_free`) is true. A reaction that is left out because no hit passed the cut-offs looks the same as a reaction that the organism lacks.

## Hit cut-offs

Three cut-offs select the accepted hits, and tightening any of them reduces the size of the draft. The values below come from the [Homology cut-off calibration](../parameter-tuning/studies/homology-cutoff-calibration.md), which compared drafts with curated models of bacteria and eukaryotes. The recommended settings depend on the template:

| Template | `strictness` | `minIde` / `min_identity` | `minLen` / `min_align_len` | `maxE` / `max_evalue` |
|---|---|---|---|---|
| Close relative | 1 (default) | 40 (default) | 100 (default) | 1e-30 (default) |
| Distant bacterium (median identity of the best hits of 42 % or less) | 3 | 25 | 50 | 1e-10 |
| Distant eukaryote | 1 (default) | 40 (default) | 100 (default) | 1e-30 (default) |

In 84 pairs of organisms with a distant template, nine of the ten organisms bacteria, the settings for a distant bacterium raised the reactions found from 14 to 26 % of the curated model, and the reactions right fell from 51 to 50 % of the draft. For distant eukaryotes, no setting was clearly better than the defaults, and a draft held 7 % of the curated reactions on average. For such a template, compare the draft with one [from KEGG](kegg.md). No pair of the calibration had a median identity between 42 and 67 %, so the best setting for such a template is not known.

`minIde` / `min_identity` (`40`) is the minimum percentage of identical residues across the alignment. It is the cut-off with the largest effect. With a distant template, most homologues have an identity below 40 %.

`minLen` / `min_align_len` (`100`) is the minimum aligned length in residues. It rejects hits that share only a short conserved domain. Lengths of 50 and 100 gave the same score, and 200 a lower one.

`maxE` / `max_evalue` (`1e-30`) is the maximum BLAST E-value. It removes 1 to 2 % of the pairs that pass the other two cut-offs, mainly short proteins.

A fourth parameter, `strictness`, sets how the two BLAST directions are combined. Level 2 is the loosest and accepts a hit in one direction. Level 1, the default, requires a hit that passes the cut-offs in both directions. Level 3 is the strictest. It keeps only the hits with the highest bitscore of each gene in each direction, all of them when several tie, and then requires both directions. The bitscore separates strong hits that all have an E-value of 0, as 97 of the 337 hits in the example do.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
strict = getModelFromHomology({template}, blastStructure, 'hanpo', ...
    'maxE', 1e-100, 'minLen', 250);
fprintf('strict draft: %d rxns, %d genes\n', numel(strict.rxns), numel(strict.genes));
```

```text
Standardizing grRules of template model with ID "sce" ... done
strict draft: 32 rxns, 46 genes
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
strict = get_model_from_homology([template], hits, "hanpo",
                                 max_evalue=1e-100, min_align_len=250).model
print(f"strict draft: {len(strict.reactions)} rxns, {len(strict.genes)} genes")
```

```text
strict draft: 32 rxns, 46 genes
```
:::
::::

The two stricter thresholds remove five reactions and eight genes. The defaults favour few wrong reactions over few missing ones, because gap-filling can add a missing reaction and a wrong reaction is hard to notice. Looser cut-offs suit a draft in which every reaction is checked by hand.

:::{admonition} Reproducing a RAVEN 2 reconstruction
:class: note

The default of `minLen` was 200 in RAVEN 2 and is 100 in RAVEN 3. At `strictness` 3 the best hit was chosen by E-value and is now chosen by bitscore ([Migrating from RAVEN 2](../raven3-migration.md)).
:::

## Contents of a draft

The result of this step has reactions, metabolites and genes. The biomass and exchange reactions of the template have no gene, so they are missing unless `keepGeneFree` (Python `keep_gene_free`) is true. A transferred reaction does not necessarily carry flux.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exchangeRxns = getExchangeRxns(draft);
fprintf('objective set: %d\n', any(draft.c ~= 0));
fprintf('exchange reactions: %d\n', numel(exchangeRxns));
fprintf('reactions that can carry flux: %d of %d\n', ...
    sum(haveFlux(draft)), numel(draft.rxns));
```

```text
objective set: 0
exchange reactions: 0
reactions that can carry flux: 0 of 37
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import find_blocked_reactions

blocked = find_blocked_reactions(draft)
print(f"objective set: {str(draft.objective.expression) != '0'}")
print(f"exchange reactions: {len(draft.boundary)}")
print(f"reactions that can carry flux: {len(draft.reactions) - len(blocked)} "
      f"of {len(draft.reactions)}")
```

```text
objective set: False
exchange reactions: 0
reactions that can carry flux: 0 of 37
```
:::
::::

None of the 37 reactions carries flux. This does not indicate a defect of the draft. Without exchange reactions nothing enters or leaves the model, and the draft has no internal cycle, so no flux is possible. The number says nothing about the quality of the reconstruction, and it becomes informative after a medium is defined.

A homology draft is a set of claims about the reactions of the organism. Three steps turn it into a model: a medium ([Growth media and conditions](media.md)), gap-filling to fill the gaps that prevent biomass production ([Gap-filling](gap-filling.md)), and a check against the known behaviour of the organism ([Metabolic tasks](tasks.md)). [Reconstruct a model for a new organism](reconstruction.md) takes this draft through these steps, and [A published reconstruction](../protocol/index.md) follows them for *H. polymorpha* at full scale.

:::{admonition} Troubleshooting
:class: warning

- The identifiers do not match. The FASTA headers must contain the gene identifiers of the template model, and the template id must equal the id given to the search. `getModelFromHomology` (Python `get_model_from_homology`) stops with an error when the template id differs, and when fewer than 5 % of the genes of a template are in its hits. [Protein sequences and gene identifiers](protein-sequences.md) shows how the identifiers are changed.
- UniProt headers are not accepted as gene ids. Gene ids that contain whitespace, parentheses, `|` or `&` cannot be written into a gene rule, and `getModelFromHomology` (Python `get_model_from_homology`) stops with an error. Reduce a header such as `sp|P33284|HXK_KLULA` to the accession before the search.
- One template has the bias of one organism. Every reaction of the draft comes from the template, so the draft cannot have anything that the template lacks. Several templates, with the closest organism first, spread the risk.
- Absence is read as evidence. A missing reaction means that no acceptable hit was found, and it does not show that the organism lacks the capability. Sequencing gaps, divergent sequences and short proteins look the same.
- Complete proteomes take longer. The example finishes in seconds because the template proteome has 61 sequences. Two complete yeast proteomes took 140 to 152 s with BLASTP and 11 to 12 s with DIAMOND on 4 threads.
:::

## See also

- [Reconstruct a model for a new organism](reconstruction.md): all steps from protein sequences to a model that grows.
- [Gap-filling](gap-filling.md): the next step, which determines what the draft lacks.
- [Context-specific models](init.md): reducing a model by evidence, where homology builds a model up.
- [Comparing models](comparing.md): comparing a draft with a curated model of the same organism.
