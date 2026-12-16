#!/usr/bin/env bash
# Reruns every analysis in the report by executing the two notebooks in place. About 30 minutes on a laptop; the bootstraps are the slow part.
set -euo pipefail
cd "$(dirname "$0")"
JUPYTER=${JUPYTER:-jupyter}
$JUPYTER nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 part1_overlap.ipynb
$JUPYTER nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 part2_genetics.ipynb
