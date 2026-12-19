#!/usr/bin/env bash
# Run KLayout DRC (sky130A_mr.drc: FEOL + BEOL + offgrid) on a GDSII file.
# Usage: ./run_klayout_drc.sh [gds_file] [top_cell]
# Defaults: layout/gds/dcdl_7bit_specB.gds and basename without .gds
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAYOUT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if ! command -v klayout >/dev/null 2>&1; then
    echo "ERROR: 'klayout' is not installed."
    echo "Install it with: sudo apt update && sudo apt install -y klayout"
    exit 1
fi

if [ $# -ge 1 ]; then
    GDS_FILE="$1"
else
    GDS_FILE="$LAYOUT_DIR/gds/dcdl_7bit_specB.gds"
fi

if [ ! -f "$GDS_FILE" ]; then
    echo "ERROR: GDS file not found: $GDS_FILE"
    exit 1
fi

if [ $# -ge 2 ]; then
    TOPCELL="$2"
else
    TOPCELL="$(basename "$GDS_FILE" .gds)"
fi

# Auto-detect SKY130A PDK root
PDK_SKY130A=""
for cand in \
    "${PDK_ROOT:-}/sky130A" \
    "/usr/local/share/pdk/sky130A" \
    "/usr/share/pdk/sky130A" \
    "/foss/pdks/sky130A" \
    "$HOME/.volare/sky130A" \
    $(ls -dr "$HOME"/.ciel/ciel/sky130/versions/*/sky130A 2>/dev/null || true); do
    if [ -n "$cand" ] && [ -f "$cand/libs.tech/klayout/drc/sky130A_mr.drc" ]; then
        PDK_SKY130A="$cand"
        break
    fi
done

if [ -z "$PDK_SKY130A" ]; then
    echo "ERROR: Could not find sky130A KLayout DRC deck (libs.tech/klayout/drc/sky130A_mr.drc)"
    exit 1
fi

DRC_DECK="$PDK_SKY130A/libs.tech/klayout/drc/sky130A_mr.drc"
OUT_DIR="$LAYOUT_DIR/gds"
mkdir -p "$OUT_DIR"
REPORT_FILE="$OUT_DIR/klayout_drc_${TOPCELL}.lyrdb"
LOG_FILE="$OUT_DIR/klayout_drc_${TOPCELL}.log"

export PDK_ROOT="$(dirname "$PDK_SKY130A")"
export PDK="sky130A"
export KLAYOUT_PATH="$HOME/.klayout:$PDK_SKY130A/libs.tech/klayout"

echo ">>> Running KLayout DRC (sky130A_mr.drc: FEOL + BEOL + offgrid) on '$GDS_FILE' (top_cell='$TOPCELL')..."
klayout -b -r "$DRC_DECK" \
    -rd input="$GDS_FILE" \
    -rd top_cell="$TOPCELL" \
    -rd report="$REPORT_FILE" \
    -rd feol=true \
    -rd beol=true \
    -rd offgrid=true \
    -rd seal=false \
    -rd floating_met=false \
    -rd thr="$(nproc)" \
    > "$LOG_FILE" 2>&1

VIOLATIONS="$(grep -c '<item>' "$REPORT_FILE" || true)"
echo "=== KLAYOUT DRC VIOLATIONS ($TOPCELL): $VIOLATIONS ==="
echo "Report: $REPORT_FILE"
echo "Log:    $LOG_FILE"
echo "View markers in GUI:"
echo "  $SCRIPT_DIR/view_gds_klayout.sh \"$GDS_FILE\" -m \"$REPORT_FILE\""
