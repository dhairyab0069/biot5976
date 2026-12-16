# Per-condition variant sets

The variant sets built at the planning stage of the study, one per condition and kept separate, as the course guide asked. They come from published results only; no participant data is involved. They were meant to be tested in individual genotypes in the All of Us Researcher Workbench, which is possible only inside the Workbench (see the report's limitations), so the two notebooks answer RQ2 with GWAS summary statistics instead and do not read these files.

## Common variants (`common_*.tsv`, `all_common.tsv`)

Lead loci from the GWAS Catalog (GRCh38 positions, the same build as All of Us). A study counts for a condition only if every trait it maps to is that condition, so cross-disorder and multi-trait analyses are left out. Associations within 500 kb of a stronger one on the same chromosome are dropped (distance-based clumping).

| Condition | Lead loci | Threshold |
|---|---|---|
| ADHD | 62 | genome-wide, p < 5×10⁻⁸ |
| Autism | 10 | genome-wide, p < 5×10⁻⁸ |
| Dyslexia | 40 | genome-wide, p < 5×10⁻⁸ |
| Dysgraphia | 39 | suggestive, p < 10⁻⁵ (spelling GWAS used as a proxy, since dysgraphia has no GWAS; exploratory) |

Columns: condition, chromosome, GRCh38 position, rsID, risk allele, p-value, odds ratio or beta, mapped gene, study, PubMed ID, threshold.

## Rare-variant genes (`genes_*.tsv`, `all_genes.tsv`)

| Condition | Genes | Source |
|---|---|---|
| ADHD | 3 | MAP1A, ANO8, ANK2: the exome-wide genes in Demontis, Duan et al. 2026 |
| Autism | 245 | SFARI Gene score 1 (high confidence) |
| Dyslexia | 5 | candidate genes from Marianski et al. 2026 (preliminary) |
| Dysgraphia | 1 | DYX1C1, from one small candidate-SNP study (Abbott et al. 2017; very preliminary) |

Columns: condition, gene, source.
