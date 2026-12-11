#!/bin/bash
# Runs the whole chain in order, then the tests. Python 3 with pandas, numpy and openpyxl.
set -euo pipefail
cd "$(dirname "$0")"
for s in e1_exposure e1b_label_variants e2_oews e3_shares t2_tfp t3_diagnostics t4_checks; do python3 -I code/$s.py > /dev/null; done
python3 -I test/test_chain.py
