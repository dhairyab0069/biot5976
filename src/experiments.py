import numpy as np
from cleaning import YES_NO
import pandas as pd
from processing import (group_table, prevalence_table, weighted_or, unweighted_or,
                        strat_boot, conditional_probs, wmean)


def groups(base):
    return group_table(base)


def prevalence_and_odds(base, B=400):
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


ITEMS = {		# the eight behaviour items, with codebook wording, so tables read in words instead of codes
    "k7q82_r": "Cares about doing well in school", "k7q83_r": "Does all required homework",
    "k7q84_r": "Works to finish tasks started", "k7q85_r": "Stays calm when challenged",
    "bullied_r": "Bullied by others", "bully": "Bullies others",
    "makefriend": "Difficulty making friends", "k7q70_r": "Argues too much"}
REVERSE = {"k7q70_r": 5}		# only "argues too much" runs the other way (1 = always argues), so 5 minus the score makes high mean worse like the rest


def pca_sample(base):
    s = base[(base.sc_age_years >= 6) & (base.sc_age_years <= 17)].dropna(subset=list(ITEMS)).copy()		# ages 6 to 17 because the items are only asked of school-age children; complete answers instead of filling gaps, since PCA cannot use missing values
    for c, top in REVERSE.items():
        s[c] = top - s[c]
    return s.reset_index(drop=True)


def behaviour_pca(base):
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    s = pca_sample(base)
    X = StandardScaler().fit_transform(s[list(ITEMS)])		# standardise instead of raw scores, because the items use 3, 4 and 5 point scales
    pca = PCA().fit(X)		# PCA never sees the diagnoses, so any group split it shows comes from the behaviour answers alone
    scores = pca.transform(X)[:, :2]
    s["PC1"], s["PC2"] = scores[:, 0], scores[:, 1]
    sample = pd.DataFrame({"children": s.group.value_counts()}).assign(**{"share %": lambda t: (100 * t.children / t.children.sum()).round(1)})
    sample.loc["lost (age or missing item)"] = [len(base) - len(s), np.nan]
    var = pd.DataFrame({"variance %": (100 * pca.explained_variance_ratio_).round(1)}, index=[f"PC{i+1}" for i in range(len(ITEMS))])
    load = pd.DataFrame(pca.components_[:2].T, index=[ITEMS[c] for c in ITEMS], columns=["PC1", "PC2"]).round(2)
    cent = s.groupby("group")[["PC1", "PC2"]].mean().round(2).loc[["Neither", "ADHD only", "Autism only", "Both"]]
    cent["children"] = s.group.value_counts()
    recode = pd.DataFrame({"item": list(ITEMS.values()), "scale": ["1 always to 4 never"] * 4 + ["1 never to 5 almost every day"] * 2 + ["1 none to 3 a lot", "1 always to 4 never"],
                           "reversed": ["yes" if c in REVERSE else "no" for c in ITEMS]}, index=list(ITEMS))
    return s, sample, var, load, cent, recode


def pca_no_reverse_check(base):		# test the guide's warning with data: does skipping the reversal change the PCA?
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler
    s = pca_sample(base)
    s["k7q70_r"] = 5 - s["k7q70_r"]		# undo the reversal
    pca = PCA(n_components=2).fit(StandardScaler().fit_transform(s[list(ITEMS)]))
    return pd.Series({"PC1 variance %": round(100 * pca.explained_variance_ratio_[0], 1),
                      "PC2 variance %": round(100 * pca.explained_variance_ratio_[1], 1),
                      "argues-too-much PC1 loading": round(float(pca.components_[0][list(ITEMS).index("k7q70_r")] * np.sign(pca.components_[0].sum())), 2)})


COVARS = ["age", "female", "edu_hs", "edu_more"]		# age, sex and parent education, the confounders the guide names; education as two dummies against "less than high school"


def add_covars(d):
    d = d.copy()
    d["age"] = d["sc_age_years"]
    d["female"] = (d["sc_sex"] == 2).astype(float).where(d["sc_sex"].isin([1, 2]))		# refused or missing sex stays missing instead of counted as male
    d["edu_hs"] = (d["higrade"] == 2).astype(float).where(d["higrade"].isin([1, 2, 3]))
    d["edu_more"] = (d["higrade"] == 3).astype(float).where(d["higrade"].isin([1, 2, 3]))
    return d


def wlogit(d, y, xs):		# weighted logistic regression; weights scaled to mean 1 so the point estimate uses the survey weights without inflating the sample size
    import statsmodels.api as sm
    w = d["fwc"] / d["fwc"].mean()
    fit = sm.GLM(d[y], sm.add_constant(d[xs]), family=sm.families.Binomial(), var_weights=w).fit()
    return fit.params


