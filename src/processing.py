import numpy as np
import pandas as pd


def wmean(x, w):		# weighted instead of plain average, because the survey over-samples some groups
    x = np.asarray(x, dtype=float)
    w = np.asarray(w, dtype=float)
    return np.sum(x * w) / np.sum(w)


def strat_boot_values(data, stat, B=400, seed=1):		# one function that returns every resampled estimate instead of only the interval, so the interval, the standard error and the p-value all come from the same resamples
    rng = np.random.default_rng(seed)		# fixed seed instead of random, so every run gives the same numbers
    groups = [g.index.values for _, g in data.groupby("stratum")]		# resample inside each stratum instead of across all children, to copy how the survey was sampled
    est = []
    for _ in range(B):
        take = np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in groups])		# with replacement, which is what a bootstrap needs
        est.append(stat(data.loc[take]))
    return np.array(est)


def strat_boot(data, stat, B=400, seed=1):		# bootstrap instead of a formula, because the formula assumes a simple random sample and Python has no survey package
    return np.nanpercentile(strat_boot_values(data, stat, B, seed), [2.5, 97.5])		# middle 95% of the estimates instead of a formula, so no bell shape is assumed


def weighted_or(d, a="ASD", b="ADHD"):		# odds ratio instead of a difference, because it is the same whichever condition you start from
    w = d.fwc.values
    x, y = d[a].values, d[b].values
    n11 = w[(x == 1) & (y == 1)].sum()		# weighted counts instead of raw counts, so the result describes US children
    n10 = w[(x == 1) & (y == 0)].sum()
    n01 = w[(x == 0) & (y == 1)].sum()
    n00 = w[(x == 0) & (y == 0)].sum()
    return n11 * n00 / (n10 * n01)


def unweighted_or(d, a="ASD", b="ADHD"):		# kept only to show how much the weights change the odds ratio
    ct = pd.crosstab(d[a], d[b]).values
    return ct[1, 1] * ct[0, 0] / (ct[1, 0] * ct[0, 1])


def group_table(base):
    n = base.group.value_counts().reindex(["Neither", "ADHD only", "Both", "Autism only"])		# fixed order instead of by size, so the table reads the same every run
    return pd.DataFrame({"children": n, "share %": (100 * n / n.sum()).round(1)})		# raw counts instead of weighted, because the group step asks how many children are in the sample


def prevalence_table(base, B=400):
    rows = []
    for label, col in [("Autism", "ASD"), ("ADHD", "ADHD"), ("Both", "both")]:
        point = 100 * wmean(base[col], base.fwc)
        lo, hi = strat_boot(base, lambda d, c=col: 100 * wmean(d[c], d.fwc), B=B)		# c=col so each loop keeps its own column, otherwise Python uses the last one
        rows.append((label, round(100 * base[col].mean(), 2), round(point, 2), round(lo, 2), round(hi, 2)))		# both numbers shown instead of only the weighted one, so the effect of the weights is visible
    return pd.DataFrame(rows, columns=["condition", "unweighted %", "weighted %", "CI low", "CI high"])


def conditional_probs(base):
    a, h = base[base.ASD == 1], base[base.ADHD == 1]
    return pd.Series({
        "P(ADHD | autism), unweighted": a.ADHD.mean(),		# both directions instead of one, because they differ and one alone would mislead
        "P(ADHD | autism), weighted": wmean(a.ADHD, a.fwc),
        "P(autism | ADHD), unweighted": h.ASD.mean(),
        "P(autism | ADHD), weighted": wmean(h.ASD, h.fwc),
    }).round(3)
