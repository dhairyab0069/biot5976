import warnings
from pathlib import Path
import pandas as pd
import cleaning, experiments, plots

warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)		# hide a harmless speed warning instead of rebuilding the wide survey table
OUT = Path(__file__).resolve().parent.parent / "results"		# save csv files instead of only printing, so every slide number traces to a file
OUT.mkdir(exist_ok=True)


def show(title, obj, name):
    print(f"\n=== {title} ===")
    print(obj.to_string())
    obj.to_csv(OUT / f"{name}.csv")


def main():
    df = cleaning.load_raw()		# one main.py instead of notebook cells, so the whole run repeats in one command
    base = cleaning.build_base(df)
    show("Missing data", cleaning.missing_report(df, base), "missing_data")
    show("Week 1: four groups", experiments.week1(base), "week1_groups")
    prev, odds, cond = experiments.week2(base)
    show("Week 2: weighted prevalence (95% stratified bootstrap)", prev.set_index("condition"), "week2_prevalence")
    show("Week 2: odds ratio", odds, "week2_odds_ratio")
    show("Week 2: conditional probabilities", cond, "week2_conditional")
    show("Week 2: log odds ratio, z-score and p-value (2,000 resamples)", experiments.or_test(base), "week2_odds_ratio_test")		# added after the review: an odds ratio needs a p-value and a cut-off
    show("Sensitivity: current instead of lifetime diagnosis", experiments.sensitivity_current(base), "sensitivity_current")
    s, sample, var, load, cent, recode = experiments.week3(base)
    show("Week 3: recode of the eight items", recode, "week3_recode")
    show("Week 3: sample (ages 6 to 17, all eight items answered)", sample, "week3_sample")
    show("Week 3: variance explained", var, "week3_variance")
    show("Week 3: loadings", load, "week3_loadings")
    show("Week 3: group centres on PC1 and PC2", cent, "week3_centroids")
    show("Week 3: check without the reversal", experiments.week3_no_reverse_check(base), "week3_no_reverse_check")
    plots.scree(var, OUT / "week3_scree.png")
    plots.centroids(s, cent, OUT / "week3_centroids.png")


if __name__ == "__main__":
    main()
