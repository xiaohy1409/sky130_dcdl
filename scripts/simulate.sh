#!/usr/bin/env bash
# Chay bo mo phong Pre-Layout (Spec B) thong qua spec_b_work/run.sh.
# Cach dung:
#   ./scripts/simulate.sh pvt      -> 17 goc PVT (128 ma/goc) + xuat bao cao/bieu do
#   ./scripts/simulate.sh mc       -> 600 mau PVT + Monte Carlo
#   ./scripts/simulate.sh jitter   -> BSIM4 .noise + TRNOISE 500 chu ky
#   ./scripts/simulate.sh analyze  -> Phan tich file .dat (mac dinh: results/pvt_17)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ $# -eq 0 ] || [ "$1" = "help" ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    echo "Cach dung: $0 <lenh> [tham_so...]"
    echo ""
    echo "Cac lenh:"
    echo "  pvt       Chay du 17 goc PVT (128 ma/goc) va cap nhat bieu do/bang tong hop"
    echo "  jitter    Chay BSIM4 .noise PSD + 500 chu ky TRNOISE + Nang luong"
    echo "  mc        Chay 600 mau PVT + Monte Carlo Mismatch (tt/ss/ff_mm)"
    echo "  analyze   Phan tich du lieu .dat (mac dinh: spec_b_work/results/pvt_17)"
    echo "  all       Chay tron bo Pre-Layout (pvt + jitter + mc)"
    exit 0
fi

exec "$REPO_DIR/spec_b_work/run.sh" "$@"
