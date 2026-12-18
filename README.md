# BIOT 5976 directed study: are autism and ADHD two conditions, or two views of one?

Dhairya Bhatia, Fall 2026. Supervisor: Prof. Sudhakaran Prabakaran.

This repository is the research compendium for the directed study. It holds the code: two notebooks in `src/` (each holds all of its own analysis), the result tables and figures they produce, and a script that checks a rerun. The report itself is not in the repository. The study looks at how autism and ADHD overlap in a national US child survey (NSCH 2022 to 2024) and in public GWAS data.

## Rerun everything

The notebooks are saved with their outputs, so you can read every result on GitHub without running anything. To rerun them yourself (about 30 minutes):

**1. Get the code.**

```
git clone https://github.com/dhairyab0069/biot5976.git
cd biot5976
```

**2. Make a virtual environment and install the packages.**

```
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Download the data into the `data` folder.** Click each link below and save the file into `biot5976/data/`. Do not rename, unzip or sort the files into subfolders; the notebooks find them by name and read them as they are. (The data may not be re-posted, so it is not in the repository.)

| File | What it is | Source |
|---|---|---|
| [nsch_2024_topical_Stata.zip](https://www2.census.gov/programs-surveys/nsch/datasets/2024/nsch_2024_topical_Stata.zip) | NSCH 2024 survey, 51,375 children (main analysis) | [US Census Bureau](https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2024.html) |
| [nsch_2023e_topical_Stata.zip](https://www2.census.gov/programs-surveys/nsch/datasets/2023/nsch_2023e_topical_Stata.zip) | NSCH 2023 survey, 55,162 children (replication) | [US Census Bureau](https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2023.html) |
| [nsch_2022_topical_Stata.zip](https://www2.census.gov/programs-surveys/nsch/datasets/2022/nsch_2022_topical_Stata.zip) | NSCH 2022 survey, 54,103 children (replication and CDC check) | [US Census Bureau](https://www.census.gov/programs-surveys/nsch/data/datasets/nsch2022.html) |
| [ADHD2022_iPSYCH_deCODE_PGC.meta.gz](https://ndownloader.figshare.com/files/40036684) | ADHD GWAS, Demontis et al. 2023 | [figshare](https://doi.org/10.6084/m9.figshare.22564390) |
| [iPSYCH-PGC_ASD_Nov2017.gz](https://ndownloader.figshare.com/files/28169292) | Autism GWAS, Grove et al. 2019 | [figshare](https://doi.org/10.6084/m9.figshare.14671989) |
| [eur_w_ld_chr.tar.gz](https://zenodo.org/api/records/8182036/files/eur_w_ld_chr.tar.gz/content) | European LD scores (for the genetic correlation) | [Zenodo](https://doi.org/10.5281/zenodo.8182036) |
| [w_hm3.snplist.gz](https://zenodo.org/api/records/7773502/files/w_hm3.snplist.gz/content) | HapMap3 SNP list (for the genetic correlation) | [Zenodo](https://doi.org/10.5281/zenodo.7773502) |

When you are done, the folder holds just these seven files:

```
data/
  nsch_2024_topical_Stata.zip
  nsch_2023e_topical_Stata.zip
  nsch_2022_topical_Stata.zip
  ADHD2022_iPSYCH_deCODE_PGC.meta.gz
  iPSYCH-PGC_ASD_Nov2017.gz
  eur_w_ld_chr.tar.gz
  w_hm3.snplist.gz
```

If your browser unzips a file on its own, that is fine too: leave whatever it made inside `data/`.

**4. Run the two notebooks in VS Code.**

1. Install [VS Code](https://code.visualstudio.com/) with the **Python** and **Jupyter** extensions (Extensions panel, search for each, Install).
2. **File > Open Folder** and choose the `biot5976` folder.
3. Open `src/01_survey_comorbidity.ipynb`.
4. Click **Select Kernel** at the top right, then **Python Environments**, then `.venv`. If `.venv` is not listed, reload VS Code (Command Palette, "Developer: Reload Window").
5. Click **Run All** at the top of the notebook and wait until every cell has a green tick.
6. Open `src/02_genetic_overlap.ipynb` and do the same.

The first cells of each notebook print which data files they found, so a missing file shows up straight away. The tables and figures are saved in `results/`.

**5. Check the numbers.**

```
python scripts/check_results.py
```

The last line should read `All numbers match the report.`

## What is in the folder

```
src/
  01_survey_comorbidity.ipynb  Part 1, RQ1: do autism and ADHD overlap, and by how much? (NSCH survey)
  02_genetic_overlap.ipynb     Part 2, RQ2: do they share genetic risk? (public GWAS)
data/                          the seven downloaded files (not kept in git)
results/
  survey/                      Part 1 tables (csv) and figures (png)
  genetics/                    Part 2 tables (tsv) and figures (png), with a README on the method
  variant_sets/                per-condition variant and gene sets from the planning stage, with a README
scripts/
  check_results.py             checks a rerun against the numbers in the report
```

Both GWAS are also listed on the Psychiatric Genomics Consortium download page, https://pgc.unc.edu/for-researchers/download-results/. The NSCH variable lists (codebooks) are at https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/.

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

The exact numbers and 95% intervals are in `results/survey/` and `results/genetics/`.

## What did not work, or needs a caveat

- All diagnoses and behaviours are parent reports from cross-sectional surveys, so the results show association only.
- The bootstrap resamples within the two sampling strata, not the full state-by-stratum design, so the intervals may be slightly narrow.
- The asthma negative control is also raised (odds ratios 1.5 to 2.7), so part of every phenotype odds ratio reflects general reporting.
- The LD score regression in Part 2 is a compact re-implementation of cross-trait LD score regression, not the official `ldsc` package. Its estimate (0.44) agrees with the published 0.36 from an earlier ADHD GWAS. The two GWAS share iPSYCH participants, which the cross-trait intercept absorbs.

## Sources

The data sources are listed in step 3 above; the papers behind each method are cited in the notebooks and in each results folder's README.
