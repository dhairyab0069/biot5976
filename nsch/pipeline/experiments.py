import numpy as np
import pandas as pd
from processing import (group_table, prevalence_table, weighted_or, unweighted_or,
                        strat_boot, conditional_probs, wmean)


def week1(base):
    return group_table(base)


def week2(base, B=400):
    prev = prevalence_table(base, B=B)
    o = weighted_or(base)
    lo, hi = strat_boot(base, weighted_or, B=B)		# same bootstrap as the prevalences instead of a new method, so the intervals compare fairly
    odds = pd.Series({"weighted OR": round(o, 2), "CI low": round(lo, 2), "CI high": round(hi, 2),
                      "unweighted OR": round(unweighted_or(base), 2)})
    return prev, odds, conditional_probs(base)


def sensitivity_current(base, B=200):		# test the lifetime choice with data instead of only defending it in words
    cur = base.dropna(subset=["ASD_now", "ADHD_now"]).copy().reset_index(drop=True)		# leave out the few children with no current answer instead of guessing
    cur["cur_both"] = ((cur.ASD_now == 1) & (cur.ADHD_now == 1)).astype(float)
    o = weighted_or(cur, "ASD_now", "ADHD_now")		# same function with other columns instead of new code, so only the definition changes
    lo, hi = strat_boot(cur, lambda d: weighted_or(d, "ASD_now", "ADHD_now"), B=B)		# 200 instead of 400 resamples, because this is a side check
    return pd.Series({
        "children": len(cur),
        "autism weighted %": round(100 * wmean(cur.ASD_now, cur.fwc), 2),
        "ADHD weighted %": round(100 * wmean(cur.ADHD_now, cur.fwc), 2),
        "both weighted %": round(100 * wmean(cur.cur_both, cur.fwc), 2),
        "weighted OR": round(o, 2), "OR CI low": round(lo, 2), "OR CI high": round(hi, 2)})


def or_test(base, B=2000, seed=1):		# the odds ratio alone does not say if the link is real, so this adds the log odds ratio, its standard error, z and the p-value
    from scipy import stats
    from processing import strat_boot_values
    rows = {}
    for label, a, b, d in [("lifetime (main)", "ASD", "ADHD", base),
                           ("current (check)", "ASD_now", "ADHD_now", base.dropna(subset=["ASD_now", "ADHD_now"]).reset_index(drop=True))]:
        o = weighted_or(d, a, b)
        log_o = np.log(o)
        vals = np.log(strat_boot_values(d, lambda x: weighted_or(x, a, b), B=B, seed=seed))		# the log of every resampled odds ratio, to read the spread on the scale where it is symmetric
        se = vals.std(ddof=1)		# the spread of the resampled values is the standard error, so no formula that assumes a simple random sample is needed
        z = log_o / se
        ct = pd.crosstab(d[a], d[b]).values		# unweighted counts only for the sanity check, because the simple tests cannot use the weights
        n11, n10, n01, n00 = ct[1, 1], ct[1, 0], ct[0, 1], ct[0, 0]
        woolf = np.sqrt(1 / n11 + 1 / n10 + 1 / n01 + 1 / n00)
        rows[label] = pd.Series({
            "children": len(d), "weighted OR": round(o, 3), "log OR": round(log_o, 4),
            "bootstrap resamples": B, "bootstrap SE of log OR": round(se, 4),
            "z = log OR / SE": round(z, 2), "p-value (two-sided, normal)": float(2 * stats.norm.sf(abs(z))),
            "resamples with log OR <= 0": int((vals <= 0).sum()),
            "log OR 95% low": round(np.percentile(vals, 2.5), 4), "log OR 95% high": round(np.percentile(vals, 97.5), 4),
            "OR 95% low": round(float(np.exp(np.percentile(vals, 2.5))), 2), "OR 95% high": round(float(np.exp(np.percentile(vals, 97.5))), 2),
            "unweighted OR": round(unweighted_or(d, a, b), 3), "unweighted log OR": round(float(np.log(unweighted_or(d, a, b))), 4),
            "unweighted SE (Woolf)": round(float(woolf), 4), "unweighted z": round(float(np.log(unweighted_or(d, a, b)) / woolf), 2),
            "unweighted chi-square p": float(stats.chi2_contingency(ct, correction=False)[1]),
            "unweighted Fisher exact p": float(stats.fisher_exact(ct)[1]),
            "n11 both": int(n11), "n10 autism only": int(n10), "n01 ADHD only": int(n01), "n00 neither": int(n00)})
    return pd.DataFrame(rows)