def model_a(base, B=200):		# Model A: does the autism to ADHD link survive adjusting for age, sex and parent education?
    d = add_covars(base).dropna(subset=COVARS).reset_index(drop=True)
    est = np.exp(wlogit(d, "ADHD", ["ASD"] + COVARS))
    from processing import strat_boot_values
    boot = np.exp(strat_boot_values(d, lambda x: wlogit(x, "ADHD", ["ASD"] + COVARS).values, B=B))		# same stratified bootstrap as the prevalence step, so the intervals respect the survey design in the same way
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    names = {"const": "intercept", "ASD": "autism (ever told)", "age": "age (per year)", "female": "female vs male",
             "edu_hs": "parent: high school vs less", "edu_more": "parent: more than high school vs less"}
    out = pd.DataFrame({"adjusted OR": est.round(2), "CI low": np.round(lo, 2), "CI high": np.round(hi, 2)})
    out.index = [names[i] for i in out.index]
    out.loc["children in model"] = [len(d), np.nan, np.nan]
    return out.drop("intercept")


def model_b(base, B=200):		# Model B: among children with autism now, is ADHD a marker of more severe autism?
    d = add_covars(base)
    d = d[(d["ASD_now"] == 1) & d["k2q35c"].isin([1, 2, 3])].dropna(subset=COVARS).copy()		# severity is only asked when the child currently has autism
    d["mod_severe"] = (d["k2q35c"] >= 2).astype(float)		# moderate or severe vs mild, because only about one in ten is severe and a three-level model would be thin
    d = d.reset_index(drop=True)
    sev = d.groupby("ADHD").apply(lambda g: pd.Series({"children": len(g), "weighted % moderate or severe": round(100 * wmean(g.mod_severe, g.fwc), 1)}))
    sev.index = ["autism, no ADHD", "autism + ADHD"]
    est = np.exp(wlogit(d, "mod_severe", ["ADHD"] + COVARS))
    from processing import strat_boot_values
    boot = np.exp(strat_boot_values(d, lambda x: wlogit(x, "mod_severe", ["ADHD"] + COVARS).values, B=B))
    lo, hi = np.percentile(boot[:, 1], [2.5, 97.5])
    sev["adjusted OR (ADHD)"] = [np.nan, round(est["ADHD"], 2)]
    sev["CI low"] = [np.nan, round(lo, 2)]
    sev["CI high"] = [np.nan, round(hi, 2)]
    return sev


def replication(paths, B=200):		# extension: the same weighted odds ratio in the 2022 and 2023 surveys, to see if 2024 is a one-year result
    import cleaning
    rows = {}
    for year, p in paths.items():
        raw = pd.read_stata(p, convert_categoricals=False, columns=["k2q35a", "k2q35b", "k2q31a", "k2q31b", "fwc", "stratum"])
        raw["stratum"] = pd.factorize(raw["stratum"].astype(str))[0]		# stratum is stored as text in some years, so turn it into group numbers
        d = cleaning.build_base(raw)
        lo, hi = strat_boot(d, weighted_or, B=B)
        rows[year] = pd.Series({"children": len(d), "autism %": round(100 * wmean(d.ASD, d.fwc), 2), "ADHD %": round(100 * wmean(d.ADHD, d.fwc), 2),
                                "weighted OR": round(weighted_or(d), 2), "CI low": round(lo, 2), "CI high": round(hi, 2)})
    return pd.DataFrame(rows).T


def by_sex(base, B=200):		# extension: the odds ratio separately for boys and girls, since autism and ADHD are both diagnosed more in boys
    rows = {}
    for label, code in [("boys", 1), ("girls", 2)]:
        d = base[base["sc_sex"] == code].reset_index(drop=True)
        lo, hi = strat_boot(d, weighted_or, B=B)
        rows[label] = pd.Series({"children": len(d), "autism %": round(100 * wmean(d.ASD, d.fwc), 2), "ADHD %": round(100 * wmean(d.ADHD, d.fwc), 2),
                                 "weighted OR": round(weighted_or(d), 2), "CI low": round(lo, 2), "CI high": round(hi, 2)})
    return pd.DataFrame(rows).T


CONDITIONS = {		# other parent-reported diagnoses, each "ever told" yes/no like autism and ADHD; asthma is a negative control with no expected link
    "k2q30a": "Learning disability", "k2q60a": "Intellectual disability", "k2q36a": "Developmental delay",
    "k2q37a": "Speech disorder", "k2q34a": "Behaviour problems", "k2q33a": "Anxiety", "k2q32a": "Depression",
    "k2q38a": "Tourette syndrome", "k2q40a": "Asthma (control)"}
