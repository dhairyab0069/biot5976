from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.optimize import brentq

RES = Path(__file__).resolve().parent.parent / "results"


def lens(r1, r2, d):		# area shared by two circles of radius r1 and r2 whose centres are d apart
    a = r1**2 * np.arccos((d**2 + r1**2 - r2**2) / (2 * d * r1)) + r2**2 * np.arccos((d**2 + r2**2 - r1**2) / (2 * d * r2))
    return a - 0.5 * np.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))


def euler():		# overlap of autism and ADHD drawn to scale from the weighted prevalence
    prev = pd.read_csv(RES / "week2_prevalence.csv", index_col=0)["weighted %"]
    asd, adhd, both = prev["Autism"], prev["ADHD"], prev["Both"]
    r1, r2 = np.sqrt(asd / np.pi), np.sqrt(adhd / np.pi)
    d = brentq(lambda x: lens(r1, r2, x) - both, abs(r1 - r2) + 1e-6, r1 + r2 - 1e-6)
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    ax.add_patch(Circle((0, 0), r1, color="#d9822b", alpha=0.55, lw=0))
    ax.add_patch(Circle((d, 0), r2, color="#2a78b5", alpha=0.45, lw=0))
    ax.text(-r1 * 0.45, 0, f"Autism only\n{asd - both:.2f}%", ha="center", va="center", fontsize=10)
    ax.text((r1 + d - r2) / 2 + 0.05, 0, f"Both\n{both:.2f}%", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    ax.text(d + r2 * 0.4, 0, f"ADHD only\n{adhd - both:.2f}%", ha="center", va="center", fontsize=10)
    ax.text(-r1 * 0.75, r1 + 0.05, f"Autism {asd:.2f}%", ha="center", fontsize=10, color="#d9822b", fontweight="bold")
    ax.text(d + r2 * 0.3, r2 + 0.12, f"ADHD {adhd:.2f}%", ha="center", fontsize=10, color="#2a78b5", fontweight="bold")
    ax.set_xlim(-r1 - 0.3, d + r2 + 0.3); ax.set_ylim(-r2 - 0.25, r2 + 0.45); ax.set_aspect("equal"); ax.axis("off")
    fig.tight_layout(); fig.savefig(RES / "fig_euler.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    euler()
