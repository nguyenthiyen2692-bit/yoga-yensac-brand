#!/bin/sh
# Every check of the tool, in the order it needs them. Run from the brand folder with PY set to the tool's python.
set -e
$PY -m design_os_brand.cli -C . tokens
$PY -m design_os_brand.cli -C . proof
$PY -m design_os_brand.cli -C . print --draft
$PY -m design_os_brand.cli -C . validate
