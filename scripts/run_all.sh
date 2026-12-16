#!/usr/bin/env bash
# Reruns every analysis in the report by executing the two notebooks in place. About 30 minutes on a laptop; the bootstraps are the slow part.
set -euo pipefail
cd "$(dirname "$0")/../notebooks"
JUPYTER=${JUPYTER:-jupyter}
for nb in 01_survey_comorbidity.ipynb 02_genetic_overlap.ipynb; do
  $JUPYTER nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 "$nb"
done
