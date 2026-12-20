#!/usr/bin/env bash
# Run every step of the pipeline in order.
set -euo pipefail
python src/generate_synthetic_data.py
python src/clean.py
python src/quality_rules.py
python src/load_sqlite.py
