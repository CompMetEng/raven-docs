# KEGG cut-offs and reaction labels

| Script | Task |
|---|---|
| `fetch_sample.py` | up to three random organisms from each taxonomic group of KEGG, with proteins from UniProt |
| `fetch_new_organisms.py` | the organisms that KEGG added after release 120, with proteins from NCBI |
| `score_assignments.py <folder> <output>` | scores every combination of the cut-offs and counts the causes of wrong assignments |
| `reaction_labels.py` | counts and balances the reactions of each label |

The searches use the profile libraries of the release `kegg120` of [CompMetEng/toolbox-assets](https://github.com/CompMetEng/toolbox-assets/releases/tag/kegg120):

```bash
hmmsearch -E 0.001 --noali -o /dev/null --tblout organism.tbl kegg120_prokaryotes.hmm organism.faa
```
