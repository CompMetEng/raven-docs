---
orphan: true
---

# Citations

## Citation of the toolboxes

Work that uses RAVEN or raven-toolbox cites the RAVEN 2.0 paper below. The paper describes RAVEN 2; no paper describes RAVEN 3 or raven-toolbox. The text names the toolbox that ran the analysis and its version: `checkRaven` prints the version of RAVEN, and `raven_toolbox.__version__` the version of the Python package. The releases of both toolboxes are archived on Zenodo, with a DOI for each version and one for all versions:

| Toolbox | 3.0.0 | All versions |
|---|---|---|
| RAVEN | [10.5281/zenodo.25576081](https://doi.org/10.5281/zenodo.25576081) | [10.5281/zenodo.3689518](https://doi.org/10.5281/zenodo.3689518) |
| raven-toolbox | [10.5281/zenodo.25582447](https://doi.org/10.5281/zenodo.25582447) | [10.5281/zenodo.25582446](https://doi.org/10.5281/zenodo.25582446) |

Work that uses ftINIT also cites the ftINIT paper.

RAVEN and raven-toolbox are released under the GPLv3 licence.

## RAVEN

> Wang H, Marcišauskas S, Sánchez BJ, Domenzain I, Hermansson D, Agren R,
> Nielsen J, Kerkhoven EJ (2018). **RAVEN 2.0: A versatile toolbox for
> metabolic network reconstruction and a case study on *Streptomyces
> coelicolor*.** PLoS Computational Biology 14(10): e1006541.
> <https://doi.org/10.1371/journal.pcbi.1006541>

> Agren R, Liu L, Shoaie S, Vongsangnak W, Nookaew I, Nielsen J (2013).
> **The RAVEN toolbox and its use for generating a genome-scale metabolic model
> for *Penicillium chrysogenum*.** PLoS Computational Biology 9(3): e1002980.
> <https://doi.org/10.1371/journal.pcbi.1002980>

## GEM reconstruction protocol

> Zorrilla F, Kerkhoven EJ (2022). **Reconstruction of Genome-Scale Metabolic
> Model for *Hansenula polymorpha* Using RAVEN.** In: Mapelli V, Bettiga M
> (eds), Yeast Metabolic Engineering: Methods and Protocols, Methods in
> Molecular Biology, vol. 2513. Humana, New York, NY, pp. 271–290.
> <https://doi.org/10.1007/978-1-0716-2399-2_16>

## Context-specific extraction (INIT / ftINIT)

### ftINIT

> Gustafsson J, Anton M, Roshanzamir F, Jörnsten R, Kerkhoven EJ, Robinson JL,
> Nielsen J (2023). **Generation and analysis of context-specific genome-scale
> metabolic models derived from single-cell RNA-Seq data.** Proceedings of
> the National Academy of Sciences 120(6): e2217868120.
> <https://doi.org/10.1073/pnas.2217868120>

### Legacy tINIT method

`runINIT` and `getINITModel` (the legacy tINIT method of RAVEN in MATLAB, which ftINIT replaces) build on the INIT method described in the following paper. tINIT has no citation of its own.

> Agren R, Bordel S, Mardinoglu A, Pornputtapong N, Nookaew I, Nielsen J
> (2012). **Reconstruction of genome-scale active metabolic networks for 69
> human cell types and 16 cancer types using INIT.** *PLoS Computational
> Biology* 8(5): e1002518. <https://doi.org/10.1371/journal.pcbi.1002518>

## Random sampling

> Bordel S, Agren R, Nielsen J (2010). **Sampling the solution space in
> genome-scale metabolic networks reveals transcriptional regulation in key
> enzymes.** PLoS Computational Biology 6(7): e1000859.
> <https://doi.org/10.1371/journal.pcbi.1000859>

### Hit-and-run samplers

`sampleACHR` implements the artificially centered hit-and-run of the first paper, and `sampleCHRR` implements the coordinate hit-and-run with rounding of the second.

> Kaufman DE, Smith RL (1998). **Direction choice for accelerated convergence
> in hit-and-run sampling.** *Operations Research* 46(1): 84-95.
> <https://doi.org/10.1287/opre.46.1.84>

> Haraldsdóttir HS, Cousins B, Thiele I, Fleming RMT, Vempala S (2017).
> **CHRR: coordinate hit-and-run with rounding for uniform sampling of
> constraint-based models.** *Bioinformatics* 33(11): 1741-1743.
> <https://doi.org/10.1093/bioinformatics/btx052>

### Data of the sampling benchmark

The GBM_1p1 model of [Flux sampling convergence and settings](parameter-tuning/studies/sampling-convergence-calibration.md) was made from the RNA-seq data of the following paper (Gene Expression Omnibus accession GSE75189).

> Hart T, Chandrashekhar M, Aregger M, Steinhart Z, Brown KR, MacLeod G, Mis M,
> Zimmermann M, Fradet-Turcotte A, Sun S, Mero P, Dirks P, Sidhu S, Roth FP,
> Rissland OS, Durocher D, Angers S, Moffat J (2015). **High-resolution CRISPR
> screens reveal fitness genes and genotype-specific cancer liabilities.**
> *Cell* 163(6): 1515-1526. <https://doi.org/10.1016/j.cell.2015.11.015>

### Constrained Riemannian Hamiltonian Monte Carlo

`sampleCRHMC` (Python `sample_crhmc`) implements the method of the first paper. In MATLAB, it runs the package PolytopeSamplerMatlab, which is licensed under GPL-3.0. In Python, it runs a port of that package. The split R-hat of its diagnostics follows Gelman et al. The third paper describes the barrier Hamiltonian Monte Carlo method, which adds a backward involution check to the step of CRHMC.

> Kook Y, Lee YT, Shen R, Vempala S (2022). **Sampling with Riemannian
> Hamiltonian Monte Carlo in a constrained space.** *Advances in Neural
> Information Processing Systems* 35 (NeurIPS 2022).
> <https://arxiv.org/abs/2202.01908>

> Gelman A, Carlin JB, Stern HS, Dunson DB, Vehtari A, Rubin DB (2013).
> **Bayesian Data Analysis**, 3rd edition. Chapman and Hall/CRC (section 11.4,
> split R-hat).
> [doi:10.1201/b16018](https://doi.org/10.1201/b16018)

> Noble M, De Bortoli V, Durmus A (2023). **Unbiased constrained sampling
> with self-concordant barrier Hamiltonian Monte Carlo.** *Advances in
> Neural Information Processing Systems* 36 (NeurIPS 2023).
> <https://arxiv.org/abs/2210.11925>

PolytopeSamplerMatlab: <https://github.com/ConstrainedSampler/PolytopeSamplerMatlab> (GPL-3.0).
