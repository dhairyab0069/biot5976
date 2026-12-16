"""Genetic correlation of ADHD and autism by LD score regression (Bulik-Sullivan et al. 2015).

A compact re-implementation of cross-trait LDSC: HapMap3 SNPs, the 1000 Genomes European LD scores
(eur_w_ld_chr) as both reference and weights, two-step weights and a 200-block jackknife.
Run  : python ldsc_rg.py <adhd.gz> <asd.gz> <eur_w_ld_chr dir> <w_hm3.snplist.gz> <out_dir>
"""
import sys
import numpy as np
import pandas as pd

adhd_file, asd_file, ld_dir, hm3_file, out = sys.argv[1:6]
N_BLOCKS = 200

# ---- 1. LD scores and HapMap3 alleles ------------------------------------------
ld = pd.concat([pd.read_csv(f"{ld_dir}/{c}.l2.ldscore.gz", sep="\t", usecols=["CHR", "SNP", "BP", "L2"]) for c in range(1, 23)])
M = sum(float(open(f"{ld_dir}/{c}.l2.M_5_50").read().split()[0]) for c in range(1, 23))		# SNPs with MAF > 5%, the M ldsc uses
hm3 = pd.read_csv(hm3_file, sep="\t")


def munge(path, n):		# keep HapMap3 SNPs with good imputation, align to the HapMap3 A1 allele, and make a signed z
    d = pd.read_csv(path, sep=r"\s+", usecols=["SNP", "A1", "A2", "INFO", "OR", "SE"])
    d = d[(d.INFO > 0.9) & (d.SE > 0) & (d.OR > 0)].merge(hm3, on="SNP", suffixes=("", "_ref"))
    same = (d.A1 == d.A1_ref) & (d.A2 == d.A2_ref)
    flip = (d.A1 == d.A2_ref) & (d.A2 == d.A1_ref)
    d = d[same | flip].copy()
    d["Z"] = np.log(d.OR) / d.SE * np.where(flip[same | flip], -1, 1)
    d = d[d.Z.abs() < np.sqrt(80)]		# drop extreme z (chi-square > 80), as munge_sumstats does
    return d[["SNP", "Z"]].assign(N=n)


a = munge(adhd_file, 38691 + 186843)
b = munge(asd_file, 18381 + 27969)
m = ld.merge(a, on="SNP").merge(b, on="SNP", suffixes=("_adhd", "_asd")).sort_values(["CHR", "BP"]).reset_index(drop=True)
print(f"SNPs in the regression: {len(m):,}  (M = {M:,.0f})")
l = m.L2.clip(lower=1).values
blocks = np.array_split(np.arange(len(m)), N_BLOCKS)


def wls(y, x, w):		# weighted least squares with an intercept; returns (intercept, slope)
    X = np.column_stack([np.ones_like(x), x]) * np.sqrt(w)[:, None]
    return np.linalg.lstsq(X, y * np.sqrt(w), rcond=None)[0]


def fit(idx):		# two-step weights: a first fit gives h2, which sets the heteroskedasticity weights for the final fit
    za, zb, na, nb, li = m.Z_adhd.values[idx], m.Z_asd.values[idx], m.N_adhd.values[idx], m.N_asd.values[idx], l[idx]
    res = {}
    for key, y, n in [("adhd", za ** 2, na), ("asd", zb ** 2, nb)]:
        c0, s0 = wls(y, li, 1 / li)
        h2 = max(min(s0 * M / n.mean(), 1), 0)
        c, s = wls(y, li, 1 / (li * (c0 + n.mean() * h2 * li / M) ** 2))
        res[key] = (c, s * M / n.mean())
    ca, ha = res["adhd"]; cb, hb = res["asd"]
    nab = np.sqrt(na.mean() * nb.mean())
    y = za * zb
    c0, s0 = wls(y, li, 1 / li)
    va = ca + na.mean() * ha * li / M; vb = cb + nb.mean() * hb * li / M; cov = c0 + s0 * li
    c, s = wls(y, li, 1 / (li * (va * vb + cov ** 2)))
    gcov = s * M / nab
    return np.array([ha, hb, gcov, gcov / np.sqrt(ha * hb), ca, cb, c])


full = fit(np.arange(len(m)))
jk = np.array([fit(np.setdiff1d(np.arange(len(m)), blk)) for blk in blocks])		# leave one block out at a time
pseudo = N_BLOCKS * full - (N_BLOCKS - 1) * jk
se = np.sqrt(np.var(pseudo, axis=0, ddof=1) / N_BLOCKS)
names = ["h2 ADHD (observed scale)", "h2 autism (observed scale)", "genetic covariance", "genetic correlation rg",
         "intercept ADHD", "intercept autism", "cross-trait intercept"]
from scipy import stats
res = pd.DataFrame({"estimate": full.round(4), "SE": se.round(4)}, index=names)
res.loc["genetic correlation rg", "p"] = 2 * stats.norm.sf(abs(full[3] / se[3]))
res.loc["SNPs", "estimate"] = len(m)
print(res.to_string())
res.to_csv(f"{out}/ldsc_rg.tsv", sep="\t")
