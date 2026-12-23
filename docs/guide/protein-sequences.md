<!-- run-examples: skip-file -->

# Protein sequences and gene identifiers

A reconstruction starts from a FASTA file with the protein sequences of an organism, and the headers in this file become the gene identifiers of the model. For a template organism, the headers must equal the gene identifiers in the template model. The functions below download the sequences from NCBI and bring the identifiers into one form.

The weekly check of the examples does not run this page, because it needs files from NCBI. The outputs come from a run in December 2026 with the development versions of RAVEN and raven-toolbox.

## Functions

| MATLAB | Python | Purpose |
|---|---|---|
| `downloadGenomeData` | `download_genome_data` | download the protein sequences and the annotation of a genome |
| `getGeneData` | `get_gene_data` | make a table of the gene and protein identifiers |
| `processProteinFastaFile` | `process_protein_fasta_file` | replace the headers of a FASTA file |
| `renameModelGenes` | `rename_model_genes` | replace the gene identifiers of a model |

## Setup

The example prepares *Saccharomyces cerevisiae* as a template organism, with yeast-GEM as the template model. The genome is identified by its assembly accession, which the [NCBI genome pages](https://www.ncbi.nlm.nih.gov/datasets/genome/) list for each organism. `GCF_` marks an assembly of RefSeq and `GCA_` one of GenBank.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
template = readYAMLmodel('yeast-GEM.yml');
accession = 'GCF_000146045.2';
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.io import read_yaml_model

template = read_yaml_model("yeast-GEM.yml")
accession = "GCF_000146045.2"
```
:::
::::

## Downloading a genome

`downloadGenomeData` (Python `download_genome_data`) saves two files in the current folder: the annotation in GFF3 format and the protein sequences in FASTA format. Files that are already there are not downloaded again.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[gffFile, faaFile] = downloadGenomeData(accession, 'verbose', false);
headers = regexp(fileread(faaFile), '(?<=>)\S+', 'match');
fprintf('%d proteins, the first is %s\n', numel(headers), headers{1});
fprintf('%d of %d model genes found\n', ...
    sum(ismember(template.genes, headers)), numel(template.genes));
```

```text
6021 proteins, the first is NP_001018029.1
0 of 1143 model genes found
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import re

from raven_toolbox.curation import download_genome_data

gff_file, faa_file = download_genome_data(accession, verbose=False)
headers = re.findall(r"^>(\S+)", faa_file.read_text(), re.MULTILINE)
print(f"{len(headers)} proteins, the first is {headers[0]}")
found = sum(gene.id in headers for gene in template.genes)
print(f"{found} of {len(template.genes)} model genes found")
```

```text
6021 proteins, the first is NP_001018029.1
0 of 1143 model genes found
```
:::
::::

The headers are protein accessions of NCBI, and the model uses locus tags such as `YAL054C`. With this file, the reconstruction from homology stops with an error, because the hits contain no gene of the template model.

## Table of identifiers

`getGeneData` (Python `get_gene_data`) reads the annotation and gives one row per gene and protein. The columns are `locus_tag`, `old_locus_tag`, `GeneID`, `gene_name`, `GenBank_protein` and `UniProt`. A value that the annotation lacks is empty.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
geneTable = getGeneData(gffFile);
fprintf('%d rows\n', height(geneTable));
disp(geneTable(1:3, {'locus_tag', 'gene_name', 'GenBank_protein'}));
```

```text
6021 rows
      locus_tag        gene_name      GenBank_protein
    _____________    _____________    _______________

    {'YAL068C'  }    {'PAU8'     }    {'NP_009332.1'}
    {'YAL067W-A'}    {'YAL067W-A'}    {'NP_878038.1'}
    {'YAL067C'  }    {'SEO1'     }    {'NP_009333.1'}
```

The function also takes the accession instead of the file and then downloads the genome itself. `outputFile` writes the table to a tab-delimited file.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.curation import get_gene_data

gene_table = get_gene_data(gff_file)
print(len(gene_table), "rows")
print(gene_table[["locus_tag", "gene_name", "GenBank_protein"]].head(3).to_string(index=False))
```

```text
6021 rows
locus_tag gene_name GenBank_protein
  YAL068C      PAU8     NP_009332.1
YAL067W-A YAL067W-A     NP_878038.1
  YAL067C      SEO1     NP_009333.1
```

The function also takes the accession instead of the file and then downloads the genome itself. `output_file` writes the table to a tab-delimited file.
:::
::::

## Replacing the headers of the sequences

`processProteinFastaFile` (Python `process_protein_fasta_file`) writes a copy of the FASTA file with the values of one column as headers. The template model uses locus tags, so the column is `locus_tag`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
newFile = processProteinFastaFile(faaFile, geneTable, 'locus_tag');
headers = regexp(fileread(newFile), '(?<=>)\S+', 'match');
fprintf('%d of %d model genes found\n', ...
    sum(ismember(template.genes, headers)), numel(template.genes));
```

```text
Processed FASTA written to: GCF_000146045.2_protein_processed.faa
  Total sequences  : 6021
  Renamed          : 6021
  Sequences written: 6021
  Kept (no match)  : 0
1143 of 1143 model genes found
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.curation import process_protein_fasta_file

new_file = process_protein_fasta_file(faa_file, gene_table, "locus_tag")
headers = re.findall(r"^>(\S+)", new_file.read_text(), re.MULTILINE)
found = sum(gene.id in headers for gene in template.genes)
print(f"{found} of {len(template.genes)} model genes found")
```

```text
Processed FASTA written to: GCF_000146045.2_protein_processed.faa
  Total sequences  : 6021
  Renamed          : 6021
  Kept (no match)  : 0
  Sequences written: 6021
1143 of 1143 model genes found
```
:::
::::

The new file is the input for the sequence search in [Reconstruction from homology](homology.md). The file of the new organism is prepared in the same way. Its headers become the gene identifiers of the draft, so the column is chosen before the reconstruction. Locus tags are the usual choice: each gene has its own, and a gene without a name has its locus tag in the column `gene_name` as well.

## Changing the model instead

The identifiers can also be changed in the model. `renameModelGenes` (Python `rename_model_genes`) takes the same table with the column to match and the column with the new identifiers. The example changes locus tags to gene names and shows the rule of phosphofructokinase (`r_0886`).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[~, renamed] = evalc( ...
    'renameModelGenes(template, geneTable, ''locus_tag'', ''gene_name'')');
idx = getIndexes(template, 'r_0886', 'rxns');
fprintf('%s -> %s\n', template.grRules{idx}, renamed.grRules{idx});
```

```text
YGR240C and YMR205C -> PFK1 and PFK2
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from raven_toolbox.curation import rename_model_genes

renamed = template.copy()
rename_model_genes(renamed, gene_table, "locus_tag", "gene_name")
print(template.reactions.r_0886.gene_reaction_rule, "->",
      renamed.reactions.r_0886.gene_reaction_rule)
```

```text
YGR240C and YMR205C -> PFK1 and PFK2
```
:::
::::

:::{admonition} Troubleshooting
:class: warning

- No protein file is found for the accession. Some assemblies in NCBI have no annotation, and the function stops with an error. The other version of the same assembly (`GCF_` or `GCA_`) or another assembly of the organism can have one.
- Sequences keep their old header. `processProteinFastaFile` (Python `process_protein_fasta_file`) prints how many. It matches the first word of each header with the column `GenBank_protein`, so the FASTA file and the table must come from the same assembly, and a file from UniProt or another database does not match.
- Several sequences have the same header. A gene with several protein variants has one row per variant, and each variant is written with the identifier of the gene.
- Only some of the model genes are found. The model can use identifiers of an older annotation. The column `old_locus_tag` holds them when the annotation lists them.
:::

## See also

- [Reconstruct a model for a new organism](reconstruction.md): the steps that follow.
- [Reconstruction from homology](homology.md): the sequence search and the template model.
- [Renaming genes](editing.md#renaming-genes): the same function with a table made by hand.
