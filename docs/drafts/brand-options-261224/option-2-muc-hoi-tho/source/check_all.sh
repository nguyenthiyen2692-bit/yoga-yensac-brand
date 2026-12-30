#!/bin/sh
# Run every tool check in order, then local copy-guard and proof script checks.
set -e
DESIGN_OS_BRAND="${DESIGN_OS_BRAND:-$HOME/Products/design-os-brand}"
PY="${PY:-$DESIGN_OS_BRAND/.venv/bin/python}"
export PYTHONPATH="$DESIGN_OS_BRAND/src:${PYTHONPATH:-}"
"$PY" -m design_os_brand.cli -C . tokens
"$PY" -m design_os_brand.cli -C . artwork
"$PY" -m design_os_brand.cli -C . proof
"$PY" -m design_os_brand.cli -C . print --draft
"$PY" -m design_os_brand.cli -C . validate || true
"$PY" source/check_words.py --prove
"$PY" source/check_words.py
