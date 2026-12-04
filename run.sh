#!/usr/bin/env bash
# ==============================================================================
# SKY130 7-bit DCDL (Spec B) — Quick Command Runner
# Usage: ./run.sh <command> [args]
# ==============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

# Auto-select Python (prefer venv with numpy/matplotlib if available, else python3)
if [[ -n "${PYTHON_BIN:-}" && -x "${PYTHON_BIN}" ]]; then
    PY="$PYTHON_BIN"
elif [[ -x "$HOME/.venvs/engineering/bin/python3" ]]; then
    PY="$HOME/.venvs/engineering/bin/python3"
else
    PY="python3"
fi

usage() {
    cat <<'EOF'
Usage: ./run.sh <command> [args]

Commands:
  pvt / pvt17     Run full 17-corner PVT sweep (128 codes/corner + td0 + Duty Cycle + report)
  jitter          Run BSIM4 .noise PSD + 500-cycle TRNOISE + Energy
  mc              Run 600-sample PVT+MC mismatch (tt_mm, ss_mm, ff_mm - 200/corner)
  analyze [path]  Auto-align & analyze .dat file(s) (default: results/data/pvt_17)
  all             Run full sign-off suite (pvt17 + jitter + mc)
  help            Show this help message
EOF
}

cmd="${1:-help}"
shift || true

case "$cmd" in
    pvt|pvt17)
        "$PY" scripts/run_pvt_17corners.py "$@"
        ;;
    jitter)
        "$PY" scripts/run_jitter_energy.py "$@"
        ;;
    mc)
        "$PY" scripts/run_monte_carlo.py "$@"
        ;;
    analyze)
        if [[ $# -eq 0 ]]; then
            "$PY" scripts/analyze_128codes.py results/data/pvt_17
        else
            "$PY" scripts/analyze_128codes.py "$@"
        fi
        ;;
    all)
        "$PY" scripts/run_pvt_17corners.py
        "$PY" scripts/run_jitter_energy.py
        "$PY" scripts/run_monte_carlo.py
        ;;
    help|-h|--help)
        usage
        ;;
    *)
        echo "[ERROR] Unknown command: $cmd" >&2
        usage
        exit 1
        ;;
esac
