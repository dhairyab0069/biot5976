"""CSGO figures from the All of Us Workbench (run inside the Workbench only).

Every figure shows aggregate numbers only. Counts from 1 to 20 are never drawn: their bar is
left out and labelled "≤20", as the All of Us dissemination policy requires. Distributions are
drawn as box plots without individual outlier points, so no single participant appears.

Use from the CSGO_08 notebook after Cells 1-3 have run:

    from csgo_aou_figures import make_all
    make_all(cases=cases, rna_ids=rna_ids, prot_ids=prot_ids, con=con,
             rna_meta=meta, prot_manifest=man, genes_file="expression_genes_all.tsv")
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = Path("figures_aou")
DISORDERS = ["ADHD", "Autism", "Dyslexia", "Dysgraphia"]
COLOR = {"ADHD": "#2a78d6", "Autism": "#eb6834", "Dyslexia": "#1baf7a", "Dysgraphia": "#8a8985",
         "Controls": "#52514e"}
DATA_COLOR = {"RNA-seq": "#2a78d6", "Proteomics": "#eb6834"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams.update({"figure.dpi": 130, "savefig.dpi": 200, "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.titleweight": "bold", "axes.titlesize": 10, "axes.titlelocation": "left"})


def small(n):
    return 0 < int(n) <= 20


def label(n):
    return "≤20" if small(n) else f"{int(n):,}"


def _save(fig, name):
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{name}.png"
    fig.savefig(path, bbox_inches="tight")
    plt.show()
    print("saved", path)


def _bars(ax, x, values, color, width=0.8, offset=0.0):
    """Bars for safe counts; suppressed counts get no bar, only a '≤20' label at the baseline."""
    for xi, v in zip(x, values):
        if small(v):
            ax.text(xi + offset, 1, "≤20", ha="center", va="bottom", fontsize=7.5, color=MUTED)
        elif v > 0:
            ax.bar(xi + offset, v, width, color=color, edgecolor="white", linewidth=1.5)
            ax.text(xi + offset, v * 1.08, label(v), ha="center", va="bottom", fontsize=7.5, color=INK)


def fig_case_counts(cases):
    """Participants with each disorder code in the CDR (log scale)."""
    n = [len(cases[d]) for d in DISORDERS]
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    x = np.arange(len(DISORDERS))
    for xi, d, v in zip(x, DISORDERS, n):
        _bars(ax, [xi], [v], COLOR[d], width=0.6)
    ax.set_yscale("log")
    ax.set_ylim(1, max(n) * 4)
    ax.set_xticks(x, DISORDERS)
    ax.set_ylabel("Participants (log scale)")
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("Participants with a diagnosis code, All of Us v9")
    ax.text(0, -0.2, "ICD-9/ICD-10 codes in conditions and observations. Dysgraphia includes the broad ICD-9 315.2.",
            transform=ax.transAxes, fontsize=7, color=MUTED)
    _save(fig, "aou_case_counts")


def fig_multiomics_availability(cases, rna_ids, prot_ids):
    """Cases and controls with RNA-seq and with proteomics."""
    any_case = set().union(*cases.values())
    groups = DISORDERS + ["Controls"]
    rna = [len(cases[d] & rna_ids) for d in DISORDERS] + [len(rna_ids - any_case)]
    prot = [len(cases[d] & prot_ids) for d in DISORDERS] + [len(prot_ids - any_case)]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.arange(len(groups))
    _bars(ax, x, rna, DATA_COLOR["RNA-seq"], width=0.38, offset=-0.2)
    _bars(ax, x, prot, DATA_COLOR["Proteomics"], width=0.38, offset=0.2)
    ax.set_yscale("log")
    ax.set_ylim(1, max(rna + prot) * 4)
    ax.set_xticks(x, groups)
    ax.set_ylabel("Participants (log scale)")
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in DATA_COLOR.values()]
    ax.legend(handles, list(DATA_COLOR), frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Who has multiomics data? Cases and controls with RNA-seq and proteomics")
    ax.text(0, -0.2, "Controls: participants with RNA-seq or proteomics and none of the four codes. ≤20: suppressed.",
            transform=ax.transAxes, fontsize=7, color=MUTED)
    _save(fig, "aou_multiomics_availability")


def fig_proteomics_qc(con):
    """Rows kept at each proteomics QC step (Olink Explore HT)."""
    f = con.execute("""
        SELECT COUNT(*) AS a,
               COUNT(*) FILTER (WHERE SampleType = 'SAMPLE') AS b,
               COUNT(*) FILTER (WHERE SampleType = 'SAMPLE' AND AssayType = 'assay') AS c,
               COUNT(*) FILTER (WHERE SampleType = 'SAMPLE' AND AssayType = 'assay' AND SampleQC <> 'FAIL') AS d,
               COUNT(*) FILTER (WHERE SampleType = 'SAMPLE' AND AssayType = 'assay' AND SampleQC <> 'FAIL'
                                AND AssayQC = 'PASS' AND rid IS NOT NULL AND NPX IS NOT NULL) AS e
        FROM npx""").fetchone()
    steps = ["All rows", "Participant samples", "Protein assays", "Sample QC not failed", "Assay QC passed"]
    vals = np.array(f, dtype=float) / 1e6
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    y = np.arange(len(steps))[::-1]
    ax.barh(y, vals, color="#2a78d6", height=0.6, edgecolor="white")
    for yi, v in zip(y, vals):
        ax.text(v + vals.max() * 0.01, yi, f"{v:.1f} M ({v / vals[0]:.0%})", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, steps)
    ax.set_xlim(0, vals.max() * 1.25)
    ax.set_xlabel("Rows (millions; one row = one protein in one sample)")
    ax.set_title("Proteomics quality control, row counts at each step")
    _save(fig, "aou_proteomics_qc")


def fig_rnaseq_qc(rna_meta):
    """Distribution of RNA-seq quality metrics (box plots, no individual points)."""
    metrics = [("rqs", "RNA quality score (RQS)"), ("alignment_rate_pct", "Alignment rate (%)"),
               ("mrna_bases_pct", "mRNA bases (%)"), ("ribosomal_bases_pct", "Ribosomal bases (%)")]
    metrics = [(c, t) for c, t in metrics if c in rna_meta.columns]
    fig, axes = plt.subplots(1, len(metrics), figsize=(2.4 * len(metrics), 3.0))
    for ax, (c, t) in zip(np.atleast_1d(axes), metrics):
        v = pd.to_numeric(rna_meta[c], errors="coerce").dropna()
        ax.boxplot(v, whis=(5, 95), showfliers=False, widths=0.5, patch_artist=True,
                   boxprops=dict(facecolor="#cde2fb", edgecolor="#2a78d6"),
                   medianprops=dict(color="#104281", lw=2), whiskerprops=dict(color="#2a78d6"),
                   capprops=dict(color="#2a78d6"))
        ax.set_xticks([1], [f"n = {label(len(v))}"])
        ax.set_title(t, fontsize=9)
        ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    fig.suptitle("RNA-seq sample quality (whiskers: 5th–95th percentile)", x=0.01, ha="left",
                 fontweight="bold", fontsize=10)
    plt.tight_layout()
    _save(fig, "aou_rnaseq_qc")


def fig_proteomics_batches(prot_manifest):
    """Proteomics samples per Olink software version, a batch variable for later models."""
    v = prot_manifest["software_version"].value_counts()
    fig, ax = plt.subplots(figsize=(5.2, 2.6))
    y = np.arange(len(v))[::-1]
    for yi, (name, n) in zip(y, v.items()):
        if small(n):
            ax.text(1, yi, "≤20", va="center", fontsize=8, color=MUTED)
        else:
            ax.barh(yi, n, color="#eb6834", height=0.6, edgecolor="white")
            ax.text(n + v.max() * 0.01, yi, label(n), va="center", fontsize=8, color=INK)
    ax.set_yticks(y, v.index)
    ax.set_xlim(0, v.max() * 1.2)
    ax.set_xlabel("Proteomics samples")
    ax.set_title("Proteomics samples by Olink software version (batch)")
    _save(fig, "aou_proteomics_batches")


def fig_gene_coverage(genes_file, con):
    """How many CSGO genes are measured by the Olink panel."""
    g = pd.read_csv(genes_file, sep="\t")
    if "in_background" in g:
        g = g[g.in_background]
    assays = set(con.execute("SELECT DISTINCT Assay FROM npx_clean").df().Assay)
    rows = []
    for d in DISORDERS:
        mine = set(g.loc[g.disorder == d, "symbol"])
        rows.append((d, len(mine & assays), len(mine)))
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    y = np.arange(len(rows))[::-1]
    for yi, (d, hit, tot) in zip(y, rows):
        ax.barh(yi, tot, color="#e4e3df", height=0.6)
        ax.barh(yi, hit, color=COLOR[d], height=0.6)
        ax.text(tot + 3, yi, f"{hit} of {tot} measured ({hit / max(tot, 1):.0%})", va="center", fontsize=8, color=INK)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlim(0, max(r[2] for r in rows) * 1.45)
    ax.set_xlabel("Genes in the CSGO list (grey) and measured by Olink Explore HT (colour)")
    ax.set_title("Coverage of each disorder's genes by the proteomics panel")
    _save(fig, "aou_gene_coverage_proteomics")


def make_all(cases, rna_ids, prot_ids, con=None, rna_meta=None, prot_manifest=None, genes_file=None):
    """Make every figure whose inputs are available; skip the rest with a note."""
    fig_case_counts(cases)
    fig_multiomics_availability(cases, rna_ids, prot_ids)
    if con is not None:
        fig_proteomics_qc(con)
    if rna_meta is not None:
        fig_rnaseq_qc(rna_meta)
    if prot_manifest is not None and "software_version" in prot_manifest:
        fig_proteomics_batches(prot_manifest)
    if genes_file is not None and Path(genes_file).exists() and con is not None:
        fig_gene_coverage(genes_file, con)
    elif genes_file is not None:
        print(f"skipped gene coverage: upload {genes_file} next to the notebook")


def fig_lead_snp_lookup(lookup):
    """For each disorder: GWAS lead SNPs on the array, with an All of Us eQTL, and in a pQTL credible set.
    Input is the summary table from CSGO_09 (one row per disorder x lead SNP); no participant data."""
    cols = [("n_leads", "GWAS lead SNPs", "#d6d5d0"), ("on_array", "On the All of Us array", "#8a8985"),
            ("eqtl_hit", "Changes gene expression (eQTL, p < 1e-5)", "#2a78d6"),
            ("pqtl_hit", "Changes a protein (pQTL credible set)", "#eb6834")]
    agg = lookup.groupby("disorder").agg(n_leads=("rsid", "size"), on_array=("on_array", "sum"),
                                         eqtl_hit=("eqtl_hit", "sum"), pqtl_hit=("pqtl_hit", "sum"))
    agg = agg.reindex([d for d in DISORDERS if d in agg.index])
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    y = np.arange(len(agg))[::-1]
    h = 0.19
    for i, (c, lab, color) in enumerate(cols):
        off = (1.5 - i) * h
        ax.barh(y + off, agg[c], height=h, color=color, edgecolor="white", label=lab)
        for yi, v in zip(y, agg[c]):
            ax.text(v + 0.6, yi + off, str(int(v)), va="center", fontsize=7, color=INK)
    ax.set_yticks(y, agg.index)
    ax.set_xlim(0, agg.n_leads.max() * 1.2)
    ax.set_xlabel("Number of GWAS lead SNPs")
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.set_title("Do the disorders' GWAS lead SNPs act on genes or proteins in All of Us?")
    ax.text(0, -0.42, "eQTL: All of Us RNA-seq, best gene within 1 Mb, EUR or combined ancestry. "
            "pQTL: All of Us proteomics, SuSiE fine-mapped credible sets.", transform=ax.transAxes,
            fontsize=7, color=MUTED)
    _save(fig, "aou_lead_snp_lookup")
