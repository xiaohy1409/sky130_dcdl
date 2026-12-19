#!/usr/bin/env bash
# Mo xem file GDSII bang KLayout voi cong nghe SKY130A (sky130A.lyp + tech sky130).
# Cach dung:
#   ./scripts/gdsii.sh [duong_dan_gds] [tham_so_klayout...]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
exec "$REPO_DIR/layout/scripts/view_gds_klayout.sh" "$@"
