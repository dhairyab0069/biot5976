import matplotlib
matplotlib.use("Agg")		# write files instead of opening windows, so the pipeline runs without a screen
import matplotlib.pyplot as plt

COLORS = {"Neither": "#8c8c8c", "ADHD only": "#2a78b5", "Autism only": "#d9822b", "Both": "#7a3fa0"}


def scree(var, path):
    fig, ax = plt.subplots(figsize=(5, 3.4))
    ax.bar(var.index, var["variance %"], color="#2a78b5")
    ax.set_ylabel("Variance explained (%)")
    ax.set_title("Scree plot: eight behaviour items")
    for i, v in enumerate(var["variance %"]):
        ax.text(i, v + 0.8, f"{v:.1f}", ha="center", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def centroids(s, cent, path):
    fig, ax = plt.subplots(figsize=(5.6, 4))
    for g, c in COLORS.items():		# a light cloud of children behind the group centres, so the spread is visible and not only the averages
        d = s[s.group == g].sample(min(1500, (s.group == g).sum()), random_state=1)
        ax.scatter(d.PC1, d.PC2, s=4, alpha=0.12, color=c, linewidths=0)
    for g, r in cent.iterrows():
        ax.scatter(r.PC1, r.PC2, s=140, color=COLORS[g], edgecolor="black", zorder=3, label=f"{g} (n={int(r.children):,})")
    ax.axhline(0, color="#cccccc", lw=0.8); ax.axvline(0, color="#cccccc", lw=0.8)
    ax.set_xlabel("PC1: overall difficulty"); ax.set_ylabel("PC2: bullying vs school effort")
    ax.set_title("Group centres on the first two components")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def forest(rows, path):		# one picture with every odds ratio, so the reader sees at a glance that no check moves the answer much
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    y = list(range(len(rows)))[::-1]
    for yi, (label, o, lo, hi, main) in zip(y, rows):
        ax.plot([lo, hi], [yi, yi], color="#2a78b5" if not main else "#7a3fa0", lw=2)
        ax.scatter(o, yi, s=70 if main else 40, color="#2a78b5" if not main else "#7a3fa0", zorder=3, marker="D" if main else "o")
        ax.text(20.5, yi, f"{o:.2f} ({lo:.2f}-{hi:.2f})", va="center", fontsize=8)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=8.5)
    ax.axvline(1, color="#999999", lw=0.8, ls="--")
    ax.set_xscale("log"); ax.set_xticks([1, 2, 5, 10, 15]); ax.set_xticklabels(["1", "2", "5", "10", "15"])
    ax.set_xlim(0.9, 19); ax.set_xlabel("Odds ratio for ADHD given autism (log scale, 95% interval)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.subplots_adjust(right=0.78); fig.savefig(path, dpi=200); plt.close(fig)


def phenotype_profile(tab, path):		# share of each group with each other diagnosis, so the groups' profiles can be compared side by side
    import numpy as np
    groups = ["Neither", "ADHD only", "Autism only", "Both"]
    conds = list(tab.index)
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    x = np.arange(len(conds)); w = 0.2
    for i, g in enumerate(groups):
        ax.bar(x + (i - 1.5) * w, tab[f"{g} %"], w, color=COLORS[g], label=g)
    ax.set_xticks(x); ax.set_xticklabels([c.replace(" (control)", "\n(control)").replace(" ", "\n", 1) for c in conds], fontsize=7.5)
    ax.set_ylabel("Children with the condition (weighted %)")
    ax.legend(fontsize=8, frameon=False, ncol=4, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)
