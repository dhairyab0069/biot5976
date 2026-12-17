#!/usr/bin/env python3
"""Checks that a rerun reproduced the numbers in the final report.

Reads the tables in results/ and compares each headline number with the value printed in the report.
Run it after scripts/run_all.sh (scripts/reproduce.sh does this for you). It needs only pandas.
Exit code 0 means every number matched; 1 means at least one did not.
"""
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
S, G = ROOT / "results" / "survey", ROOT / "results" / "genetics"


def survey():
    cm = pd.read_csv(S / "comorbidity_measures.csv", index_col=0)
    prev = pd.read_csv(S / "prevalence.csv", index_col=0)
    years = pd.read_csv(S / "replication_by_year.csv", index_col=0)
    sex = pd.read_csv(S / "odds_ratio_by_sex.csv", index_col=0)
    model_a = pd.read_csv(S / "model_a_adjusted.csv", index_col=0)
    groups = pd.read_csv(S / "groups.csv", index_col=0)
    small = pd.read_csv(S / "comorbidity_subsamples.csv", index_col=0)
    return [
        # (what, value from the rerun, value in the report, allowed difference)
        ("Children analysed, 2024", groups["children"].sum(), 50804, 0),
        ("Children with both diagnoses", groups.loc["Both", "children"], 1230, 0),
        ("Autism weighted %", prev.loc["Autism", "weighted %"], 4.26, 0.005),
        ("ADHD weighted %", prev.loc["ADHD", "weighted %"], 10.78, 0.005),
        ("Both weighted %", prev.loc["Both", "weighted %"], 2.02, 0.005),
        ("Observed / expected", cm.loc["Observed / expected co-occurrence", "estimate"], 4.41, 0.005),
        ("Risk ratio", cm.loc["Risk ratio (ADHD | autism vs no autism)", "estimate"], 5.19, 0.005),
        ("Odds ratio", cm.loc["Odds ratio", "estimate"], 8.98, 0.01),
        ("Odds ratio, 95% interval low", cm.loc["Odds ratio", "CI low"], 7.43, 0.005),
        ("Odds ratio, 95% interval high", cm.loc["Odds ratio", "CI high"], 10.80, 0.005),
        ("Yule's Q", cm.loc["Yule's Q", "estimate"], 0.80, 0.005),
        ("Model A adjusted odds ratio", model_a.loc["autism (ever told)", "adjusted OR"], 9.00, 0.005),
        ("Odds ratio, 2022", years.loc[2022, "weighted OR"], 7.38, 0.005),
        ("Odds ratio, 2023", years.loc[2023, "weighted OR"], 10.17, 0.005),
        ("Odds ratio, boys", sex.loc["boys", "weighted OR"], 7.55, 0.005),
        ("Odds ratio, girls", sex.loc["girls", "weighted OR"], 10.47, 0.005),
        ("Median odds ratio, samples of 500", small.loc[500, "median OR"], 9.1, 0.05),
    ]


def genetics():
    rg = pd.read_csv(G / "ldsc_rg.tsv", sep="\t", index_col=0)
    loci = pd.read_csv(G / "adhd_loci_in_autism.tsv", sep="\t")
    top = pd.read_csv(G / "adhd_top_loci_direction.tsv", sep="\t")
    shared = ((loci["P_asd_at_lead"] < 0.05 / 28) & loci["same_direction_at_lead"]).sum()		# the report's rule: Bonferroni over 28 loci, same direction
    same_way = 100 * ((top["z_adhd"] * top["z_asd"]) > 0).mean()
    return [
        ("ADHD loci", len(loci), 26, 0),
        ("ADHD loci also significant in autism", shared, 3, 0),
        ("ADHD's strongest loci", len(top), 545, 0),
        ("% pointing the same way in autism", same_way, 86, 0.5),
        ("Genetic correlation rg", rg.loc["genetic correlation rg", "estimate"], 0.44, 0.005),
        ("rg standard error", rg.loc["genetic correlation rg", "SE"], 0.05, 0.005),
        ("Cross-trait intercept", rg.loc["cross-trait intercept", "estimate"], 0.27, 0.005),
        ("HapMap3 SNPs in LD score regression", rg.loc["SNPs", "estimate"], 1037661, 0),
    ]


def show(x):
    x = float(x)
    return f"{x:,.0f}" if x.is_integer() and abs(x) >= 100 else f"{x:.4g}"


def main():
    failed = 0
    for part, rows in (("Survey (Part 1)", survey), ("Genetics (Part 2)", genetics)):
        print(f"\n{part}")
        try:
            rows = rows()
        except FileNotFoundError as e:
            print(f"  MISSING  {e.filename}: run scripts/run_all.sh first")
            failed += 1
            continue
        for what, got, want, tol in rows:
            ok = abs(float(got) - want) <= tol
            failed += not ok
            print(f"  {'ok  ' if ok else 'DIFF'}  {what:<40} rerun {show(got):>10}   report {show(want):>10}")
    print("\nAll numbers match the report." if not failed else f"\n{failed} number(s) differ from the report.")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
