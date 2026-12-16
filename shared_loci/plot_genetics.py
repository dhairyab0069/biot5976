"""Figures for the genetic study: ADHD vs autism effects at ADHD's strongest loci, and the genetic correlation on a 0-to-1 scale.
Run  : python plot_genetics.py results
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

res = sys.argv[1]
SHARED = {"rs4916723": "chr5", "rs77960": "chr5", "rs6082363": "chr20"}		# the 3 ADHD loci that also reach the corrected threshold in autism

d = pd.read_csv(f"{res}/adhd_top_loci_direction.tsv", sep="\t")
same = (d.z_adhd * d.z_asd) > 0
fig, ax = plt.subplots(figsize=(5.4, 4.2))
ax.scatter(d.z_adhd[same], d.z_asd[same], s=10, alpha=0.55, color="#7a3fa0", label=f"same direction ({same.mean():.0%})", linewidths=0)
ax.scatter(d.z_adhd[~same], d.z_asd[~same], s=10, alpha=0.55, color="#9aa6b6", label=f"opposite direction ({(~same).mean():.0%})", linewidths=0)
for _, r in d[d.SNP.isin(SHARED)].iterrows():		# label the shared loci
    ax.scatter(r.z_adhd, r.z_asd, s=60, facecolor="none", edgecolor="black", linewidths=1.2)
    ax.annotate(f"{SHARED[r.SNP]} {r.SNP}", (r.z_adhd, r.z_asd), xytext=(6, 4), textcoords="offset points", fontsize=8)
ax.axhline(0, color="#cccccc", lw=0.8); ax.axvline(0, color="#cccccc", lw=0.8)
ax.set_xlabel("ADHD effect (z, Demontis 2023)"); ax.set_ylabel("Autism effect at the same SNP (z, Grove 2019)")
ax.set_title(f"ADHD’s {len(d)} strongest loci (p < 10⁻⁴) in autism", fontsize=11)
ax.legend(fontsize=8, frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(f"{res}/fig_effect_direction.png", dpi=200); plt.close(fig)

rg = pd.read_csv(f"{res}/ldsc_rg.tsv", sep="\t", index_col=0).loc["genetic correlation rg"]
est, se = float(rg.estimate), float(rg.SE)
fig, ax = plt.subplots(figsize=(6.4, 1.9))
ax.plot([0, 1], [0, 0], color="#c9ced6", lw=6, solid_capstyle="round")
for x, lab in [(0, "0\nunrelated"), (1, "1\nidentical")]:
    ax.text(x, -0.32, lab, ha="center", va="top", fontsize=9.5, color="#5f636e")
ax.errorbar(est, 0, xerr=1.96 * se, fmt="o", ms=11, color="#7a3fa0", ecolor="#7a3fa0", elinewidth=3, capsize=6, zorder=3)
ax.text(est, 0.32, f"This study: rg = {est:.2f} (95% CI {est - 1.96 * se:.2f}–{est + 1.96 * se:.2f})", ha="center", fontsize=10.5, fontweight="bold", color="#7a3fa0")
ax.plot(0.36, 0, marker="v", ms=10, color="#1f3a5f", zorder=4, linestyle="none")
ax.text(0.36, -0.32, "Grove 2019\n0.36", ha="center", va="top", fontsize=9, color="#1f3a5f")
ax.set_xlim(-0.08, 1.08); ax.set_ylim(-0.85, 0.6); ax.axis("off")
fig.tight_layout(); fig.savefig(f"{res}/fig_rg_scale.png", dpi=200); plt.close(fig)