CASES = ["ADHD only", "Autism only", "Both"]


def phenotype_table(base, B=200):		# lookup table: how much more common is each other condition in each group than in Neither?
    from processing import strat_boot
    rows = []
    for col, name in CONDITIONS.items():
        d = base.assign(y=base[col].map(YES_NO)).dropna(subset=["y"])
        row = {"condition": name, "Neither %": round(100 * wmean(d.y[d.group == "Neither"], d.fwc[d.group == "Neither"]), 1)}
        for g in CASES:
            sub = d[d.group.isin(["Neither", g])].assign(case=lambda x: (x.group == g).astype(float)).reset_index(drop=True)
            row[f"{g} %"] = round(100 * wmean(sub.y[sub.case == 1], sub.fwc[sub.case == 1]), 1)
            o = weighted_or(sub, "case", "y")
            lo, hi = strat_boot(sub, lambda x: weighted_or(x, "case", "y"), B=B)
            row[f"{g} OR"] = f"{o:.1f} ({lo:.1f}-{hi:.1f})"
        rows.append(row)
    return pd.DataFrame(rows).set_index("condition")


def match_cells(d):		# exact-matching cell: same age in years, sex, parent education and poverty band
    d = add_covars(d)
    pov = pd.cut(d["fpl_i1"], [0, 99.99, 199.99, 399.99, 1e9], labels=["<100", "100-199", "200-399", "400+"])		# federal poverty level bands, the usual NSCH grouping
    return d.assign(cell=d["age"].astype(int).astype(str) + "_" + d["sc_sex"].astype(int).astype(str) + "_" + d["higrade"].astype(int).astype(str) + "_" + pov.astype(str))


def matched_effect(d, case, control, y):		# average case-minus-matched-control difference, using only cells that contain both
    c = d[d.group == case]; k = d[d.group == control]
    km = k.groupby("cell").apply(lambda g: np.average(g[y], weights=g.fwc), include_groups=False)
    c = c[c.cell.isin(km.index)]
    return np.average(c[y].values - km.loc[c.cell].values, weights=c.fwc), len(c), len(c) / (d.group == case).sum()


def matched_design(base, s, B=200, seed=1):		# matched-control design: does each group still differ from Neither once age, sex, education and income are held equal?
    d = match_cells(s.merge(base[["fpl_i1"]], left_on=s.index, right_index=True, how="left") if "fpl_i1" not in s else s)
    for col, name in [("k2q30a", "learning"), ("k2q33a", "anxiety")]:
        d[name] = d[col].map(YES_NO)
    d = d.dropna(subset=["learning", "anxiety"]).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    groups = [g.index.values for _, g in d.groupby("stratum")]
    rows = []
    for case, control in [("ADHD only", "Neither"), ("Autism only", "Neither"), ("Both", "Neither"), ("Both", "ADHD only"), ("Both", "Autism only"), ("Autism only", "ADHD only")]:
        for y, label in [("PC1", "PC1 (difficulty)"), ("PC2", "PC2 (peer vs school)"), ("learning", "learning disability (share)"), ("anxiety", "anxiety (share)")]:
            est, n, frac = matched_effect(d, case, control, y)
            boot = []
            for _ in range(B):
                take = np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in groups])
                boot.append(matched_effect(d.loc[take], case, control, y)[0])
            lo, hi = np.percentile(boot, [2.5, 97.5])
            rows.append({"comparison": f"{case} vs {control}", "outcome": label, "difference": round(est, 2),
                         "CI low": round(lo, 2), "CI high": round(hi, 2), "cases matched": n, "% of cases matched": round(100 * frac, 1)})
    return pd.DataFrame(rows)


def cdc_check(paths):		# compare my weighted shares with published CDC figures, using their age ranges
    rows = []
    raw = pd.read_stata(paths["2022"], convert_categoricals=False, columns=["k2q35a", "k2q35b", "k2q31a", "k2q31b", "fwc", "stratum", "sc_age_years"])
    raw["stratum"] = pd.factorize(raw["stratum"].astype(str))[0]
    import cleaning
    d = cleaning.build_base(raw)
    a = d[d.sc_age_years >= 3]
    rows.append({"measure": "ADHD ever diagnosed, ages 3-17, 2022", "mine %": round(100 * wmean(a.ADHD, a.fwc), 1), "published %": 11.4, "source": "Danielson et al. 2024 (NSCH 2022)"})
    cur = a.dropna(subset=["ADHD_now"])
    rows.append({"measure": "ADHD current, ages 3-17, 2022", "mine %": round(100 * wmean(cur.ADHD_now, cur.fwc), 1), "published %": 10.5, "source": "Danielson et al. 2024 (NSCH 2022)"})
    e = d[d.sc_age_years == 8]
    rows.append({"measure": "Autism ever diagnosed, age 8, 2022", "mine %": round(100 * wmean(e.ASD, e.fwc), 1), "published %": 3.2, "source": "Shaw et al. 2025, ADDM records review (1 in 31)"})
    return pd.DataFrame(rows).set_index("measure")


