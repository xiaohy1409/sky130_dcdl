#!/usr/bin/env bash
# Portable DRC + Netgen LVS script for SKY130A DCDL Layout
# Usage: ./run_drc_lvs.sh <cell_name> [schematic_spice_path]
# Example: ./run_drc_lvs.sh inv_1x ../../spec_b_work/spice/inv_1x.spice
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "Usage: $0 <cell_name> [schematic_spice_path]"
    exit 1
fi

CELL="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAYOUT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
MAG_DIR="$LAYOUT_DIR/mag"
LVS_DIR="$LAYOUT_DIR/lvs/$CELL"
if [ $# -ge 2 ]; then
    SCH_SRC="$2"
elif [ -f "$LAYOUT_DIR/../spice/${CELL}.spice" ]; then
    SCH_SRC="$LAYOUT_DIR/../spice/${CELL}.spice"
else
    SCH_SRC="$LAYOUT_DIR/../spec_b_work/spice/${CELL}.spice"
fi

if [ ! -f "$MAG_DIR/${CELL}.mag" ]; then
    echo "ERROR: Layout cell not found: $MAG_DIR/${CELL}.mag"
    exit 1
fi
if [ ! -f "$SCH_SRC" ]; then
    echo "ERROR: Schematic SPICE not found: $SCH_SRC"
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
    if [ -n "$cand" ] && [ -f "$cand/libs.tech/netgen/sky130A_setup.tcl" ]; then
        PDK_SKY130A="$cand"
        break
    fi
done

if [ -z "$PDK_SKY130A" ]; then
    echo "ERROR: Could not find sky130A PDK (sky130A_setup.tcl)"
    exit 1
fi

MAGIC_RC="$PDK_SKY130A/libs.tech/magic/sky130A.magicrc"
NETGEN_SETUP="$PDK_SKY130A/libs.tech/netgen/sky130A_setup.tcl"

mkdir -p "$LVS_DIR"
rm -f "$LVS_DIR"/*.ext "$LVS_DIR"/*.spice "$LVS_DIR"/*.out "$LVS_DIR"/*.log

# Prepare clean schematic SPICE copy (uncomment Xschem top-level **.subckt / **.ends if needed)
SCH_COPY="$LVS_DIR/${CELL}_sch.spice"
sed -e 's/^\*\*\.subckt /.subckt /' -e 's/^\*\*\.ends/.ends/' "$SCH_SRC" > "$SCH_COPY"

# Run Magic batch Full DRC + LVS extraction inside LVS_DIR (keeps mag/ completely clean!)
cat > "$LVS_DIR/extract_drc.tcl" <<EOF
addpath $MAG_DIR
load $CELL
select top cell
drc style drc(full)
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS ($CELL): \$n_drc ==="
if {\$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o ${CELL}_layout.spice
quit -noprompt
EOF

echo ">>> [1/2] Running Magic Full DRC + Extraction for '$CELL'..."
(cd "$LVS_DIR" && magic -dnull -noconsole -rcfile "$MAGIC_RC" extract_drc.tcl) | tee "$LVS_DIR/magic_drc_extract.log"

echo ""
echo ">>> [2/2] Running Netgen LVS for '$CELL'..."
(cd "$LVS_DIR" && netgen -batch lvs \
    "${CELL}_layout.spice ${CELL}" \
    "${CELL}_sch.spice ${CELL}" \
    "$NETGEN_SETUP" \
    "lvs_report.out") | tee "$LVS_DIR/netgen_console.log"

echo ""
echo ">>> LVS report saved to: $LVS_DIR/lvs_report.out"
grep -E "Final result:|Circuits match|do not match|Number of devices|Number of nets|mismatch" "$LVS_DIR/lvs_report.out" || true
