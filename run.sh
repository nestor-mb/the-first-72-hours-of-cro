#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
sha256sum -c input.sha256
python histories.py
python verify_witness.py
python extension.py
python verify_witness.py --full
python coupling.py
python stress.py
python breakdown.py
python linked.py
python validate.py
python check_sql.py
python plots.py
sha256sum -c results.sha256
if [[ "${1:-}" == "--paper" ]]; then
    mkdir -p publication
    for doc in manuscript supplement resumen; do
        for pass in 1 2; do
            xelatex -interaction=nonstopmode -halt-on-error -output-directory=publication "$doc.tex" > "publication/$doc.build.log"
        done
        grep 'Output written' "publication/$doc.build.log"
    done
fi
