#!/usr/bin/env bash
# Trich xuat PEX va chay mo phong Post-Layout (layout/pex/).
# Cach dung:
#   ./scripts/simulate_pex.sh extract          -> Trich xuat lai PEX-C & PEX-RC bang Magic
#   ./scripts/simulate_pex.sh tt [args...]     -> Chay TT 128 ma (PEX-C / PEX-RC)
#   ./scripts/simulate_pex.sh pvt10 [args...]  -> Quet nhanh 5 goc PVT x 10 ma bien (minresist 1000)
#   ./scripts/simulate_pex.sh corner128 [args] -> Quet du 128 ma cho 1 goc PVT (--corner SS_125C_1p62V ...)
#   ./scripts/simulate_pex.sh interp38 [args]  -> Quet 38 ma do + 90 ma noi suy (SF / FS)
#   ./scripts/simulate_pex.sh mc [args...]     -> Monte Carlo Mismatch Post-Layout (PEX-RC FF_MM, 63->64)
#   ./scripts/simulate_pex.sh jitter [args...] -> Chay Jitter & Nang luong (Code 127, TT & SS)
#   ./scripts/simulate_pex.sh jitter200 [args] -> Mo rong TRNOISE PEX-RC len 200 chu ky (--corner tt|ss)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
PEX_DIR="$REPO_DIR/layout/pex"

if [ -n "${PYTHON_BIN:-}" ] && [ -x "${PYTHON_BIN}" ]; then
    PY="$PYTHON_BIN"
elif [ -x "$HOME/.venvs/engineering/bin/python3" ]; then
    PY="$HOME/.venvs/engineering/bin/python3"
else
    PY="python3"
fi

CMD="${1:-help}"
shift || true

case "$CMD" in
    extract)
        if ! command -v magic >/dev/null 2>&1; then
            echo "LOI: Chua cai 'magic' trong PATH." >&2
            exit 1
        fi
        cd "$PEX_DIR"
        echo ">>> Dang trich xuat PEX-C & PEX-RC bang Magic..."
        magic -dnull -noconsole -rcfile "$REPO_DIR/layout/.magicrc" extract_pex.tcl | tee "$PEX_DIR/magic_pex.log"
        ;;
    tt)
        exec "$PY" "$PEX_DIR/run_pex_tt.py" "$@"
        ;;
    pvt10|pvt4)
        exec "$PY" "$PEX_DIR/run_pex_pvt_corners.py" "$@"
        ;;
    corner128)
        exec "$PY" "$PEX_DIR/run_pex_corner_128codes.py" "$@"
        ;;
    interp38)
        exec "$PY" "$PEX_DIR/run_pex_38codes_interp.py" "$@"
        ;;
    mc)
        exec "$PY" "$PEX_DIR/run_pex_mc_check.py" "$@"
        ;;
    jitter)
        exec "$PY" "$PEX_DIR/run_pex_jitter.py" "$@"
        ;;
    jitter200)
        exec "$PY" "$PEX_DIR/extend_pex_rc_jitter_200.py" "$@"
        ;;
    help|-h|--help)
        echo "Cach dung: $0 <lenh> [tham_so...]"
        echo ""
        echo "Cac lenh:"
        echo "  extract            Trich xuat lai PEX-C & PEX-RC bang Magic (layout/pex/extract_pex.tcl)"
        echo "  tt [args...]       Chay Post-Layout TT 128 ma (run_pex_tt.py)"
        echo "  pvt10 [args...]    Quet 5 goc PVT x 10 ma bien, minresist 1000 (run_pex_pvt_corners.py; alias: pvt4)"
        echo "  corner128 [args..] Quet du 128 ma cho 1 goc PVT (run_pex_corner_128codes.py --corner ...)"
        echo "  interp38 [args...] Quet 38 ma do + 90 ma noi suy cho SF/FS (run_pex_38codes_interp.py)"
        echo "  mc [args...]       Chay Monte Carlo Post-Layout PEX-RC FF_MM (run_pex_mc_check.py)"
        echo "  jitter [args...]   Chay Jitter (.noise @ V_M + TRNOISE) & Nang luong (run_pex_jitter.py)"
        echo "  jitter200 [args..] Mo rong TRNOISE PEX-RC len 200 chu ky (extend_pex_rc_jitter_200.py --corner ss|tt)"
        ;;
    *)
        echo "LOI: Lenh khong hop le: $CMD" >&2
        exit 1
        ;;
esac
