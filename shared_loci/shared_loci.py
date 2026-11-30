"""Shared risk loci for ADHD and autism from public GWAS summary statistics.

ADHD : Demontis 2023 (iPSYCH + deCODE + PGC), 38,691 cases, 186,843 controls, hg19
ASD  : Grove 2019 (iPSYCH + PGC),            18,381 cases,  27,969 controls, hg19
Run  : python shared_loci.py <adhd.gz> <asd.gz> <out_dir>
The raw files are public but may not be re-posted, so they are not kept in this folder.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats

adhd_file, asd_file, out = sys.argv[1], sys.argv[2], sys.argv[3]
GW = 5e-8            # genome-wide significance
WINDOW = 500_000     # loci closer than this (either side) are one locus

# ---- 1. Load and clean --------------------------------------------------------
adhd = pd.read_csv(adhd_file, sep=r"\s+", usecols=["CHR", "SNP", "BP", "A1", "A2", "INFO", "OR", "SE", "P"])
asd = pd.read_csv(asd_file, sep=r"\s+", usecols=["SNP", "A1", "A2", "INFO", "OR", "SE", "P"])
n_start = (len(adhd), len(asd))
adhd = adhd[(adhd.INFO > 0.8) & (adhd.SE > 0)]
asd = asd[(asd.INFO > 0.8) & (asd.SE > 0)]

# ---- 2. Put both studies on the same allele ------------------------------------
m = adhd.merge(asd, on="SNP", suffixes=("_adhd", "_asd"))
same = (m.A1_adhd == m.A1_asd) & (m.A2_adhd == m.A2_asd)
flip = (m.A1_adhd == m.A2_asd) & (m.A2_adhd == m.A1_asd)
palin = m.A1_adhd.isin(["A", "T"]) & m.A2_adhd.isin(["A", "T"]) | m.A1_adhd.isin(["C", "G"]) & m.A2_adhd.isin(["C", "G"])
m = m[(same | flip) & ~palin].copy()          # drop allele mismatches and A/T, C/G SNPs (strand unclear)
m["z_adhd"] = np.log(m.OR_adhd) / m.SE_adhd
m["z_asd"] = np.log(m.OR_asd) / m.SE_asd
m.loc[(m.A1_adhd == m.A2_asd), "z_asd"] *= -1  # flipped alleles: reverse the autism effect
print(f"SNPs: ADHD {n_start[0]:,}, ASD {n_start[1]:,}; shared after cleaning {len(m):,}")

# ---- 3. Find loci (greedy distance clumping, MHC treated as one locus) ----------
def loci(df, pcol, thresh):
    df = df[df[pcol] < thresh].sort_values(pcol)
    leads = []
    for _, r in df.iterrows():
        near = [l for l in leads if l["CHR"] == r.CHR and abs(l["BP"] - r.BP) < WINDOW]
        mhc = r.CHR == 6 and 25e6 < r.BP < 34e6 and any(l["CHR"] == 6 and 25e6 < l["BP"] < 34e6 for l in leads)
        if not near and not mhc:
            leads.append({"CHR": r.CHR, "BP": r.BP, "SNP": r.SNP, pcol: r[pcol]})
    return pd.DataFrame(leads)

lead_adhd = loci(m, "P_adhd", GW)
lead_asd = loci(m, "P_asd", GW)
print(f"genome-wide significant loci (in shared SNP set): ADHD {len(lead_adhd)}, ASD {len(lead_asd)}")

# ---- 4. For each lead locus, look at the other disorder in the same window ------
def look_up(leads, own, other):
    rows = []
    for _, l in leads.iterrows():
        w = m[(m.CHR == l.CHR) & (abs(m.BP - l.BP) < WINDOW)]
        best = w.loc[w[f"P_{other}"].idxmin()]       # strongest signal for the other disorder here
        here = m[m.SNP == l.SNP].iloc[0]             # the lead SNP itself
        rows.append({"locus_CHR": l.CHR, "lead_SNP": l.SNP, "lead_BP": l.BP,
                     f"P_{own}": l[f"P_{own}"],
                     f"P_{other}_at_lead": here[f"P_{other}"],
                     "same_direction_at_lead": np.sign(here.z_adhd) == np.sign(here.z_asd),
                     f"best_P_{other}_in_window": best[f"P_{other}"], f"best_{other}_SNP": best.SNP})
    return pd.DataFrame(rows)

adhd_look = look_up(lead_adhd, "adhd", "asd")
asd_look = look_up(lead_asd, "asd", "adhd")
adhd_look.to_csv(f"{out}/adhd_loci_in_autism.tsv", sep="\t", index=False)
asd_look.to_csv(f"{out}/autism_loci_in_adhd.tsv", sep="\t", index=False)

# Replication threshold: Bonferroni over the number of loci checked
n_checked = len(lead_adhd) + len(lead_asd)
alpha = 0.05 / n_checked
shared_a = adhd_look[(adhd_look.P_asd_at_lead < alpha) & adhd_look.same_direction_at_lead]
shared_b = asd_look[(asd_look.P_adhd_at_lead < alpha) & asd_look.same_direction_at_lead]
print(f"replication threshold p < {alpha:.4f} at the lead SNP, same direction")
print(f"ADHD loci that also show in autism: {len(shared_a)} of {len(lead_adhd)}")
print(f"autism loci that also show in ADHD: {len(shared_b)} of {len(lead_asd)}")

# Loci where BOTH disorders are suggestive (p < 1e-5) in the same window
both = m[(m.P_adhd < 1e-5) & (m.P_asd < 1e-5)].sort_values("P_adhd")
both_loci = []
for _, r in both.iterrows():
    if not any(l["CHR"] == r.CHR and abs(l["BP"] - r.BP) < WINDOW for l in both_loci):
        both_loci.append({"CHR": r.CHR, "BP": r.BP, "SNP": r.SNP, "P_adhd": r.P_adhd, "P_asd": r.P_asd,
                          "same_direction": np.sign(r.z_adhd) == np.sign(r.z_asd)})
pd.DataFrame(both_loci).to_csv(f"{out}/loci_suggestive_in_both.tsv", sep="\t", index=False)
print(f"loci with p < 1e-5 in BOTH disorders: {len(both_loci)}, same direction in "
      f"{sum(l['same_direction'] for l in both_loci)}")

# ---- 5. Overall agreement: do ADHD's strongest SNPs point the same way in autism? ---
top = loci(m, "P_adhd", 1e-4)                       # one SNP per locus, so SNPs are roughly independent
top = top.merge(m[["SNP", "z_adhd", "z_asd"]], on="SNP")
agree = int((np.sign(top.z_adhd) == np.sign(top.z_asd)).sum())
p_sign = stats.binomtest(agree, len(top), 0.5, alternative="greater").pvalue
print(f"ADHD loci with p < 1e-4: {len(top)}; same direction in autism: {agree} ({agree/len(top):.0%}), sign test p = {p_sign:.2g}")
top[["CHR", "BP", "SNP", "P_adhd", "z_adhd", "z_asd"]].to_csv(f"{out}/adhd_top_loci_direction.tsv", sep="\t", index=False)
