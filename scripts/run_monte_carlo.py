#!/usr/bin/env python3
"""
Industry-standard SKY130 PVT + Monte Carlo Mismatch (`tt_mm`, `ss_mm`, `ff_mm`, N=200 runs/corner)
verification on the finalized Xschem netlist (`tb_dcdl_7bit_specB.spice`).

- Uses official SKY130 mismatch libraries (`tt_mm`, `ss_mm`, `ff_mm`: Pelgrom Vth/u0/tox/dW/dL per device).
- RAM-safe: runs 1 corner at a time, max 4 workers x 50 runs (`set num_threads=1`, `OMP_NUM_THREADS=1`,
  `.save v(in) v(out)`, `destroy all` every code -> < 150 MB peak RAM total).
- Evaluates 8 key codes per MC sample: 0, 7, 8, 63, 64, 119, 120, 127
  -> extracts Range, Avg LSB, and the 3 worst-case 4T+3B major carry transitions
     (7->8, 63->64, 119->120) for strict PVT + MC 3-sigma monotonicity & DNL verification.

Usage:
  python3 scripts/run_monte_carlo.py                 # Run all 3 corners: tt_mm, ss_mm, ff_mm (600 runs)
  python3 scripts/run_monte_carlo.py --skip-existing # Reuse existing worker .dat files if present
  python3 scripts/run_monte_carlo.py --post-only     # Re-aggregate & re-plot from existing worker .dat files
  python3 scripts/run_monte_carlo.py --corners ss,ff # Run only selected corners

Outputs:
  - results/monte_carlo_summary.txt
  - results/monte_carlo_200runs_tt_mm.dat  (also synced to results/monte_carlo_200runs.dat)
  - results/monte_carlo_200runs_ss_mm.dat
  - results/monte_carlo_200runs_ff_mm.dat
  - results/monte_carlo_200runs.raw        (GAW-ready: all 3 PVT+MC corners in 1 file)
  - results/monte_carlo_histograms.png     (3x3 PVT+MC comparison dashboard)
"""
from __future__ import annotations

import argparse
import math
import os
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

WORK = Path(__file__).resolve().parent.parent
BASE_SPICE = WORK / "spice" / "tb_dcdl_7bit_specB.spice"
TMP_DIR = WORK / "spice" / "archive_exploration"
RES_DIR = WORK / "results"
DATA_DIR = RES_DIR / "data"
RAW_DIR = RES_DIR / "raw"
PLOT_DIR = RES_DIR / "plots"
REP_DIR = RES_DIR / "reports"

N_WORKERS = 4
RUNS_PER_WORKER = 50  # 4 * 50 = 200 MC runs per corner
CODES = [0, 7, 8, 63, 64, 119, 120, 127]

CORNER_SPECS = {
    "tt": {
        "lib": "tt_mm",
        "label": "TT_MM (27C, 1.80V)",
        "short": "TT 27C/1.80V",
        "temp": 27.0,
        "vdd": 1.80,
        "tstop": "1.25n",
        "range_min": 64.3,
        "seed_base": 20261201,
        "color": "#1A73A0",
    },
    "ss": {
        "lib": "ss_mm",
        "label": "SS_MM (125C, 1.62V)",
        "short": "SS 125C/1.62V",
        "temp": 125.0,
        "vdd": 1.62,
        "tstop": "1.50n",
        "range_min": 45.0,
        "seed_base": 20261251,
        "color": "#D93025",
    },
    "ff": {
        "lib": "ff_mm",
        "label": "FF_MM (-40C, 1.98V)",
        "short": "FF -40C/1.98V",
        "temp": -40.0,
        "vdd": 1.98,
        "tstop": "1.20n",
        "range_min": 45.0,
        "seed_base": 20261301,
        "color": "#137333",
    },
}


