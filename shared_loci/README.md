# Shared ADHD and autism risk loci from public GWAS statistics

Dhairya Bhatia, BIOT 5976 directed study

## What this is
Part 2 of the study (`part2_genetics.ipynb` at the top of the repository): which genome positions (loci) carry risk signal in both ADHD and autism, and how much genetic risk the two share, using only public GWAS summary statistics.

## Data sources (public, hg19)
- ADHD: Demontis et al. 2023, Nat Genet (iPSYCH + deCODE + PGC; 38,691 cases, 186,843 controls). https://doi.org/10.6084/m9.figshare.22564390
- Autism: Grove et al. 2019, Nat Genet (iPSYCH + PGC; 18,381 cases, 27,969 controls; November 2017 release). https://doi.org/10.6084/m9.figshare.14671989
- The raw files may not be re-posted, so they are not in this folder. `get_data.sh` downloads them into `shared_loci/data/`.

## Method
1. Keep SNPs with imputation INFO above 0.8, present in both studies.
2. Put both studies on the same allele. Drop allele mismatches and A/T or C/G SNPs, where the strand is unclear. 5,570,160 SNPs remain.
3. Find loci: genome-wide significant SNPs (p < 5e-8), one locus per 500 kb window, the MHC region counted once.
4. For each locus of one disorder, look up the same SNP in the other. It counts as shared if p is below 0.05 divided by the number of loci checked (0.0018) and the effect points the same way.

## Results
- Loci found: 26 for ADHD and 2 for autism.
- ADHD loci that also show in autism: 3 of 26 (chr5 rs4916723, chr5 rs77960, chr20 rs6082363). The 2 autism loci: chr20 rs910805 also shows in ADHD (p = 1.1e-10); chr8 rs4841432 does not.
- Six loci reach p < 1e-5 in both disorders, all in the same direction. Four lie within 100 kb of a shared locus in Mattheisen et al. 2022, Table 1: chr5 rs4916723 and chr1 rs2391769 are the same SNP, the chr5 104 Mb locus is 21 kb from rs325506, and the chr20 locus is 97 kb from rs138696645.
- Of ADHD's strongest loci (p < 1e-4, 545 loci), 86% (95% interval 82% to 88%) point the same way in autism.

## What did not work, or needs a caveat
- My filters leave 26 of the 27 published ADHD loci and only 2 of the 5 published autism loci. The November 2017 autism file and the INFO and palindrome filters explain some of this.
- Looking up only the lead SNP is strict. In the chr1:44 Mb and chr5:104 Mb regions, ADHD's lead SNP is weak in autism but a nearby SNP is stronger (autism p about 3e-4 and 3e-7). A window-based rule would count more shared loci.
- Both studies share iPSYCH cases and controls. Shared controls inflate the cross-trait agreement, so the 86% direction figure is an upper estimate. The LD score regression below separates that overlap from genetic sharing.
- Loci are found by distance, not by linkage disequilibrium, because no LD reference panel was used.
- These are positions on the genome, not causal variants or genes.

Files in `results/`: `adhd_loci_in_autism.tsv`, `autism_loci_in_adhd.tsv`, `loci_suggestive_in_both.tsv`, `adhd_top_loci_direction.tsv`, `fig_effect_direction.png`.

## Genetic correlation
Section 4 of Part 2 estimates the ADHD-autism genetic correlation by cross-trait LD score regression (Bulik-Sullivan et al. 2015): HapMap3 SNPs with INFO above 0.9, the 1000 Genomes European LD scores as reference and weights, two-step weights and a 200-block jackknife.

- Result: rg = 0.44 (95% interval 0.34 to 0.53) over 1,037,661 SNPs. Observed-scale SNP heritability 0.09 (ADHD) and 0.19 (autism). Files: `results/ldsc_rg.tsv`, `results/fig_rg_scale.png`.
- The cross-trait intercept is 0.27, which is expected from the shared iPSYCH samples. LD score regression separates that overlap from genetic covariance, which the 86% sign-agreement figure above cannot.
- The published estimate with an earlier ADHD GWAS is 0.36 (Grove et al. 2019). This is a compact re-implementation, not the official `ldsc` package.
