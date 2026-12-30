#!/bin/sh
B=${DESIGN_OS_BRAND:-$HOME/Products/design-os-brand}
cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/src $B/.venv/bin/python make.py "$@"
