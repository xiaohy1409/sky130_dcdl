#!/usr/bin/env bash
# Trich xuat PEX va chay mo phong Post-Layout (layout/pex/).
# Cach dung:
#   ./scripts/simulate_pex.sh extract        -> Trich xuat lai PEX-C & PEX-RC bang Magic
#   ./scripts/simulate_pex.sh tt [args...]   -> Chay TT 128 ma (PEX-C / PEX-RC)
#   ./scripts/simulate_pex.sh pvt4 [args...] -> Chay 4 goc PVT chinh (minresist 1000)
#   ./scripts/simulate_pex.sh jitter [args...]-> Chay Jitter & Nang luong (Code 127, TT & SS)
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
    pvt4)
        exec "$PY" "$PEX_DIR/run_pex_pvt_corners.py" "$@"
        ;;
    jitter)
        exec "$PY" "$PEX_DIR/run_pex_jitter.py" "$@"
        ;;
    help|-h|--help)
        echo "Cach dung: $0 <lenh> [tham_so...]"
        echo ""
        echo "Cac lenh:"
        echo "  extract         Trich xuat lai PEX-C & PEX-RC bang Magic (layout/pex/extract_pex.tcl)"
        echo "  tt [args...]    Chay Post-Layout TT 128 ma (run_pex_tt.py)"
        echo "  pvt4 [args...]  Chay 4 goc PVT chinh voi minresist 1000 (run_pex_pvt_corners.py)"
        echo "  jitter [args..] Chay Jitter (.noise + TRNOISE) & Nang luong o Code 127 (run_pex_jitter.py)"
        ;;
    *)
        echo "LOI: Lenh khong hop le: $CMD" >&2
        exit 1
        ;;
esac
