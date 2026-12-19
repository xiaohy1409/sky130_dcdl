#!/usr/bin/env bash
# Open a GDSII file in KLayout with SKY130A technology and layer properties.
# Usage: ./view_gds_klayout.sh [gds_file] [extra_klayout_args...]
# Default: layout/gds/dcdl_7bit_specB.gds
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
    shift
else
    GDS_FILE="$LAYOUT_DIR/gds/dcdl_7bit_specB.gds"
fi

if [ ! -f "$GDS_FILE" ]; then
    echo "ERROR: GDS file not found: $GDS_FILE"
    exit 1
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
    if [ -n "$cand" ] && [ -f "$cand/libs.tech/klayout/tech/sky130A.lyt" ]; then
        PDK_SKY130A="$cand"
        break
    fi
done

if [ -z "$PDK_SKY130A" ]; then
    echo "ERROR: Could not find sky130A KLayout tech (libs.tech/klayout/tech/sky130A.lyt)"
    exit 1
fi

export PDK_ROOT="$(dirname "$PDK_SKY130A")"
export PDK="sky130A"
export KLAYOUT_PATH="$HOME/.klayout:$PDK_SKY130A/libs.tech/klayout"

# Technology <name> in sky130A.lyt is "sky130" (not "sky130A")
exec klayout -n sky130 -l "$PDK_SKY130A/libs.tech/klayout/tech/sky130A.lyp" "$GDS_FILE" "$@"
