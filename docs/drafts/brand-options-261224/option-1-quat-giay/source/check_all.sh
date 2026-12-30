#!/bin/sh
# Every check of the tool, in the order it needs them, then our own. Run from the brand folder with PY set to the tool's python.
set -e
$PY -m design_os_brand.cli -C . tokens
$PY -m design_os_brand.cli -C . artwork
$PY -m design_os_brand.cli -C . proof
$PY -m design_os_brand.cli -C . print --draft
$PY -m design_os_brand.cli -C . validate
for own in check_words check_strokes check_seal tag goi the_keo thu; do $PY source/$own.py --prove; done
$PY source/check_words.py
$PY source/check_strokes.py
$PY source/check_seal.py