def write_binary_raw(path: Path, title: str, var_names: list[str], var_types: list[str], cols: list[np.ndarray]) -> None:
    nvars = len(var_names)
    npts = len(cols[0])
    header = (
        f"Title: {title}\n"
        f"Date: SKY130 DCDL PVT+Monte Carlo Analysis\n"
        f"Plotname: {title}\n"
        f"Flags: real\n"
        f"No. Variables: {nvars}\n"
        f"No. Points: {npts}\n"
        f"Variables:\n"
    )
    for i, (vn, vt) in enumerate(zip(var_names, var_types)):
        header += f"\t{i}\t{vn}\t{vt}\n"
    header += "Binary:\n"
    mat = np.column_stack(cols).astype("<f8")
    with path.open("wb") as f:
        f.write(header.encode("ascii"))
        f.write(mat.tobytes())


def make_worker_spice(base_text: str, ckey: str, wid: int, n_runs: int) -> tuple[Path, Path]:
    cfg = CORNER_SPECS[ckey]
    lib = cfg["lib"]
    temp = cfg["temp"]
    vdd = cfg["vdd"]
    vth = vdd / 2.0
    tstop = cfg["tstop"]

    sp_out = TMP_DIR / f"mc_{lib}_w{wid}.spice"
    dat_out = TMP_DIR / f"mc_{lib}_w{wid}.dat"

    txt = base_text
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {lib}")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd:.4g}")
    txt = txt.replace(
        "VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
        f"VIN IN_RAW 0 PULSE(0 {vdd:.4g} 0.25n 40p 40p 0.6n 1.6n)",
    )
    txt = txt.replace(".temp 27", f".temp {temp:.4g}\n.option num_threads=1\n.save v(in) v(out)")

    code_blocks = []
    for c in CODES:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"    alter @va{b}[dc] = {bits[b]*vdd:.4g}" for b in range(7))
        code_blocks.append(f"""{alters}
    tran 1p {tstop} 0 3p
    meas tran tr_{c} TRIG v(IN) VAL={vth:.4g} RISE=1 TARG v(OUT) VAL={vth:.4g} RISE=1
    let d_{c} = tr_{c} * 1e12
    set s_{c} = $&d_{c}
    destroy all""")

    all_codes_str = "\n".join(code_blocks)
    seed = cfg["seed_base"] + wid * 9973

    ctrl = f""".control
set num_threads=1
set filetype=ascii
set seed = {seed}
echo "run t0 t7 t8 t63 t64 t119 t120 t127" > {dat_out}

set mc_idx = 1
while $mc_idx <= {n_runs}
  reset
{all_codes_str}
  echo "$mc_idx $s_0 $s_7 $s_8 $s_63 $s_64 $s_119 $s_120 $s_127" >> {dat_out}
  set mc_idx = `echo "$mc_idx + 1" | bc`
end

quit
.endc"""

    mod_txt = re.sub(r"\.control.*?\.endc", ctrl, txt, flags=re.S)
    sp_out.write_text(mod_txt, encoding="utf-8")
    return sp_out, dat_out


