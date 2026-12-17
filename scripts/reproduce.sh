#!/usr/bin/env bash
# One command from a fresh clone to a checked rerun: makes a virtual environment, installs the pinned packages,
# downloads the public data, executes both notebooks and checks the numbers against the report.
# Usage: bash scripts/reproduce.sh            (about 600 MB of downloads and about 30 minutes)
#        PYTHON=python3.14 bash scripts/reproduce.sh   to choose the Python
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
if ! "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 14))'; then
  echo "Warning: the pinned packages were tested with Python 3.14; $("$PY" -V) may fail to install them." >&2
fi
[ -d .venv ] || "$PY" -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt
python -m ipykernel install --sys-prefix --name python3 >/dev/null		# register this environment's Python as the notebooks' kernel
export JUPYTER_PATH="$PWD/.venv/share/jupyter"		# and look there first, so a "python3" kernel installed elsewhere is not used
bash scripts/get_data.sh
bash scripts/run_all.sh
python scripts/check_results.py
