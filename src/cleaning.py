from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "nsch" / "nsch_2024e_topical.dta"		# recode in code instead of editing the file, so every step can be rerun and checked
YES_NO = {1: 1, 2: 0}		# 1/2 become 1/0 and other codes are dropped instead of counted as no, because refused or skipped is not a no


def load_raw(path=DATA):
    df = pd.read_stata(path, convert_categoricals=False)		# numbers instead of label text, because the maths needs numbers
    assert df.shape == (51375, 457), f"unexpected file shape {df.shape}"		# stop on a wrong file instead of running quietly on bad data
    return df


def build_base(df):
    d = df.copy()		# copy instead of editing df, so the raw table can be reused
    d["ASD"] = d["k2q35a"].map(YES_NO)		# lifetime instead of current: the question is who has ever carried both diagnoses, and current would drop children who lost the label
    d["ADHD"] = d["k2q31a"].map(YES_NO)		# same lifetime choice for ADHD, so both conditions use one definition
    d["ASD_now"] = np.where(d["k2q35a"] == 1, d["k2q35b"].map(YES_NO), np.where(d["k2q35a"] == 2, 0, np.nan))		# only for the check; ever-told "no" counts as no because "currently has" is only asked when ever-told is yes
    d["ADHD_now"] = np.where(d["k2q31a"] == 1, d["k2q31b"].map(YES_NO), np.where(d["k2q31a"] == 2, 0, np.nan))
    base = d.dropna(subset=["ASD", "ADHD", "fwc", "stratum"]).copy().reset_index(drop=True)		# drop incomplete children instead of filling in answers, because guessing a diagnosis would invent cases; weight and stratum are needed for the weighted maths
    base["group"] = np.select(		# four separate groups instead of two yes/no columns, so Both has its own count
        [(base.ASD == 1) & (base.ADHD == 1), (base.ASD == 1) & (base.ADHD == 0), (base.ASD == 0) & (base.ADHD == 1)],
        ["Both", "Autism only", "ADHD only"], default="Neither")
    base["both"] = ((base.ASD == 1) & (base.ADHD == 1)).astype(float)		# 0/1 so "both" is averaged the same way as the other two
    return base


def missing_report(df, base):
    return pd.Series({
        "rows in file": len(df),
        "missing autism answer": int(df["k2q35a"].map(YES_NO).isna().sum()),		# one line per variable instead of one total, so a reader sees where children were lost
        "missing ADHD answer": int(df["k2q31a"].map(YES_NO).isna().sum()),
        "missing weight": int(df["fwc"].isna().sum()),
        "missing stratum": int(df["stratum"].isna().sum()),
        "rows kept": len(base),
        "rows lost": len(df) - len(base),
    })
