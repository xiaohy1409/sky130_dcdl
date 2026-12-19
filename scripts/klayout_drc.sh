#!/usr/bin/env bash
# Chay KLayout DRC (sky130A_mr.drc: FEOL + BEOL + offgrid) kiem tra cheo GDSII.
# Cach dung:
#   ./scripts/klayout_drc.sh [duong_dan_gds] [top_cell]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
exec "$REPO_DIR/layout/scripts/run_klayout_drc.sh" "$@"
