#!/usr/bin/env bash
# Mo layout full-custom trong Magic voi .magicrc SKY130A.
# Cach dung:
#   ./scripts/layout.sh                 -> Mo top-level dcdl_7bit_specB (-d XR)
#   ./scripts/layout.sh decoder_4to15   -> Mo cell decoder_4to15
#   ./scripts/layout.sh inv_drv -d OGL  -> Mo cell voi driver do hoa tuy chon
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
LAYOUT_DIR="$REPO_DIR/layout"

if ! command -v magic >/dev/null 2>&1; then
    echo "LOI: Chua cai 'magic' trong PATH." >&2
    exit 1
fi

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ] || [ "${1:-}" = "help" ]; then
    echo "Cach dung: $0 [ten_cell] [tham_so_magic...]"
    echo "Mac dinh: dcdl_7bit_specB -d XR"
    exit 0
fi

CELL="${1:-dcdl_7bit_specB}"
CELL="${CELL%.mag}"
shift || true

MAG_FILE="$LAYOUT_DIR/mag/${CELL}.mag"
if [ ! -f "$MAG_FILE" ]; then
    echo "LOI: Khong tim thay file layout: $MAG_FILE" >&2
    exit 1
fi

HAS_DRIVER=0
for arg in "$@"; do
    case "$arg" in
        -d|-dnull) HAS_DRIVER=1 ;;
    esac
done

cd "$LAYOUT_DIR"
if [ "$HAS_DRIVER" -eq 0 ]; then
    exec magic -d XR -rcfile "$LAYOUT_DIR/.magicrc" "$CELL" "$@"
else
    exec magic -rcfile "$LAYOUT_DIR/.magicrc" "$CELL" "$@"
fi
