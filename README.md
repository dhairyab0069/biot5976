# BIOT 5976 directed study: are autism and ADHD two conditions, or two views of one?

Dhairya Bhatia, Fall 2026. Supervisor: Prof. Sudhakaran Prabakaran.

This repository is the research compendium for the directed study. It holds the two notebooks behind the final report (each holds all of its own code), the saved result tables and figures, and the steps to rerun them from the public data. The study looks at how autism and ADHD overlap in a national US child survey (NSCH 2022 to 2024) and in public GWAS data.

## Rerun everything

```bash
git clone https://github.com/dhairyab0069/biot5976.git
cd biot5976
bash scripts/reproduce.sh
```

This installs the packages, downloads the public data (listed under [Data](#data)), runs both notebooks and checks the numbers against the report. It takes about 30 minutes and needs Python 3.14 and about 1 GB of free disk. The last line should read `All numbers match the report.`

The notebooks are saved with their outputs, so the results can also be read on GitHub without running anything.

## What is in the folder

```
notebooks/
  01_survey_comorbidity.ipynb  Part 1, RQ1: do autism and ADHD overlap, and by how much? (NSCH survey records)
  02_genetic_overlap.ipynb     Part 2, RQ2: are there genetic indicators of the overlap? (public GWAS)
data/                          downloaded inputs, not kept in git (nsch/, gwas/)
results/
  survey/                      Part 1 tables (csv) and figures (png)
  genetics/                    Part 2 tables (tsv) and figures (png), with a README on the method
  variant_sets/                per-condition variant and gene sets from the planning stage, with a README
paper/                         final report, supplementary material and slides (Word/PowerPoint and PDF)
  latex/                       LaTeX source of the report and supplement, with figures
scripts/
  reproduce.sh                 everything in one command: environment, data, notebooks, check
  get_data.sh                  download the public data
  run_all.sh                   execute both notebooks
  check_results.py             check a rerun against the numbers in the report
```

## Data

All inputs are public. `scripts/get_data.sh` downloads exactly the files below; the landing pages describe each dataset and its terms of use.

| Data | Used for | Landing page | File downloaded |
|---|---|---|---|
| NSCH 2024 topical file (US Census Bureau and HRSA), 51,375 children | Part 1, main analysis | https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2024.html | https://www2.census.gov/programs-surveys/nsch/datasets/2024/nsch_2024_topical_Stata.zip |
| NSCH 2023 topical file, 55,162 children | Part 1, replication | https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2023.html | https://www2.census.gov/programs-surveys/nsch/datasets/2023/nsch_2023e_topical_Stata.zip |
| NSCH 2022 topical file, 54,103 children | Part 1, replication and CDC check | https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2022.html | https://www2.census.gov/programs-surveys/nsch/datasets/2022/nsch_2022_topical_Stata.zip |
| NSCH variable lists and frequencies (codebooks) | checking every variable | https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/ | not downloaded; read online |
| ADHD GWAS: Demontis et al. 2023, Nat Genet ([paper](https://doi.org/10.1038/s41588-022-01285-8)); 38,691 cases, 186,843 controls | Part 2 | https://doi.org/10.6084/m9.figshare.22564390 | https://ndownloader.figshare.com/files/40036684 (`ADHD2022_iPSYCH_deCODE_PGC.meta.gz`) |
| Autism GWAS: Grove et al. 2019, Nat Genet ([paper](https://doi.org/10.1038/s41588-019-0344-8)); 18,381 cases, 27,969 controls | Part 2 | https://doi.org/10.6084/m9.figshare.14671989 | https://ndownloader.figshare.com/files/28169292 (`iPSYCH-PGC_ASD_Nov2017.gz`) |
| European LD scores from 1000 Genomes (`eur_w_ld_chr`) | LD score regression | https://doi.org/10.5281/zenodo.8182036 | https://zenodo.org/api/records/8182036/files/eur_w_ld_chr.tar.gz/content |
| HapMap3 SNP list (`w_hm3.snplist`) | LD score regression | https://doi.org/10.5281/zenodo.7773502 | https://zenodo.org/api/records/7773502/files/w_hm3.snplist.gz/content |

Both GWAS are also listed on the Psychiatric Genomics Consortium download page, https://pgc.unc.edu/for-researchers/download-results/. The files are saved under `data/nsch/` and `data/gwas/`, which are not kept in git because the terms do not allow re-posting.

## Main results

**1. Autism and ADHD overlap strongly** (US children, 2024 survey).

- About 4 in 100 children have autism, 11 in 100 have ADHD and 2 in 100 have both.
- Having both is about 4 times as common as it would be by chance.
- A child with autism has about 9 times the odds of also having ADHD.
- This stays about the same after taking age, sex and parent education into account, in 2022 and 2023, and in boys and girls.

**2. They partly share genetic risk** (public GWAS data).

- 3 of the 26 genetic risk regions for ADHD also show up in autism.
- 86% of ADHD's strongest genetic signals push autism risk the same way (50% would mean unrelated).
- The genetic correlation is 0.44, where 0 means unrelated and 1 means identical.

**In short:** autism and ADHD are two related conditions with a partly shared genetic background, not one condition seen twice.

The exact numbers and 95% intervals are in the report and in `results/survey/` and `results/genetics/`.

## What did not work, or needs a caveat

- All diagnoses and behaviours are parent reports from cross-sectional surveys, so the results show association only.
- The bootstrap resamples within the two sampling strata, not the full state-by-stratum design, so the intervals may be slightly narrow.
- The asthma negative control is also raised (odds ratios 1.5 to 2.7), so part of every phenotype odds ratio reflects general reporting.
- The LD score regression in Part 2 is a compact re-implementation of cross-trait LD score regression, not the official `ldsc` package. Its estimate (0.44) agrees with the published 0.36 from an earlier ADHD GWAS. The two GWAS share iPSYCH participants, which the cross-trait intercept absorbs.

## Sources

The papers are listed in the final report and in each folder's README.
