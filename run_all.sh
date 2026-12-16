#!/usr/bin/env bash
# Reruns every analysis in the report, in order. About 30 minutes on a laptop; the bootstraps are the slow part.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
(cd nsch/pipeline && $PY main.py && $PY week4.py && $PY extensions.py && $PY comorbidity.py && $PY figures.py)
(cd shared_loci && $PY shared_loci.py data/adhd2022.meta.gz data/asd2019.gz results \
   && $PY ldsc_rg.py data/adhd2022.meta.gz data/asd2019.gz data/eur_w_ld_chr data/w_hm3.snplist.gz results && $PY plot_genetics.py results)
