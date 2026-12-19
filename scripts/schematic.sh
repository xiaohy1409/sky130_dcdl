#!/usr/bin/env bash
# Mo so do nguyen ly (Schematic) trong Xschem voi PDK SKY130A.
# Cach dung:
#   ./scripts/schematic.sh             -> Mo top-level dcdl_7bit_specB.sch
#   ./scripts/schematic.sh tb          -> Mo testbench tb_dcdl_7bit_specB.sch
#   ./scripts/schematic.sh dec         -> Mo decoder_4to15.sch
#   ./scripts/schematic.sh <ten_file>  -> Mo <ten_file>.sch trong spec_b_work/xschem/
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
XSCHEM_DIR="$REPO_DIR/spec_b_work/xschem"

if ! command -v xschem >/dev/null 2>&1; then
    echo "LOI: Chua cai 'xschem' trong PATH." >&2
    exit 1
fi

ARG="${1:-top}"
case "$ARG" in
    top) TARGET="dcdl_7bit_specB.sch" ;;
    tb)  TARGET="tb_dcdl_7bit_specB.sch" ;;
    dec) TARGET="decoder_4to15.sch" ;;
    -h|--help|help)
        echo "Cach dung: $0 [top|tb|dec|<ten_cell>|<ten_file.sch>]"
        echo "Danh sach schematic trong spec_b_work/xschem/:"
        ls "$XSCHEM_DIR"/*.sch | xargs -n1 basename
        exit 0
        ;;
    *.sch) TARGET="$ARG" ;;
    *)     TARGET="${ARG}.sch" ;;
esac

SCH_PATH="$XSCHEM_DIR/$TARGET"
if [ ! -f "$SCH_PATH" ]; then
    echo "LOI: Khong tim thay file schematic: $SCH_PATH" >&2
    exit 1
fi

shift || true
cd "$XSCHEM_DIR"
exec xschem --rcfile "$XSCHEM_DIR/xschemrc" "$SCH_PATH" "$@"
