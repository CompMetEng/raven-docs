# Homology cut-offs and sources of a draft

| Script | Task |
|---|---|
| `fetch_proteomes.py` | proteomes from UniProt with KEGG gene names, and EC numbers with experimental evidence |
| `score_gene_pairs.py <folder> <output>` | scores the hit tables of all pairs on EC numbers and KO groups, for each combination of the filters |
| `build_drafts.py` | builds the drafts of ten organisms from each template, from several templates and from KEGG, and compares them with the BiGG models |
| `name_proteins.py <protein.faa> <genomic.gff>` | writes the proteins of the seven eukaryotes with the gene names of their BiGG models |
| `build_drafts_eukaryotes.py <target> <processes>` | drafts of one eukaryote from each other one, for each combination of the filters |
| `compare_eukaryotes.py` | change of the F0.5 per lineage |

The hit tables of `score_gene_pairs.py` are searches in both directions:

```bash
blastp -query a.faa -db db_b -evalue 1e-3 -max_target_seqs 5000 -outfmt "6 qseqid sseqid evalue pident length bitscore qcovs"
diamond blastp -q a.faa -d b --more-sensitive --evalue 1e-3 --max-target-seqs 500 --outfmt 6 qseqid sseqid evalue pident length bitscore qcovhsp
```

`build_drafts.py` reads searches with `-evalue 1e-4` and the columns of `run_blast` from `hits/`, and the `hmmsearch` tables of the ten proteomes from `hm/`.
