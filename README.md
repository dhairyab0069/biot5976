# BIOT 5976 directed study: are autism and ADHD two conditions, or two views of one?

Dhairya Bhatia, Fall 2026. Supervisor: Prof. Sudhakaran Prabakaran.

This repository is the research compendium for the directed study. It holds the two notebooks behind the final report (each holds all of its own code), the saved result tables and figures, and the steps to rerun them from the public data. The study looks at how autism and ADHD overlap in a national US child survey (NSCH 2022 to 2024) and in public GWAS data.

## Get the package and rerun everything

Download the code as a zip (no git needed) and run one command:

```bash
curl -L -o biot5976.zip https://github.com/dhairyab0069/biot5976/archive/refs/heads/main.zip
unzip biot5976.zip && cd biot5976-main
bash scripts/reproduce.sh
```

Or clone it: `git clone https://github.com/dhairyab0069/biot5976.git && cd biot5976 && bash scripts/reproduce.sh`. You can also click **Code → Download ZIP** on the GitHub page.

Requirements: Python 3.14, `curl`, `unzip` and about 1 GB of free disk. `reproduce.sh` makes a virtual environment in `.venv/`, installs the pinned packages, downloads the public data (about 600 MB, from the sources listed under [Data](#data)), executes both notebooks (about 30 minutes) and finally checks the headline numbers against the report. The last line should read `All numbers match the report.` Run it again after an interruption: files already downloaded are skipped.

The same steps one at a time:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # exact versions, tested with Python 3.14
bash scripts/get_data.sh             # downloads the NSCH files, GWAS summary statistics and LD scores; files already downloaded are skipped
bash scripts/run_all.sh              # executes both notebooks and writes every table and figure to results/
python scripts/check_results.py      # compares the new tables with the numbers in the report
```

Or open the notebooks in Jupyter and run them from top to bottom. They are saved with their outputs, so the results can be read on GitHub without running anything. Random seeds are fixed, so a rerun gives the same numbers. The raw files are public but their terms do not allow re-posting, so `scripts/get_data.sh` fetches them into `data/` instead of keeping them in git.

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

Survey (NSCH 2024, 50,804 children after dropping 571 with a missing autism or ADHD answer):

| Result | Value | File |
|---|---|---|
| Four groups | Neither 42,995, ADHD only 5,459, Autism only 1,120, Both 1,230 | `groups.csv` |
| Weighted prevalence | autism 4.26%, ADHD 10.78%, both 2.02% | `prevalence.csv` |
| Co-occurrence vs chance (observed / expected) | 4.41 (95% interval 4.02 to 4.77) | `comorbidity_measures.csv` |
| Weighted odds ratio for ADHD given autism | 8.98 (95% interval 7.43 to 10.80) | `comorbidity_measures.csv` |
| Odds ratio in random samples of 500 children | median 9.1, clear in 99% of samples | `comorbidity_subsamples.csv` |
| Check against CDC (2022, ages 3 to 17) | ADHD ever 11.4% and current 10.5%, both equal to the published figures | `cdc_check.csv` |
| Behaviour PCA (35,873 children aged 6 to 17) | PC1 43.7%, PC2 14.9%; autism only and ADHD only 0.22 apart on PC1 | `pca_*.csv` |
| Phenotype lookup table | autism only: developmental delay 67%, speech disorder 65%; ADHD only: 18% and 16% | `phenotype_table.csv` |
| Matched design, autism only vs ADHD only | PC1 difference 0.19 (-0.07 to 0.50) | `matched_design.csv` |
| Model A, adjusted odds ratio | 9.00 (7.32 to 11.32) | `model_a_adjusted.csv` |
| Model B, ADHD and autism severity | 0.90 (0.65 to 1.37) | `model_b_severity.csv` |
| Replication | 2022: 7.38, 2023: 10.17; boys 7.55, girls 10.47 | `replication_by_year.csv`, `odds_ratio_by_sex.csv` |

Genetics:

| Result | Value | File |
|---|---|---|
| ADHD loci also significant in autism | 3 of 26, all in the same direction | `adhd_loci_in_autism.tsv` |
| ADHD top loci pointing the same way in autism | 86% of 545 (82% to 88%) | `adhd_top_loci_direction.tsv` |
| Genetic correlation (LD score regression) | rg = 0.44 (0.34 to 0.53), cross-trait intercept 0.27 | `ldsc_rg.tsv` |

## What did not work, or needs a caveat

- All diagnoses and behaviours are parent reports from cross-sectional surveys, so the results show association only.
- The bootstrap resamples within the two sampling strata, not the full state-by-stratum design, so the intervals may be slightly narrow.
- The asthma negative control is also raised (odds ratios 1.5 to 2.7), so part of every phenotype odds ratio reflects general reporting.
- The LD score regression in Part 2 is a compact re-implementation of cross-trait LD score regression, not the official `ldsc` package. Its estimate (0.44) agrees with the published 0.36 from an earlier ADHD GWAS. The two GWAS share iPSYCH participants, which the cross-trait intercept absorbs.

## Sources

The papers are listed in the final report and in each folder's README.
