#!/usr/bin/env bash
# Chay Magic Full DRC + Netgen LVS cho cell (mac dinh: dcdl_7bit_specB).
# Cach dung:
#   ./scripts/drc_lvs.sh                 -> Kiem tra top-level dcdl_7bit_specB
#   ./scripts/drc_lvs.sh decoder_4to15   -> Kiem tra subcell decoder_4to15
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CELL="${1:-dcdl_7bit_specB}"
shift || true
exec "$REPO_DIR/layout/scripts/run_drc_lvs.sh" "$CELL" "$@"
