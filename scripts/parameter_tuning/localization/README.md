# Compartment labels

`score_maps.py` compares the best compartment of each gene with the locations in UniProt that have experimental evidence, for two label maps. The inputs are the files `<species>_compartment_<channel>_full.tsv` of [COMPARTMENTS](https://download.jensenlab.org/), reduced to the four columns identifier, symbol, term and confidence (`f_<species>_<channel>.gz`), and the UniProt entries of each species as text (`up_<species>.txt.gz`).
