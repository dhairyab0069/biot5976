# BIOT 5976 directed study: are autism and ADHD two conditions, or two views of one?

Dhairya Bhatia, Fall 2026. Supervisor: Prof. Sudhakaran Prabakaran.

This repository is the research compendium for the directed study. It holds every script behind the final report, the saved result tables and figures, and the steps to rerun them from the public data. The study looks at how autism and ADHD overlap in a national US child survey (NSCH 2022 to 2024) and in public GWAS data.

## Rerun everything

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt      # tested with Python 3.14
./get_data.sh                        # downloads the public NSCH files, GWAS summary statistics and LD scores (about 600 MB)
./run_all.sh                         # about 30 minutes; writes every table and figure to nsch/results and shared_loci/results
```

Random seeds are fixed, so a rerun gives the same numbers. The raw files are public but their terms do not allow re-posting, so `get_data.sh` fetches them instead of keeping them in git.

## What is in the folder

```
nsch/pipeline/       survey analysis
  cleaning.py          load the 2024 file, recode autism and ADHD, build the four groups
  processing.py        weighted means, weighted odds ratio, stratified bootstrap
  experiments.py       the analyses called by the scripts below
  plots.py             the figures
  main.py              groups, prevalence, odds ratio, behaviour PCA
  week4.py             Model A, Model B, replication in 2022 and 2023, odds ratio by sex
  extensions.py        phenotype association lookup table, matched-control design, CDC check
  comorbidity.py       effect sizes with bootstrap intervals, small-sample check, missing-data bounds
  figures.py           the Euler diagram of the overlap
nsch/results/        one csv per table, plus the png figures
shared_loci/         public GWAS analysis
  shared_loci.py       shared genome-wide significant loci (see shared_loci/README.md)
  ldsc_rg.py           genetic correlation by LD score regression
  plot_genetics.py     the effect-direction and genetic-correlation figures
  results/             the saved tables and figures
```

## Data

- **NSCH 2024, 2023 and 2022 topical files** (US Census Bureau and HRSA). 51,375, 55,162 and 54,103 children. www2.census.gov/programs-surveys/nsch/datasets/
- **ADHD GWAS:** Demontis et al. 2023, Nat Genet (38,691 cases, 186,843 controls). doi 10.6084/m9.figshare.22564390
- **Autism GWAS:** Grove et al. 2019, Nat Genet (18,381 cases, 27,969 controls). doi 10.6084/m9.figshare.14671989
- **LD scores:** 1000 Genomes European LD scores (`eur_w_ld_chr`) and the HapMap3 SNP list, mirrored on Zenodo (records 8182036 and 7773502).

## Main results

Survey (NSCH 2024, 50,804 children after dropping 571 with a missing autism or ADHD answer):

| Result | Value | File |
|---|---|---|
| Four groups | Neither 42,995, ADHD only 5,459, Autism only 1,120, Both 1,230 | `week1_groups.csv` |
| Weighted prevalence | autism 4.26%, ADHD 10.78%, both 2.02% | `week2_prevalence.csv` |
| Co-occurrence vs chance (observed / expected) | 4.41 (95% interval 4.02 to 4.77) | `comorbidity_measures.csv` |
| Weighted odds ratio for ADHD given autism | 8.98 (95% interval 7.43 to 10.80) | `comorbidity_measures.csv` |
| Odds ratio in random samples of 500 children | median 9.1, clear in 99% of samples | `comorbidity_subsamples.csv` |
| Check against CDC (2022, ages 3 to 17) | ADHD ever 11.4% and current 10.5%, both equal to the published figures | `ext_cdc_check.csv` |
| Behaviour PCA (35,873 children aged 6 to 17) | PC1 43.7%, PC2 14.9%; autism only and ADHD only 0.22 apart on PC1 | `week3_*.csv` |
| Phenotype lookup table | autism only: developmental delay 67%, speech disorder 65%; ADHD only: 18% and 16% | `ext_phenotype_table.csv` |
| Matched design, autism only vs ADHD only | PC1 difference 0.19 (-0.07 to 0.50) | `ext_matched_design.csv` |
| Model A, adjusted odds ratio | 9.00 (7.32 to 11.32) | `week4_model_a.csv` |
| Model B, ADHD and autism severity | 0.90 (0.65 to 1.37) | `week4_model_b.csv` |
| Replication | 2022: 7.38, 2023: 10.17; boys 7.55, girls 10.47 | `week4_replication.csv`, `week4_by_sex.csv` |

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
- `ldsc_rg.py` is a compact re-implementation of cross-trait LD score regression, not the official `ldsc` package. Its estimate (0.44) agrees with the published 0.36 from an earlier ADHD GWAS. The two GWAS share iPSYCH participants, which the cross-trait intercept absorbs.

## Sources

The papers are listed in the final report and in each folder's README.