def comorbidity_measures(d, a="ASD", b="ADHD"):		# effect sizes for co-occurrence, all from the weighted 2x2 table
    w = d.fwc.values; x, y = d[a].values, d[b].values
    n11 = w[(x == 1) & (y == 1)].sum(); n10 = w[(x == 1) & (y == 0)].sum()
    n01 = w[(x == 0) & (y == 1)].sum(); n00 = w[(x == 0) & (y == 0)].sum(); n = n11 + n10 + n01 + n00
    p_a, p_b, p_ab = (n11 + n10) / n, (n11 + n01) / n, n11 / n
    risk_with, risk_without = n11 / (n11 + n10), n01 / (n01 + n00)
    odds = n11 * n00 / (n10 * n01)
    return np.array([p_ab / (p_a * p_b),		# observed / expected co-occurrence: 1 if the two were unrelated
                     risk_with / risk_without,		# risk ratio: ADHD risk with autism vs without
                     100 * (risk_with - risk_without),		# risk difference in percentage points
                     odds,		# odds ratio
                     (odds - 1) / (odds + 1)])		# Yule's Q: -1 to 1, 0 if unrelated


def comorbidity_table(base, B=2000, seed=1):		# intervals instead of p-values: the result is significant at 5% when the 95% interval excludes "no association"
    from processing import strat_boot_values
    est = comorbidity_measures(base)
    boot = strat_boot_values(base, comorbidity_measures, B=B, seed=seed)
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    null = [1, 1, 0, 1, 0]
    names = ["Observed / expected co-occurrence", "Risk ratio (ADHD | autism vs no autism)", "Risk difference (percentage points)", "Odds ratio", "Yule's Q"]
    return pd.DataFrame({"estimate": est.round(3), "CI low": lo.round(3), "CI high": hi.round(3), "no-association value": null,
                         "interval excludes it": [(l > n0) or (h < n0) for l, h, n0 in zip(lo, hi, null)]}, index=names)


def subsample_check(base, sizes=(200, 500, 1000, 2000, 5000), reps=1000, seed=1):		# does the result need 50,000 children? redo it in small random samples
    from scipy import stats
    rng = np.random.default_rng(seed); rows = []
    for n in sizes:
        ors, ps, sig = [], [], 0
        for _ in range(reps):
            s = base.sample(n, random_state=int(rng.integers(1e9)))
            ct = pd.crosstab(s.ASD, s.ADHD).reindex(index=[0, 1], columns=[0, 1], fill_value=0).values
            if (ct == 0).any(): ps.append(1.0); continue		# no child with one of the combinations: the odds ratio is undefined
            p = stats.fisher_exact(ct)[1]
            ors.append(weighted_or(s)); ps.append(p); sig += p < 0.05
        ors = np.array(ors)
        rows.append({"children": n, "median OR": round(np.median(ors), 2), "middle 95% of ORs": f"{np.percentile(ors, 2.5):.1f}-{np.percentile(ors, 97.5):.1f}",
                     "% of samples with p < 0.05": round(100 * sig / reps, 1), "median p": f"{np.median(ps):.1e}"})		# the p-value shrinks with sample size while the odds ratio stays put
    return pd.DataFrame(rows).set_index("children")


def missing_bounds(raw):		# worst cases for the children with a missing autism or ADHD answer
    asd, adhd, w = raw.k2q35a.map(YES_NO), raw.k2q31a.map(YES_NO), raw.fwc
    def wor(x, y):
        return w[(x == 1) & (y == 1)].sum() * w[(x == 0) & (y == 0)].sum() / (w[(x == 1) & (y == 0)].sum() * w[(x == 0) & (y == 1)].sum())
    cases = [("dropped (main analysis)", None, None), ("missing set to no for both", 0, 0), ("missing set to yes for both", 1, 1),
             ("missing autism yes, ADHD no", 1, 0), ("missing autism no, ADHD yes", 0, 1)]
    return pd.Series({lab: round(wor(asd if fa is None else asd.fillna(fa), adhd if fb is None else adhd.fillna(fb)), 2) for lab, fa, fb in cases}, name="weighted OR")
