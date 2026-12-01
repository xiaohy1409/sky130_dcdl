#!/usr/bin/env python3
"""
Reusable multi-file / multi-corner DCDL Rising-Edge Analyzer for Spec B.

Features (zero code editing needed to reuse):
  - Accepts 1 file, multiple files, globs (*.dat), or a directory.
  - Auto-detects PVT corner from filename (tt / ss / ff / sf / fs) or via --corner.
  - Applies exact Spec B pass/fail thresholds per corner (TT vs worst corners).
  - Supports flexible column headers (tp_rise_ps / t_rise_ps / rise_ps, etc.).

  - Outputs per-file: 3-subplot line dashboard (.png), text summary (.txt), metrics (.csv).
  - When analyzing >= 2 files: prints & saves a multi-file comparison table (.csv).

Examples:
  python3 spec_b_work/scripts/analyze_128codes.py spec_b_work/results/dcdl_7bit_128codes_tt.dat
  python3 spec_b_work/scripts/analyze_128codes.py spec_b_work/results/dcdl_7bit_128codes_*.dat
  python3 spec_b_work/scripts/analyze_128codes.py spec_b_work/results/ --outdir spec_b_work/results/analysis
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
import numpy as np

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

RISE_COLS = ("tp_rise_ps", "t_rise_ps", "rise_ps", "trise_ps", "tplh_ps")
FALL_COLS = ("tp_fall_ps", "t_fall_ps", "fall_ps", "tfall_ps", "tphl_ps")


def detect_corner(path: Path, override: str | None) -> str:
    if override and override.lower() != "auto":
        return override.lower()
    stem = path.stem.lower()
    for tag in ("ss", "ff", "sf", "fs", "tt"):
        if re.search(rf"(^|[_\-]){tag}([_\-\d]|$)", stem):
            return tag
    return "tt"


def align_dat_file(dat_path: Path) -> None:
    """Reformat whitespace-delimited .dat file into cleanly aligned fixed-width columns."""
    raw_lines = dat_path.read_text(encoding="utf-8-sig").splitlines()
    lines = [ln.strip() for ln in raw_lines if ln.strip() and not ln.strip().startswith(("#", "*", "//"))]
    if len(lines) < 2:
        return
    hdr = re.split(r"[\s,;]+", lines[0])
    rows = [re.split(r"[\s,;]+", ln) for ln in lines[1:]]
    if not rows or any(len(r) != len(hdr) for r in rows):
        return

    formatted_rows = []
    for r in rows:
        fr = []
        for idx, val in enumerate(r):
            h = hdr[idx].lower()
            if h == "code" or idx == 0:
                fr.append(f"{int(round(float(val))):4d}")
            elif re.fullmatch(r"b[0-9]+", h):
                fr.append(f"{int(round(float(val))):2d}")
            else:
                try:
                    fr.append(f"{float(val):12.4f}")
                except ValueError:
                    fr.append(f"{val:>12s}")
        formatted_rows.append(fr)

    col_w = [max(len(hdr[i]), *(len(r[i]) for r in formatted_rows)) for i in range(len(hdr))]
    out_lines = ["  ".join(f"{hdr[i]:>{col_w[i]}s}" for i in range(len(hdr)))]
    for r in formatted_rows:
        out_lines.append("  ".join(f"{r[i]:>{col_w[i]}s}" for i in range(len(r))))
    dat_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def load_dat(dat_path: Path):
    rows_raw = []
    for line in dat_path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if s and not s.startswith(("#", "*", "//")):
            rows_raw.append(re.split(r"[\s,;]+", s))
    if len(rows_raw) < 3:
        raise ValueError(f"{dat_path.name}: need header + at least 2 data rows")

    hdr = [h.lower() for h in rows_raw[0]]
    if "code" not in hdr:
        raise ValueError(f"{dat_path.name}: missing 'code' column in header {hdr}")
    ic = hdr.index("code")

    ir = next((hdr.index(k) for k in RISE_COLS if k in hdr), None)
    if ir is None:
        raise ValueError(f"{dat_path.name}: missing rising delay column ({RISE_COLS})")
    ifall = next((hdr.index(k) for k in FALL_COLS if k in hdr), None)

    arr = np.array([[float(x) for x in r] for r in rows_raw[1:]], dtype=float)
    order = np.argsort(arr[:, ic])
    arr = arr[order]
    code = np.rint(arr[:, ic]).astype(int)
    tr = arr[:, ir]
    tf = arr[:, ifall] if ifall is not None else None
    return code, tr, tf


def analyze_one(dat_path: Path, out_dir: Path, corner_override: str | None, no_plot: bool, align_input: bool = True) -> dict:
    corner = detect_corner(dat_path, corner_override)
    if align_input:
        align_dat_file(dat_path)
    code, tr, tf = load_dat(dat_path)

    n_codes = len(code)
    n_steps = int(code[-1] - code[0])
    if n_steps <= 0:
        raise ValueError(f"{dat_path.name}: invalid code range")

    rng = float(tr[-1] - tr[0])
    lsb = rng / n_steps
    ideal = tr[0] + (code - code[0]) * lsb

    steps = np.diff(tr)
    step_codes = code[1:]
    dnl = (steps - lsb) / lsb
    inl = (tr - ideal) / lsb

    mono = bool(np.all(steps > 0))
    bad_count = int(np.sum(steps <= 0))
    min_i = int(np.argmin(steps))
    max_i = int(np.argmax(steps))
    wdnl_i = int(np.argmax(np.abs(dnl)))
    winl_i = int(np.argmax(np.abs(inl)))

    min_step = float(steps[min_i])
    max_step = float(steps[max_i])
    max_dnl = float(np.max(np.abs(dnl)))
    max_inl = float(np.max(np.abs(inl)))
    max_skew = float(np.max(np.abs(tf - tr))) if tf is not None else float("nan")

    # Spec B checks tailored to corner
    rng_min = 64.3 if corner == "tt" else 45.0
    checks = [
        ("Max rising step <= 1.5 ps", max_step <= 1.5, f"{max_step:.4f} ps"),
        ("Max |DNL| <= 0.3 LSB", max_dnl <= 0.3, f"{max_dnl:.4f} LSB"),
        ("Max |INL| <= 0.5 LSB", max_inl <= 0.5, f"{max_inl:.4f} LSB"),
        ("Strict monotonic rising", mono, "YES" if mono else f"NO ({bad_count} bad)"),
        (f"Range >= {rng_min:.1f} ps ({corner.upper()})", rng >= rng_min, f"{rng:.4f} ps"),
    ]
    if corner == "tt":
        checks.insert(1, ("Avg rising LSB <= 1.0 ps (TT)", lsb <= 1.0, f"{lsb:.4f} ps"))
    all_pass = all(ok for _, ok, _ in checks)

    worst_order = np.argsort(np.abs(dnl))[::-1][:10]
    lines = [
        f"DCDL SPEC B — RISING-EDGE SUMMARY: {dat_path.name} [corner={corner.upper()}]",
        "=" * 70,
        f"Code coverage      : {int(code[0])}..{int(code[-1])} ({n_codes} codes, {n_steps} steps)",
        f"Rise delay 0->last : {tr[0]:.4f} -> {tr[-1]:.4f} ps",
        f"Tuning range       : {rng:.4f} ps",
        f"Endpoint Avg LSB   : {lsb:.4f} ps",
        f"Min rise step      : {min_step:+.4f} ps  ({int(code[min_i])}->{int(code[min_i+1])})",
        f"Max rise step      : {max_step:+.4f} ps  ({int(code[max_i])}->{int(code[max_i+1])})",
        f"DNL min / max      : {np.min(dnl):+.4f} / {np.max(dnl):+.4f} LSB",
        f"Max |DNL|          : {max_dnl:.4f} LSB  ({int(code[wdnl_i])}->{int(code[wdnl_i+1])})",
        f"INL min / max      : {np.min(inl):+.4f} / {np.max(inl):+.4f} LSB",
        f"Max |INL|          : {max_inl:.4f} LSB  (at code {int(code[winl_i])})",
        f"Monotonic rising   : {'YES' if mono else f'NO ({bad_count} bad steps)'}",
    ]
    if tf is not None:
        lines.append(f"Max |fall - rise|  : {max_skew:.4f} ps")

    lines += ["", f"SPEC B CHECK ({corner.upper()}) — OVERALL: {'PASS' if all_pass else 'FAIL'}"]
    for label, ok, val in checks:
        lines.append(f"  {'PASS' if ok else 'FAIL'} : {label:<34s} (got {val})")

    lines += ["", "TOP 10 WORST |DNL| TRANSITIONS", "  transition    step_ps     DNL_LSB"]
    for i in worst_order:
        lines.append(f"  {int(code[i]):3d}->{int(code[i+1]):<3d}       {steps[i]:8.4f}    {dnl[i]:+8.4f}")

    out_dir.mkdir(parents=True, exist_ok=True)
    stem = dat_path.stem
    summary_path = out_dir / f"{stem}_summary.txt"
    metrics_path = out_dir / f"{stem}_metrics.csv"
    fig_path = out_dir / f"{stem}_dashboard.png"

    summary_text = "\n".join(lines) + "\n"
    summary_path.write_text(summary_text, encoding="utf-8")
    print(summary_text)

    # Write cleanly aligned CSV (valid CSV + readable fixed-width table in any editor/GitHub)
    csv_lines = [
        f"{'code':>4s}, {'tp_rise_ps':>12s}, {'ideal_rise_ps':>13s}, {'step_ps':>10s}, {'dnl_lsb':>10s}, {'inl_lsb':>10s}"
    ]
    for i in range(n_codes):
        st_s = f"{'':>10s}" if i == 0 else f"{steps[i-1]:10.6f}"
        dn_s = f"{'':>10s}" if i == 0 else f"{dnl[i-1]:+10.6f}"
        csv_lines.append(
            f"{int(code[i]):4d}, {tr[i]:12.6f}, {ideal[i]:13.6f}, {st_s}, {dn_s}, {inl[i]:+10.6f}"
        )
    metrics_path.write_text("\n".join(csv_lines) + "\n", encoding="utf-8")

    if not no_plot:
        if not HAS_MPL:
            print(f"[WARN] matplotlib not installed in current Python; skipped plot for {dat_path.name}")
        else:
            fig, axes = plt.subplots(3, 1, figsize=(10.5, 9.5), sharex=True, constrained_layout=True)

            axes[0].plot(code, tr, color="#1f77b4", lw=1.8, label="Measured rising delay")
            axes[0].plot(code, ideal, "--", color="#d62728", lw=1.1, alpha=0.8, label=f"Ideal endpoint (LSB={lsb:.3f} ps)")
            axes[0].set_ylabel("Rising Delay (ps)")
            axes[0].set_title(
                f"{stem} [{corner.upper()}] — Range={rng:.2f} ps, LSB={lsb:.3f} ps, "
                f"Max|DNL|={max_dnl:.3f} LSB, Max|INL|={max_inl:.3f} LSB"
            )
            axes[0].grid(True, alpha=0.35)
            axes[0].legend(loc="upper left")

            axes[1].plot(step_codes, dnl, color="#2ca02c", lw=1.6, marker="o", ms=2.5, label="DNL (LSB)")
            axes[1].axhline(0.3, color="#d62728", ls="--", lw=1.2, label="Spec B limit (±0.3 LSB)")
            axes[1].axhline(-0.3, color="#d62728", ls="--", lw=1.2)
            axes[1].axhline(0.0, color="black", lw=0.7)
            axes[1].set_ylabel("DNL (LSB)")
            axes[1].grid(True, alpha=0.35)
            axes[1].legend(loc="upper right")

            axes[2].plot(code, inl, color="#9467bd", lw=1.8, marker="o", ms=2.5, label="Endpoint INL (LSB)")
            axes[2].axhline(0.5, color="#d62728", ls="--", lw=1.2, label="Spec B limit (±0.5 LSB)")
            axes[2].axhline(-0.5, color="#d62728", ls="--", lw=1.2)
            axes[2].axhline(0.0, color="black", lw=0.7)
            axes[2].set_xlabel(f"Digital Control Code ({int(code[0])}..{int(code[-1])})")
            axes[2].set_ylabel("INL (LSB)")
            axes[2].set_xlim(int(code[0]) - 1, int(code[-1]) + 1)
            axes[2].grid(True, alpha=0.35)
            axes[2].legend(loc="upper right")

            fig.savefig(fig_path, dpi=180)
            plt.close(fig)

    return {
        "file": dat_path.name,
        "corner": corner.upper(),
        "codes": n_codes,
        "range_ps": rng,
        "lsb_ps": lsb,
        "max_step_ps": max_step,
        "max_dnl_lsb": max_dnl,
        "max_inl_lsb": max_inl,
        "monotonic": "YES" if mono else "NO",
        "status": "PASS" if all_pass else "FAIL",
    }


def collect_inputs(inputs: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in inputs:
        p = Path(raw).expanduser()
        if p.is_dir():
            files.extend(sorted(p.glob("*.dat")))
        elif p.is_file():
            files.append(p)
        else:
            matches = sorted(Path().glob(raw))
            files.extend(m for m in matches if m.is_file())
    # Deduplicate preserving order
    seen, unique = set(), []
    for f in files:
        rp = f.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(f)
    return unique


def main():
    parser = argparse.ArgumentParser(
        description="Reusable multi-file / multi-corner DCDL Spec B rising-edge analyzer."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="One or more .dat files, glob patterns, or directories containing .dat files",
    )
    parser.add_argument(
        "--corner",
        default="auto",
        choices=["auto", "tt", "ss", "ff", "sf", "fs"],
        help="Override corner for Spec B thresholds (default: auto-detect from filename)",
    )
    parser.add_argument(
        "--outdir",
        default=None,
        help="Output directory (default: same directory as each input file)",
    )
    parser.add_argument("--no-plot", action="store_true", help="Skip PNG generation")
    parser.add_argument("--no-align", action="store_true", help="Do not auto-align input .dat file(s) in-place")
    args = parser.parse_args()

    files = collect_inputs(args.inputs)
    if not files:
        raise SystemExit("No .dat files found matching inputs.")

    results = []
    for f in files:
        out_dir = Path(args.outdir) if args.outdir else f.parent
        try:
            results.append(analyze_one(f, out_dir, args.corner, args.no_plot, align_input=not args.no_align))
        except Exception as exc:
            print(f"[SKIP] {f.name}: {exc}")

    if len(results) >= 2:
        # Sort logically from Fastest -> Nominal -> Slowest (ascending range_ps)
        results.sort(key=lambda r: r["range_ps"])

        def parse_cond(fname: str, corner: str) -> tuple[str, str]:
            low = fname.lower()
            if "m40c" in low:
                t_str = "-40C"
            elif "125c" in low:
                t_str = "125C"
            elif corner == "FF":
                t_str = "-40C"
            elif corner == "SS":
                t_str = "125C"
            else:
                t_str = "27C"

            if "1p98v" in low:
                v_str = "1.98V"
            elif "1p62v" in low:
                v_str = "1.62V"
            elif corner == "FF":
                v_str = "1.98V"
            elif corner == "SS":
                v_str = "1.62V"
            else:
                v_str = "1.80V"
            return t_str, v_str

        table_lines = [
            "=== MULTI-CORNER PVT COMPARISON SUMMARY (SORTED: FASTEST -> NOMINAL -> SLOWEST) ===",
            f"{'Corner':<6s}  {'Temp':>5s}  {'VDD':>5s}  {'Range(ps)':>9s}  {'LSB(ps)':>7s}  {'MaxStep':>8s}  {'|DNL|':>7s}  {'|INL|':>7s}  {'Mono':>5s}  {'SpecB':>6s}  {'File'}",
        ]
        table_lines.append("-" * 108)
        for r in results:
            t_str, v_str = parse_cond(r["file"], r["corner"])
            r["temp"] = t_str
            r["vdd"] = v_str
            table_lines.append(
                f"{r['corner']:<6s}  {t_str:>5s}  {v_str:>5s}  {r['range_ps']:9.3f}  {r['lsb_ps']:7.4f}  "
                f"{r['max_step_ps']:8.4f}  {r['max_dnl_lsb']:7.4f}  {r['max_inl_lsb']:7.4f}  "
                f"{r['monotonic']:>5s}  {r['status']:>6s}  {r['file']}"
            )
        table_lines.append("-" * 108)
        n_pass = sum(1 for r in results if r["status"] == "PASS")
        table_lines.append(
            f"OVERALL: {n_pass}/{len(results)} PASS | "
            f"Range=[{min(r['range_ps'] for r in results):.2f}, {max(r['range_ps'] for r in results):.2f}] ps | "
            f"Worst MaxStep={max(r['max_step_ps'] for r in results):.3f} ps | "
            f"Worst |DNL|={max(r['max_dnl_lsb'] for r in results):.4f} LSB | "
            f"Worst |INL|={max(r['max_inl_lsb'] for r in results):.4f} LSB"
        )
        table_text = "\n".join(table_lines) + "\n"
        print("\n" + table_text)

        comp_dir = Path(args.outdir) if args.outdir else files[0].parent
        comp_txt = comp_dir / "comparison_summary.txt"
        comp_txt.write_text(table_text, encoding="utf-8")
        comp_csv = comp_dir / "comparison_summary.csv"
        comp_csv_lines = [
            f"{'corner':<6s}, {'temp':>5s}, {'vdd':>5s}, {'range_ps':>9s}, {'lsb_ps':>8s}, "
            f"{'max_step_ps':>11s}, {'max_dnl_lsb':>11s}, {'max_inl_lsb':>11s}, "
            f"{'monotonic':>9s}, {'status':>6s}, {'codes':>5s}, {'file'}"
        ]
        for r in results:
            comp_csv_lines.append(
                f"{r['corner']:<6s}, {r['temp']:>5s}, {r['vdd']:>5s}, {r['range_ps']:9.4f}, {r['lsb_ps']:8.4f}, "
                f"{r['max_step_ps']:11.4f}, {r['max_dnl_lsb']:11.4f}, {r['max_inl_lsb']:11.4f}, "
                f"{r['monotonic']:>9s}, {r['status']:>6s}, {r['codes']:5d}, {r['file']}"
            )
        comp_csv.write_text("\n".join(comp_csv_lines) + "\n", encoding="utf-8")
        print(f"Saved sorted comparison tables: {comp_txt} and {comp_csv}")


if __name__ == "__main__":
    main()
