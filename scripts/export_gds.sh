#!/usr/bin/env bash
# Xuat file GDSII tu Magic va kiem tra nguoc (round-trip) Full DRC + Netgen LVS.
# Cach dung:
#   ./scripts/export_gds.sh [ten_cell]
# Mac dinh: dcdl_7bit_specB
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
LAYOUT_DIR="$REPO_DIR/layout"
GDS_DIR="$LAYOUT_DIR/gds"

CELL="${1:-dcdl_7bit_specB}"
GDS_FILE="$GDS_DIR/${CELL}.gds"
EXPORT_LOG="$GDS_DIR/gds_export.log"
VERIFY_LOG="$GDS_DIR/gds_roundtrip_verify.log"
SCH_SRC="$REPO_DIR/spec_b_work/spice/${CELL}.spice"

if [ ! -f "$LAYOUT_DIR/mag/${CELL}.mag" ]; then
    echo "LOI: Khong tim thay layout: $LAYOUT_DIR/mag/${CELL}.mag" >&2
    exit 1
fi
if [ ! -f "$SCH_SRC" ]; then
    echo "LOI: Khong tim thay schematic SPICE: $SCH_SRC" >&2
    exit 1
fi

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
    echo "LOI: Khong tim thay SKY130A PDK (sky130A_setup.tcl). Hay dat PDK_ROOT." >&2
    exit 1
fi

MAGIC_RC="$PDK_SKY130A/libs.tech/magic/sky130A.magicrc"
NETGEN_SETUP="$PDK_SKY130A/libs.tech/netgen/sky130A_setup.tcl"
TMP_DIR="/tmp/gds_verify_$$"
trap 'rm -rf "$TMP_DIR"' EXIT

mkdir -p "$GDS_DIR" "$TMP_DIR"

echo ">>> [1/2] Xuat GDSII cho '$CELL' -> $GDS_FILE"
(
    cd "$LAYOUT_DIR"
    magic -dnull -noconsole -rcfile .magicrc <<EOF > "$EXPORT_LOG" 2>&1
load $CELL
select top cell
cif ostyle gdsii()
gds noduplicates true
gds write gds/${CELL}.gds
quit -noprompt
EOF
)

if [ ! -s "$GDS_FILE" ]; then
    echo "LOI: File GDSII khong duoc tao hoac rong! Xem: $EXPORT_LOG" >&2
    exit 1
fi
echo "    Kich thuoc: $(ls -lh "$GDS_FILE" | awk '{print $5}')"

echo ">>> [2/2] Kiem tra nguoc (round-trip) doc lai GDSII -> Full DRC + Netgen LVS..."
sed -e 's/^\*\*\.subckt /.subckt /' -e 's/^\*\*\.ends/.ends/' "$SCH_SRC" > "$TMP_DIR/${CELL}_sch.spice"

cat > "$TMP_DIR/verify_gds.tcl" <<EOF
gds read $GDS_FILE
load $CELL
select top cell
box
set bb [box values]
puts "=== GDS BBOX (internal units): \$bb ==="
puts "=== GDS BBOX (um): [format %.3f [expr {[lindex \$bb 0]*0.005}]] [format %.3f [expr {[lindex \$bb 1]*0.005}]] [format %.3f [expr {[lindex \$bb 2]*0.005}]] [format %.3f [expr {[lindex \$bb 3]*0.005}]] ==="
puts "=== GDS W x H (um): [format %.3f [expr {([lindex \$bb 2]-[lindex \$bb 0])*0.005}]] x [format %.3f [expr {([lindex \$bb 3]-[lindex \$bb 1])*0.005}]] ==="
drc style drc(full)
drc on
drc check
drc catchup
set n_drc [drc list count total]
puts "=== FULL DRC ERRORS (GDS round-trip): \$n_drc ==="
if {\$n_drc > 0} {
    puts [drc listall why]
}
extract path .
extract all
ext2spice lvs
ext2spice -p . -o ${CELL}_from_gds.spice
quit -noprompt
EOF

(
    cd "$TMP_DIR"
    {
        echo "========================================"
        echo "GDSII ROUND-TRIP VERIFICATION"
        echo "GDS: $GDS_FILE"
        echo "SCH: $SCH_SRC"
        echo "DATE: $(date -Iseconds)"
        echo "========================================"
        echo ""
        echo "--- [1/3] MAGIC GDS READ + FULL DRC + EXTRACT ---"
        magic -dnull -noconsole -rcfile "$MAGIC_RC" verify_gds.tcl 2>&1
        echo ""
        echo "--- [2/3] EXTRACTED TOP-LEVEL SUBCKT PINS ---"
        grep -n "^\.subckt ${CELL}" "${CELL}_from_gds.spice" || echo "ERROR: .subckt ${CELL} not found!"
        echo ""
        echo "--- [3/3] NETGEN LVS (GDS vs SCHEMATIC) ---"
        netgen -batch lvs \
            "${CELL}_from_gds.spice ${CELL}" \
            "${CELL}_sch.spice ${CELL}" \
            "$NETGEN_SETUP" \
            "lvs_from_gds.out" 2>&1
        echo ""
        echo "--- LVS REPORT SUMMARY ---"
        grep -E "Final result:|Circuits match|do not match|Number of devices|Number of nets|mismatch|Subcircuit pins:|Cell pin lists" lvs_from_gds.out || true
    } > "$VERIFY_LOG" 2>&1
)

DRC_ERR="$(sed -n 's/^=== FULL DRC ERRORS (GDS round-trip): \([0-9]*\) ===$/\1/p' "$VERIFY_LOG" | head -n1)"
grep -E "=== GDS |=== FULL DRC|^\.subckt ${CELL}|Final result:|Circuits match|do not match" "$VERIFY_LOG" || true

echo ""
echo "Log xuat GDS:       $EXPORT_LOG"
echo "Log kiem tra nguoc: $VERIFY_LOG"

if [ "${DRC_ERR:-1}" != "0" ]; then
    echo "THAT BAI: Round-trip Full DRC co ${DRC_ERR:-?} loi!" >&2
    exit 1
fi
if ! grep -q "Circuits match uniquely\." "$VERIFY_LOG"; then
    echo "THAT BAI: Round-trip Netgen LVS khong khop duy nhat!" >&2
    exit 1
fi
echo "THANH CONG: GDSII round-trip DRC=0 & Netgen LVS MATCH UNIQUELY."