def run_worker(ckey: str, wid: int, sp_path: Path, dat_path: Path) -> tuple[int, np.ndarray, float]:
    t0 = time.time()
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run(
        ["ngspice", "-b", str(sp_path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    dt = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"MC [{ckey}] worker {wid} failed (rc={r.returncode}): {r.stderr[-600:]}")
    arr = np.loadtxt(dat_path, skiprows=1)
    return wid, arr, dt


def run_or_load_corner(ckey: str, base_text: str, skip_existing: bool, post_only: bool) -> dict:
    cfg = CORNER_SPECS[ckey]
    lib = cfg["lib"]
    worker_dats = [TMP_DIR / f"mc_{lib}_w{w}.dat" for w in range(N_WORKERS)]
    have_all = all(p.exists() and p.stat().st_size > 200 for p in worker_dats)

    all_rows = []
    if post_only or (skip_existing and have_all):
        if not have_all:
            raise FileNotFoundError(f"Missing worker .dat files for {lib} in {TMP_DIR}")
        print(f"[REUSE] Loading existing {lib} ({N_WORKERS} workers)...")
        for p in worker_dats:
            all_rows.append(np.loadtxt(p, skiprows=1))
    else:
        jobs = [make_worker_spice(base_text, ckey, w, RUNS_PER_WORKER) for w in range(N_WORKERS)]
        total_runs = N_WORKERS * RUNS_PER_WORKER
        print(f"Running SKY130 {cfg['label']} Monte Carlo ({total_runs} samples, {N_WORKERS} workers, RAM-safe)...")
        with ThreadPoolExecutor(max_workers=N_WORKERS) as ex:
            futs = [ex.submit(run_worker, ckey, w, sp, dat) for w, (sp, dat) in enumerate(jobs)]
            for fut in futs:
                wid, arr, dt = fut.result()
                print(f"  [{lib}] Finished worker {wid} ({len(arr)} runs) in {dt:.1f}s")
                all_rows.append(arr)

    data = np.vstack(all_rows)
    n = len(data)
    t0, t7, t8, t63, t64, t119, t120, t127 = [data[:, i] for i in range(1, 9)]

    rng = t127 - t0
    lsb = rng / 127.0

    step_7_8 = t8 - t7
    step_63_64 = t64 - t63
    step_119_120 = t120 - t119

    dnl_7_8 = (step_7_8 - lsb) / lsb
    dnl_63_64 = (step_63_64 - lsb) / lsb
    dnl_119_120 = (step_119_120 - lsb) / lsb

    mono_7_8 = int(np.sum(step_7_8 > 0))
    mono_63_64 = int(np.sum(step_63_64 > 0))
    mono_119_120 = int(np.sum(step_119_120 > 0))
    mono_all = int(np.sum((step_7_8 > 0) & (step_63_64 > 0) & (step_119_120 > 0)))

    # Save cleanly aligned 200-run .dat for this corner
    dat_all = DATA_DIR / f"monte_carlo_200runs_{lib}.dat"
    hdr = (
        f"{'run':>4s}  {'Range(ps)':>10s}  {'LSB(ps)':>8s}  {'St_7_8':>8s}  {'St_63_64':>8s}  "
        f"{'St_119_120':>10s}  {'DNL_7_8':>9s}  {'DNL_63_64':>9s}  {'DNL_119_120':>11s}"
    )
    out_lines = [hdr]
    for i in range(n):
        out_lines.append(
            f"{i+1:4d}  {rng[i]:10.4f}  {lsb[i]:8.4f}  {step_7_8[i]:8.4f}  {step_63_64[i]:8.4f}  "
            f"{step_119_120[i]:10.4f}  {dnl_7_8[i]:+9.4f}  {dnl_63_64[i]:+9.4f}  {dnl_119_120[i]:+11.4f}"
        )
    dat_all.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    if ckey == "tt":
        pass  # TT data saved cleanly in results/data/monte_carlo_200runs_tt_mm.dat

    def stats(x: np.ndarray):
        mu = float(np.mean(x))
        sd = float(np.std(x, ddof=1))
        return mu, sd, abs(mu) + 3.0 * sd, float(np.min(x)), float(np.max(x))

    s_rng = stats(rng)
    s_lsb = stats(lsb)
    s_d1 = stats(dnl_7_8)
    s_d2 = stats(dnl_63_64)
    s_d3 = stats(dnl_119_120)

    # Monotonicity 3-sigma check: DNL_min(3s) = mu - 3*sigma must be > -1.0 LSB (Step > 0)
    mono_margins_sig = [
        (1.0 + s_d1[0]) / s_d1[1],
        (1.0 + s_d2[0]) / s_d2[1],
        (1.0 + s_d3[0]) / s_d3[1],
    ]
    min_mono_sigma = min(mono_margins_sig)
    worst_dnl_3s_low = min(s_d1[0] - 3 * s_d1[1], s_d2[0] - 3 * s_d2[1], s_d3[0] - 3 * s_d3[1])
    worst_3sig_abs = max(s_d1[2], s_d2[2], s_d3[2])
    worst_3sig_pure = max(s_d1[1], s_d2[1], s_d3[1]) * 3.0

    return {
        "ckey": ckey,
        "cfg": cfg,
        "n": n,
        "rng": rng,
        "lsb": lsb,
        "dnl_7_8": dnl_7_8,
        "dnl_63_64": dnl_63_64,
        "dnl_119_120": dnl_119_120,
        "s_rng": s_rng,
        "s_lsb": s_lsb,
        "s_d1": s_d1,
        "s_d2": s_d2,
        "s_d3": s_d3,
        "mono_7_8": mono_7_8,
        "mono_63_64": mono_63_64,
        "mono_119_120": mono_119_120,
        "mono_all": mono_all,
        "min_mono_sigma": min_mono_sigma,
        "worst_dnl_3s_low": worst_dnl_3s_low,
        "worst_3sig_abs": worst_3sig_abs,
        "worst_3sig_pure": worst_3sig_pure,
        "mono_pass": (mono_all == n) and (worst_dnl_3s_low > -1.0),
        "dnl_bonus_pass": (worst_3sig_abs <= 0.30),
    }


def main():
    parser = argparse.ArgumentParser(description="SKY130 PVT + Monte Carlo Mismatch (tt_mm, ss_mm, ff_mm)")
    parser.add_argument("--corners", default="tt,ss,ff", help="Comma-separated corners from {tt,ss,ff}")
    parser.add_argument("--skip-existing", action="store_true", help="Reuse existing worker .dat files if available")
    parser.add_argument("--post-only", action="store_true", help="Re-aggregate & re-plot from existing worker .dat files")
    args = parser.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    for _d in (DATA_DIR, RAW_DIR, PLOT_DIR, REP_DIR):
        _d.mkdir(parents=True, exist_ok=True)

    ckeys = [c.strip().lower() for c in args.corners.split(",") if c.strip()]
    base_text = BASE_SPICE.read_text(encoding="utf-8")

    results = []
    for ck in ckeys:
        if ck not in CORNER_SPECS:
            raise SystemExit(f"Unknown corner '{ck}'. Valid: {list(CORNER_SPECS.keys())}")
        results.append(run_or_load_corner(ck, base_text, args.skip_existing, args.post_only))

    # Build combined GAW-ready binary .raw containing all evaluated corners
    n_pts = results[0]["n"]
    run_axis = np.arange(1, n_pts + 1, dtype=float)
    raw_names = ["run"]
    raw_types = ["notype"]
    raw_cols = [run_axis]
    for res in results:
        tag = res["ckey"]
        raw_names += [
            f"{tag}_dnl_7_8_lsb",
            f"{tag}_dnl_63_64_lsb",
            f"{tag}_dnl_119_120_lsb",
            f"{tag}_range_ps",
            f"{tag}_lsb_ps",
        ]
        raw_types += ["notype"] * 5
        raw_cols += [res["dnl_7_8"], res["dnl_63_64"], res["dnl_119_120"], res["rng"], res["lsb"]]
    write_binary_raw(
        RAW_DIR / "monte_carlo_200runs.raw",
        f"SKY130 PVT+MC Mismatch ({','.join(ckeys)}, N={n_pts} Runs/Corner) - DNL and Range",
        raw_names,
        raw_types,
        raw_cols,
    )

    # Build comprehensive aligned summary report
    total_samples = sum(r["n"] for r in results)
    all_mono_pass = all(r["mono_pass"] for r in results)
    rep_lines = [
        "=======================================================================================================",
        f"SKY130 7-BIT DCDL (SPEC B) - PVT + MONTE CARLO MISMATCH REPORT (N={n_pts} RUNS/CORNER, TOTAL={total_samples} RUNS)",
        "=======================================================================================================",
        "",
        "SUMMARY TABLE ACROSS PVT + MC CORNERS (Spec B: Monotonic at PVT + MC 3-sigma -> DNL > -1.0 LSB)",
        f"{'Corner':<20s}  {'N':>4s}  {'Range_mu':>9s}  {'LSB_mu':>8s}  {'3s_pure':>8s}  {'|mu|+3s':>8s}  {'Min_3s_DNL':>10s}  {'MonoMargin':>10s}  {'Yield':>9s}  {'Status':>6s}",
        "-" * 107,
    ]
    for r in results:
        cfg = r["cfg"]
        st = "PASS" if r["mono_pass"] else "FAIL"
        rep_lines.append(
            f"{cfg['label']:<20s}  {r['n']:4d}  {r['s_rng'][0]:7.2f}ps  {r['s_lsb'][0]:6.4f}ps  "
            f"{r['worst_3sig_pure']:8.4f}  {r['worst_3sig_abs']:8.4f}  {r['worst_dnl_3s_low']:+10.4f}  "
            f"{r['min_mono_sigma']:9.1f}s  {r['mono_all']:3d}/{r['n']:<3d}    {st:>6s}"
        )
    rep_lines.append("-" * 107)
    rep_lines.append(
        f"OVERALL PVT + MC 3-SIGMA MONOTONICITY : {'PASS' if all_mono_pass else 'FAIL'} "
        f"({sum(r['mono_all'] for r in results)}/{total_samples} = "
        f"{100.0*sum(r['mono_all'] for r in results)/total_samples:.1f}% monotonic, "
        f"min safety margin = {min(r['min_mono_sigma'] for r in results):.1f} sigma)"
    )

    # Detailed per-corner breakdown
    for r in results:
        cfg = r["cfg"]
        n = r["n"]
        s_rng, s_lsb, s_d1, s_d2, s_d3 = r["s_rng"], r["s_lsb"], r["s_d1"], r["s_d2"], r["s_d3"]
        rng_spec = f">= {cfg['range_min']:.1f} ps"
        rep_lines += [
            "",
            "=======================================================================================================",
            f"DETAIL: {cfg['label']} (PDK: {cfg['lib']}, N={n} RUNS)",
            "=======================================================================================================",
            f"{'Metric':<20s}  {'Mean':>9s}  {'Sigma(1s)':>10s}  {'3*Sigma':>9s}  {'|Mean|+3s':>10s}  {'Min':>9s}  {'Max':>9s}  {'Reference':>12s}",
            "-" * 103,
            f"{'Range (ps)':<20s}  {s_rng[0]:9.3f}  {s_rng[1]:10.4f}  {3*s_rng[1]:9.4f}  {'-':>10s}  {s_rng[3]:9.3f}  {s_rng[4]:9.3f}  {rng_spec:>12s}",
            f"{'Avg LSB (ps)':<20s}  {s_lsb[0]:9.4f}  {s_lsb[1]:10.4f}  {3*s_lsb[1]:9.4f}  {'-':>10s}  {s_lsb[3]:9.4f}  {s_lsb[4]:9.4f}  {'<= 1.00 ps':>12s}",
            f"{'DNL 7->8 (LSB)':<20s}  {s_d1[0]:+9.4f}  {s_d1[1]:10.4f}  {3*s_d1[1]:9.4f}  {s_d1[2]:10.4f}  {s_d1[3]:+9.4f}  {s_d1[4]:+9.4f}  {'> -1.00 LSB':>12s}",
            f"{'DNL 63->64 (LSB)':<20s}  {s_d2[0]:+9.4f}  {s_d2[1]:10.4f}  {3*s_d2[1]:9.4f}  {s_d2[2]:10.4f}  {s_d2[3]:+9.4f}  {s_d2[4]:+9.4f}  {'> -1.00 LSB':>12s}",
            f"{'DNL 119->120 (LSB)':<20s}  {s_d3[0]:+9.4f}  {s_d3[1]:10.4f}  {3*s_d3[1]:9.4f}  {s_d3[2]:10.4f}  {s_d3[3]:+9.4f}  {s_d3[4]:+9.4f}  {'> -1.00 LSB':>12s}",
            "-" * 103,
            f"Monotonicity Yield   : {r['mono_all']}/{n} ({100.0*r['mono_all']/n:.1f}%)  "
            f"[7->8: {r['mono_7_8']}/{n}, 63->64: {r['mono_63_64']}/{n}, 119->120: {r['mono_119_120']}/{n}] -> {'PASS' if r['mono_pass'] else 'FAIL'}",
            f"Worst 3*Sigma (pure) : {r['worst_3sig_pure']:.4f} LSB   |   Worst |Mean|+3*Sigma : {r['worst_3sig_abs']:.4f} LSB   |   "
            f"Mono Margin: {r['min_mono_sigma']:.1f} sigma",
        ]

    rep_txt = "\n".join(rep_lines) + "\n"
    (REP_DIR / "monte_carlo_summary.txt").write_text(rep_txt, encoding="utf-8")
    print("\n" + rep_txt)

    if not HAS_MPL:
        print("[WARN] matplotlib not installed; skipped PNG plot generation.")
        return

    # Plot publication-grade multi-corner PVT+MC histogram dashboard (N_corners rows x 3 major carries)
    nrows = len(results)
    fig, axes = plt.subplots(nrows, 3, figsize=(15.0, 3.6 * nrows + 1.0), dpi=160, squeeze=False)
    fig.suptitle(
        f"SKY130 7-bit DCDL (Spec B) — PVT + Monte Carlo Mismatch Verification (N={n_pts} Runs/Corner)",
        fontsize=13.5,
        fontweight="bold",
        y=0.985,
    )

    col_titles = ["Major Carry DNL: 7 → 8 (LSB)", "Major Carry DNL: 63 → 64 (LSB)", "Major Carry DNL: 119 → 120 (LSB)"]
    for ri, r in enumerate(results):
        cfg = r["cfg"]
        arrays = [r["dnl_7_8"], r["dnl_63_64"], r["dnl_119_120"]]
        for ci, arr in enumerate(arrays):
            ax = axes[ri, ci]
            mu = float(np.mean(arr))
            sd = float(np.std(arr, ddof=1))
            ax.hist(arr, bins=22, density=True, color=cfg["color"], alpha=0.55, edgecolor="white")
            xs = np.linspace(arr.min() - sd, arr.max() + sd, 200)
            gauss = (1.0 / (sd * math.sqrt(2.0 * math.pi))) * np.exp(-0.5 * ((xs - mu) / sd) ** 2)
            ax.plot(
                xs,
                gauss,
                color="#191E26",
                lw=2.0,
                label=f"μ={mu:+.3f}, σ={sd:.3f}\n3σ={3*sd:.3f}, |μ|+3σ={abs(mu)+3*sd:.3f}",
            )
            ax.axvline(0.30, color="#E71F31", ls="--", lw=1.2, alpha=0.85, label="±0.30 LSB ref")
            ax.axvline(-0.30, color="#E71F31", ls="--", lw=1.2, alpha=0.85)
            ax.axvline(0.0, color="#555555", ls=":", lw=0.9)
            if ri == 0:
                ax.set_title(col_titles[ci], fontsize=10.5, fontweight="bold")
            if ci == 0:
                ax.set_ylabel(f"{cfg['short']}\n(Density)", fontsize=9.5, fontweight="bold")
            if ri == nrows - 1:
                ax.set_xlabel("DNL (LSB)")
            ax.grid(True, alpha=0.28)
            ax.legend(fontsize=7.8, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.955])
    png_path = PLOT_DIR / "monte_carlo_histograms.png"
    plt.savefig(png_path, dpi=160)
    plt.close(fig)
    print(f"Saved PVT+MC Monte Carlo histograms: {png_path}")


if __name__ == "__main__":
    main()
