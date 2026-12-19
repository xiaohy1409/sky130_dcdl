#!/usr/bin/env bash
# Kiem tra sach se va day ban Final len GitHub (nhanh main -> origin/main).
# Cach dung:
#   ./scripts/push_github.sh --check              -> Check only (NO commit, NO push)
#   ./scripts/push_github.sh --dry-run            -> Alias for --check
#   ./scripts/push_github.sh "Commit message"     -> Confirm, then commit + push
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_DIR"

DRY_RUN=0
MSG="Final release: SKY130 7-bit DCDL (Spec B) pre-layout, layout DRC/LVS/Antenna, PEX, and GDSII"

if [ "${1:-}" = "--check" ] || [ "${1:-}" = "--dry-run" ]; then
    DRY_RUN=1
elif [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
    echo "Usage:"
    echo "  $0 --check                Dry-run check (no commit, no push)"
    echo "  $0 --dry-run              Alias for --check"
    echo "  $0 \"Commit message\"       Confirm, then commit and push to origin/main"
    exit 0
elif [ $# -ge 1 ]; then
    MSG="$1"
fi

echo ">>> [1/4] Don file rac tam thoi (*.ext, *.nodes, *.sim, *.res.ext, __pycache__, .~*)..."
find "$REPO_DIR" -path "$REPO_DIR/.git" -prune -o -path "$REPO_DIR/archive_local" -prune -o \
    \( -name "*.ext" -o -name "*.nodes" -o -name "*.sim" -o -name "*.res.ext" -o -name ".~*" \) -print -exec rm -f {} +
find "$REPO_DIR" -path "$REPO_DIR/.git" -prune -o -path "$REPO_DIR/archive_local" -prune -o \
    -type d -name "__pycache__" -print -exec rm -rf {} +

echo ""
echo ">>> [2/4] Kiem tra nhanh Git & trang thai remote..."
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
echo "    Nhanh hien tai: $BRANCH"
echo "    HEAD:           $(git log --oneline -n1)"
if git rev-parse --verify origin/main >/dev/null 2>&1; then
    echo "    origin/main:    $(git log --oneline -n1 origin/main)"
fi

echo ""
echo ">>> [3/4] Kiem tra danh sach file se dua len GitHub (duyet qua .gitignore)..."
CANDIDATES="$(git ls-files --cached --others --exclude-standard)"
TOTAL_BYTES=0
BAD_FILES=0
LARGE_FILES=0

while IFS= read -r f; do
    [ -z "$f" ] && continue
    [ -f "$f" ] || continue
    SZ="$(stat -c %s "$f")"
    TOTAL_BYTES=$((TOTAL_BYTES + SZ))
    case "$f" in
        *.raw|*.raw.gz|*.zip|archive_local/*)
            echo "    [CANH BAO - FILE CAM] $f ($SZ bytes)"
            BAD_FILES=$((BAD_FILES + 1))
            ;;
    esac
    if [ "$SZ" -gt 5242880 ]; then
        echo "    [CANH BAO - FILE > 5MB] $f ($SZ bytes)"
        LARGE_FILES=$((LARGE_FILES + 1))
    fi
done <<< "$CANDIDATES"

TOTAL_MB="$(awk -v b="$TOTAL_BYTES" 'BEGIN { printf "%.2f", b / 1048576 }')"
FILE_COUNT="$(printf '%s\n' "$CANDIDATES" | grep -c . || true)"
echo "    Tong so file:     $FILE_COUNT"
echo "    Tong dung luong:  ${TOTAL_MB} MB (khong tinh .git/ va archive_local/)"
echo "    File cam (.raw/.zip/archive_local): $BAD_FILES"
echo "    File > 5 MB:      $LARGE_FILES"

echo ""
echo ">>> [4/4] Tom tat git status --short (toi da 50 dong):"
git status --short | head -n 50
STATUS_TOTAL="$(git status --short | wc -l)"
if [ "$STATUS_TOTAL" -gt 50 ]; then
    echo "    ... (tong cong $STATUS_TOTAL dong)"
fi

if [ "$BAD_FILES" -gt 0 ]; then
    echo ""
    echo "CANH BAO: Phat hien file cam trong danh sach se commit. Kiem tra lai .gitignore!" >&2
    exit 1
fi

if [ "$DRY_RUN" -eq 1 ]; then
    echo ""
    echo "=== CHE DO --check HOAN TAT (CHUA commit, CHUA push) ==="
    echo "Khi san sang day len GitHub, chay:"
    echo "  ./scripts/push_github.sh \"$MSG\""
    exit 0
fi

echo ""
echo "Chuan bi commit voi thong diep:"
echo "  \"$MSG\""
echo "va push len origin/$BRANCH."
read -r -p "Ban co chac chan muon thuc hien? [y/N]: " ANS
case "$ANS" in
    y|Y|yes|YES)
        git add -A
        git commit -m "$MSG"
        git push origin "$BRANCH"
        echo "THANH CONG: Da day ban Final len GitHub (origin/$BRANCH)!"
        ;;
    *)
        echo "Da huy. Khong co thay doi nao duoc commit hay push."
        exit 0
        ;;
esac
