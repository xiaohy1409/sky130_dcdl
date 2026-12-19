#!/usr/bin/env bash
# Chay bo mo phong Pre-Layout (Spec B) thong qua spec_b_work/run.sh.
# Cach dung:
#   ./scripts/simulate.sh pvt      -> 5 goc PVT chuan (128 ma/goc)
#   ./scripts/simulate.sh cross    -> 4 goc cheo PVT
#   ./scripts/simulate.sh mc       -> 600 mau PVT + Monte Carlo
#   ./scripts/simulate.sh jitter   -> BSIM4 .noise + TRNOISE 500 chu ky
#   ./scripts/simulate.sh analyze  -> Phan tich file .dat
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

if [ $# -eq 0 ] || [ "$1" = "help" ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    echo "Cach dung: $0 <lenh> [tham_so...]"
    echo ""
    echo "Cac lenh:"
    echo "  pvt       Chay 5 goc PVT chuan (TT, SS, FF, SF, FS - 128 ma/goc)"
    echo "  cross     Chay 4 goc cheo PVT"
    echo "  jitter    Chay BSIM4 .noise PSD + 500 chu ky TRNOISE + Nang luong"
    echo "  mc        Chay 600 mau PVT + Monte Carlo Mismatch (tt/ss/ff_mm)"
    echo "  analyze   Phan tich du lieu .dat (mac dinh: spec_b_work/results/pvt_128)"
    echo "  all       Chay tron bo Pre-Layout"
    exit 0
fi

exec "$REPO_DIR/spec_b_work/run.sh" "$@"
