"""Helpers for CSGO_10: gene-level features from All of Us summary resources.
Everything here returns one row per gene or protein. No function returns participant-level data, and none reads
the eQTL minor-allele sample counts (ma_samples, ma_count), because some of those are 1-20."""
import numpy as np
import pandas as pd
from scipy import stats


def eqtl_gene_features(con, files, label):
    """One row per gene from cis-eQTL nominal statistics (SNP-gene pairs): strongest p, number of SNPs below 1e-5,
    largest |z|, number of SNPs tested. Common SNPs only (allele frequency 1-99%). Read file by file to bound memory."""
    parts = []
    for i, f in enumerate(files, 1):
        parts.append(con.execute(f"""
            SELECT phenotype_id, MIN(pval_nominal) AS min_p, COUNT(*) AS n_pairs,
                   SUM(CASE WHEN pval_nominal < 1e-5 THEN 1 ELSE 0 END) AS n_sig,
                   MAX(ABS(slope / NULLIF(slope_se, 0))) AS max_abs_z
            FROM read_parquet('{f}') WHERE af BETWEEN 0.01 AND 0.99 GROUP BY phenotype_id""").df())
        if i % 5 == 0 or i == len(files):
            print(f"  eQTL {label}: {i}/{len(files)} files", flush=True)
    d = pd.concat(parts, ignore_index=True)
    d = d.groupby("phenotype_id").agg(min_p=("min_p", "min"), n_pairs=("n_pairs", "sum"),
                                      n_sig=("n_sig", "sum"), max_abs_z=("max_abs_z", "max")).reset_index()
    d["ensembl"] = d.phenotype_id.str.split(".").str[0]
    d = d.drop(columns="phenotype_id").groupby("ensembl", as_index=False).agg(
        min_p=("min_p", "min"), n_pairs=("n_pairs", "max"), n_sig=("n_sig", "max"), max_abs_z=("max_abs_z", "max"))
    d[f"eqtl_{label}_neglog10p"] = -np.log10(d.min_p.clip(lower=1e-300))
    d = d.rename(columns={"n_sig": f"eqtl_{label}_n_sig", "max_abs_z": f"eqtl_{label}_max_z", "n_pairs": f"eqtl_{label}_n_tested"})
    return d.drop(columns="min_p")


def pqtl_gene_features(pq):
    """One row per protein gene from fine-mapped pQTL credible sets."""
    return (pq.groupby("gene_name").agg(pqtl_n_credible_sets=("cs_id", "nunique"), pqtl_best_pip=("pip", "max"))
              .reset_index().rename(columns={"gene_name": "gene"}))


def ols_case_control(Y, is_case, covars):
    """Per-protein effect of case status, adjusted for covariates.
    Y: DataFrame (participants x proteins, NaN allowed); is_case: bool array; covars: array (participants x k).
    Returns beta (NPX units), SE, p and n per protein. Participant rows stay inside this function."""
    out = []
    X_all = np.column_stack([np.ones(len(Y)), is_case.astype(float), covars])
    for prot in Y.columns:
        y = Y[prot].to_numpy(float); ok = ~np.isnan(y)
        X = X_all[ok]; yy = y[ok]
        if X[:, 1].sum() < 2 or len(yy) <= X.shape[1] + 2:
            continue
        xtx_inv = np.linalg.pinv(X.T @ X)
        beta = xtx_inv @ X.T @ yy
        resid = yy - X @ beta; df = len(yy) - X.shape[1]
        se = np.sqrt(resid @ resid / df * xtx_inv[1, 1])
        t = beta[1] / se
        out.append((prot, beta[1], se, 2 * stats.t.sf(abs(t), df), int(X[:, 1].sum()), int(len(yy) - X[:, 1].sum())))
    return pd.DataFrame(out, columns=["gene", "beta", "se", "p", "n_case", "n_control"])
