# BIOT 5976 directed study: autism and ADHD overlap (in progress)

Work in progress. This repo holds the code for a directed study on how autism and ADHD overlap, from two angles: the diagnoses in a national US survey, and risk places in the genome from public GWAS data. Nothing here is final.

## What is in the folder

```
nsch/              survey analysis (NSCH 2024), weeks 1 and 2
  pipeline/          cleaning.py, processing.py, experiments.py, main.py
  results/           the saved tables (one csv per table)
shared_loci/       shared risk loci from public GWAS summary statistics (see its README)
gene_lists/        small public gene lists used by the notebooks
notebooks/         All of Us Researcher Workbench notebooks (code only, outputs cleared)
aou_workbench/     setup script and notebook that fetch public expression data (Registered Tier)
```

## nsch: survey analysis

Data: the 2024 National Survey of Children's Health topical file from the US Census Bureau (`nsch_2024e_topical.dta`, 51,375 children). It is public but not included here. Download it from www2.census.gov/programs-surveys/nsch/datasets/2024/ and put it in `nsch/data/`.

```bash
python3 nsch/pipeline/main.py     # a few minutes; the 2,000-resample test is the slow part
```

Results so far (50,804 children after dropping 571 with a missing autism or ADHD answer):
- Four groups: neither 42,995, ADHD only 5,459, autism only 1,120, both 1,230.
- Weighted prevalence: autism 4.26%, ADHD 10.78%, both 2.02%, with 95% intervals from a stratified bootstrap.
- Weighted odds ratio for ADHD given autism: 8.98 (95% interval 7.39 to 10.81). Log odds ratio 2.20, z about 23, p below 0.0001. Using "has it now" instead of "ever told" gives 9.18.
- Association only: the diagnoses are reported by parents, from one survey year.

## shared_loci: public GWAS lookup

Finds loci that reach genome-wide significance in ADHD (Demontis 2023) or autism (Grove 2019) and looks each one up in the other disorder. The raw GWAS files are public but not included; the README explains where to get them. Result: 26 ADHD loci and 2 autism loci in the shared SNP set, 3 ADHD loci that also reach the autism cut-off, and 86% of ADHD's strongest loci pointing the same way in autism. See `shared_loci/README.md` for the limits.

## All of Us notebooks

The notebooks were written for the All of Us Researcher Workbench. The repo contains code only. No participant-level data and no notebook outputs are included, and nothing here should be run outside the Workbench against participant data. `aou_workbench/` downloads only public files (HGNC, GTEx v8, BrainSpan).

## Still to do

- Compare the weighted survey shares with published CDC figures.
- Logistic regression adjusted for age, sex and parent education, and a replication on the 2022 and 2023 surveys.
- Genetic correlation (LD score regression) for the GWAS part.

## Sources

Data and papers are listed in each folder's README and in the code comments. Not all notebooks have been rerun since the last edits.
