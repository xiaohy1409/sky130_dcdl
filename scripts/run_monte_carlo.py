#!/usr/bin/env python3
"""
Industry-standard SKY130 Monte Carlo Mismatch (`tt_mm`, N=200 runs) verification
on the finalized 5/5 PVT PASS Xschem netlist (`tb_dcdl_7bit_specB.spice`).

- Uses official SKY130 `tt_mm` mismatch library (Pelgrom Vth/u0/tox/dW/dL per device).
- RAM-safe: `.save v(in) v(out)` + `destroy all` after every single code (< 50 MB total RAM).
- Parallel: 4 workers x 50 runs = 200 independent MC samples (`set num_threads=1`).
- Evaluates 8 key codes per MC sample: 0, 7, 8, 63, 64, 119, 120, 127
  -> extracts Range, LSB, and the 3 worst-case 4T+3B major carry transitions
     (7->8, 63->64, 119->120) for strict monotonicity & 3-sigma DNL <= 0.30 LSB!

Outputs:
  - spec_b_work/results/monte_carlo_summary.txt
  - spec_b_work/results/monte_carlo_200runs.dat
  - spec_b_work/results/monte_carlo_histograms.png
  - spec_b_work/results/monte_carlo_200runs.raw  (GAW-ready)
"""
import math
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WORK = Path(__file__).resolve().parent.parent
BASE_SPICE = WORK / "spice" / "tb_dcdl_7bit_specB.spice"
TMP_DIR = WORK / "spice" / "archive_exploration"
RES_DIR = WORK / "results"

N_WORKERS = 4
RUNS_PER_WORKER = 50  # 4 * 50 = 200 MC runs
CODES = [0, 7, 8, 63, 64, 119, 120, 127]


def write_binary_raw(path: Path, title: str, var_names: list[str], var_types: list[str], cols: list[np.ndarray]) -> None:
    nvars = len(var_names)
    npts = len(cols[0])
    header = (
        f"Title: {title}\n"
        f"Date: SKY130 DCDL Monte Carlo Analysis\n"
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


def make_worker_spice(base_text: str, wid: int, n_runs: int) -> tuple[Path, Path]:
    sp_out = TMP_DIR / f"mc_tt_mm_w{wid}.spice"
    dat_out = TMP_DIR / f"mc_tt_mm_w{wid}.dat"

    txt = base_text
    # Switch PDK corner from tt -> tt_mm (official SKY130 Monte Carlo mismatch!)
    txt = txt.replace("sky130.lib.spice tt", "sky130.lib.spice tt_mm")
    txt = txt.replace(".temp 27", ".temp 27\n.option num_threads=1\n.save v(in) v(out)")

    # Build unrolled 8-code measurement block inside each MC sample loop
    code_blocks = []
    for c in CODES:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"    alter @va{b}[dc] = {bits[b]*1.8:.1f}" for b in range(7))
        code_blocks.append(f"""{alters}
    tran 1p 1.25n 0 3p
    meas tran tr_{c} TRIG v(IN) VAL=0.9 RISE=1 TARG v(OUT) VAL=0.9 RISE=1
    let d_{c} = tr_{c} * 1e12
    set s_{c} = $&d_{c}
    destroy all""")

    all_codes_str = "\n".join(code_blocks)
    seed = 20261201 + wid * 9973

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


def run_worker(wid: int, sp_path: Path, dat_path: Path) -> tuple[int, np.ndarray, float]:
    t0 = time.time()
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run(["ngspice", "-b", str(sp_path)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env=env)
    dt = time.time() - t0
    if r.returncode != 0:
        raise RuntimeError(f"MC worker {wid} failed (rc={r.returncode}): {r.stderr[-600:]}")
    arr = np.loadtxt(dat_path, skiprows=1)
    return wid, arr, dt


def main():
    import sys
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)

    all_rows = []
    if "--post-only" in sys.argv:
        for w in range(N_WORKERS):
            arr = np.loadtxt(TMP_DIR / f"mc_tt_mm_w{w}.dat", skiprows=1)
            all_rows.append(arr)
    else:
        base_text = BASE_SPICE.read_text()
        jobs = [make_worker_spice(base_text, w, RUNS_PER_WORKER) for w in range(N_WORKERS)]
        total_runs = N_WORKERS * RUNS_PER_WORKER
        print(f"Running SKY130 tt_mm Monte Carlo ({total_runs} samples across {N_WORKERS} workers, RAM-safe)...")
        with ThreadPoolExecutor(max_workers=N_WORKERS) as ex:
            futs = [ex.submit(run_worker, w, sp, dat) for w, (sp, dat) in enumerate(jobs)]
            for fut in futs:
                wid, arr, dt = fut.result()
                print(f"  Finished MC worker {wid} ({len(arr)} runs) in {dt:.1f}s")
                all_rows.append(arr)

    data = np.vstack(all_rows)
    n = len(data)
    t0   = data[:, 1]
    t7   = data[:, 2]
    t8   = data[:, 3]
    t63  = data[:, 4]
    t64  = data[:, 5]
    t119 = data[:, 6]
    t120 = data[:, 7]
    t127 = data[:, 8]

    rng = t127 - t0
    lsb = rng / 127.0

    step_7_8     = t8 - t7
    step_63_64   = t64 - t63
    step_119_120 = t120 - t119

    dnl_7_8     = (step_7_8 - lsb) / lsb
    dnl_63_64   = (step_63_64 - lsb) / lsb
    dnl_119_120 = (step_119_120 - lsb) / lsb

    mono_7_8     = int(np.sum(step_7_8 > 0))
    mono_63_64   = int(np.sum(step_63_64 > 0))
    mono_119_120 = int(np.sum(step_119_120 > 0))
    mono_all     = int(np.sum((step_7_8 > 0) & (step_63_64 > 0) & (step_119_120 > 0)))

    # Save cleanly aligned 200-run .dat
    dat_all = RES_DIR / "monte_carlo_200runs.dat"
    hdr = f"{'run':>4s}  {'Range(ps)':>10s}  {'LSB(ps)':>8s}  {'St_7_8':>8s}  {'St_63_64':>8s}  {'St_119_120':>10s}  {'DNL_7_8':>9s}  {'DNL_63_64':>9s}  {'DNL_119_120':>11s}"
    out_lines = [hdr]
    for i in range(n):
        out_lines.append(
            f"{i+1:4d}  {rng[i]:10.4f}  {lsb[i]:8.4f}  {step_7_8[i]:8.4f}  {step_63_64[i]:8.4f}  "
            f"{step_119_120[i]:10.4f}  {dnl_7_8[i]:+9.4f}  {dnl_63_64[i]:+9.4f}  {dnl_119_120[i]:+11.4f}"
        )
    dat_all.write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    # Save GAW-ready binary .raw
    run_axis = np.arange(1, n + 1, dtype=float)
    write_binary_raw(
        RES_DIR / "monte_carlo_200runs.raw",
        f"SKY130 tt_mm Monte Carlo ({n} Runs) - DNL and Range",
        ["run", "dnl_7_8_lsb", "dnl_63_64_lsb", "dnl_119_120_lsb", "range_ps", "lsb_ps"],
        ["notype", "notype", "notype", "notype", "notype", "notype"],
        [run_axis, dnl_7_8, dnl_63_64, dnl_119_120, rng, lsb],
    )

    # Build aligned summary report
    def stats(x):
        mu = float(np.mean(x))
        sd = float(np.std(x, ddof=1))
        return mu, sd, abs(mu) + 3.0 * sd, float(np.min(x)), float(np.max(x))

    s_rng = stats(rng)
    s_lsb = stats(lsb)
    s_d1  = stats(dnl_7_8)
    s_d2  = stats(dnl_63_64)
    s_d3  = stats(dnl_119_120)

    worst_3sig_dnl = max(s_d1[2], s_d2[2], s_d3[2])
    worst_3sig_sigma = max(s_d1[1], s_d2[1], s_d3[1]) * 3.0
    mono_pass = (mono_all == n)
    dnl_pass = (worst_3sig_dnl <= 0.30)

    rep_lines = [
        "=======================================================================================================",
        f"SKY130 7-BIT DCDL (SPEC B) — MONTE CARLO MISMATCH REPORT (PDK: tt_mm, TT 27C 1.80V, N={n} RUNS)",
        "=======================================================================================================",
        f"{'Metric':<20s}  {'Mean':>9s}  {'Sigma(1s)':>10s}  {'3*Sigma':>9s}  {'|Mean|+3s':>10s}  {'Min':>9s}  {'Max':>9s}  {'Spec B':>12s}",
        "-" * 103,
        f"{'Range (ps)':<20s}  {s_rng[0]:9.3f}  {s_rng[1]:10.4f}  {3*s_rng[1]:9.4f}  {'—':>10s}  {s_rng[3]:9.3f}  {s_rng[4]:9.3f}  {'>= 64.3 ps':>12s}",
        f"{'Avg LSB (ps)':<20s}  {s_lsb[0]:9.4f}  {s_lsb[1]:10.4f}  {3*s_lsb[1]:9.4f}  {'—':>10s}  {s_lsb[3]:9.4f}  {s_lsb[4]:9.4f}  {'<= 1.00 ps':>12s}",
        f"{'DNL 7->8 (LSB)':<20s}  {s_d1[0]:+9.4f}  {s_d1[1]:10.4f}  {3*s_d1[1]:9.4f}  {s_d1[2]:10.4f}  {s_d1[3]:+9.4f}  {s_d1[4]:+9.4f}  {'<= 0.30 LSB':>12s}",
        f"{'DNL 63->64 (LSB)':<20s}  {s_d2[0]:+9.4f}  {s_d2[1]:10.4f}  {3*s_d2[1]:9.4f}  {s_d2[2]:10.4f}  {s_d2[3]:+9.4f}  {s_d2[4]:+9.4f}  {'<= 0.30 LSB':>12s}",
        f"{'DNL 119->120 (LSB)':<20s}  {s_d3[0]:+9.4f}  {s_d3[1]:10.4f}  {3*s_d3[1]:9.4f}  {s_d3[2]:10.4f}  {s_d3[3]:+9.4f}  {s_d3[4]:+9.4f}  {'<= 0.30 LSB':>12s}",
        "-" * 103,
        f"Monotonicity Yield   : {mono_all}/{n} ({100.0*mono_all/n:.1f}%)  [7->8: {mono_7_8}/{n}, 63->64: {mono_63_64}/{n}, 119->120: {mono_119_120}/{n}] -> {'PASS' if mono_pass else 'FAIL'}",
        f"Worst 3*Sigma (pure) : {worst_3sig_sigma:.4f} LSB   |   Worst |Mean|+3*Sigma : {worst_3sig_dnl:.4f} LSB (Spec <= 0.30 LSB) -> {'PASS' if dnl_pass else 'FAIL'}",
        f"OVERALL MC 3-SIGMA   : {'PASS' if (mono_pass and dnl_pass) else 'CHECK'}",
    ]
    rep_txt = "\n".join(rep_lines) + "\n"
    (RES_DIR / "monte_carlo_summary.txt").write_text(rep_txt, encoding="utf-8")
    print("\n" + rep_txt)

    # Plot 2x2 publication-grade Monte Carlo histograms
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 8.6), dpi=160)
    fig.suptitle(f"SKY130 7-bit DCDL (Spec B) — Monte Carlo Mismatch Verification (tt_mm, N={n} Runs)",
                 fontsize=13, fontweight="bold", y=0.98)

    panels = [
        (axes[0, 0], dnl_7_8,     "1. Major Carry DNL: 7 → 8 (LSB)",     "#1A73A0", True),
        (axes[0, 1], dnl_63_64,   "2. Major Carry DNL: 63 → 64 (LSB)",   "#137333", True),
        (axes[1, 0], dnl_119_120, "3. Major Carry DNL: 119 → 120 (LSB)", "#E67E22", True),
        (axes[1, 1], rng,         "4. Tuning Range 0 → 127 (ps)",        "#7B1FA2", False),
    ]
    for ax, arr, title, col, is_dnl in panels:
        mu = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        ax.hist(arr, bins=22, density=True, color=col, alpha=0.55, edgecolor="white", label=f"N={n} MC runs")
        xs = np.linspace(arr.min() - sd, arr.max() + sd, 200)
        gauss = (1.0 / (sd * math.sqrt(2.0 * math.pi))) * np.exp(-0.5 * ((xs - mu) / sd) ** 2)
        ax.plot(xs, gauss, color="#191E26", lw=2.2,
                label=f"Gaussian: μ={mu:+.3f}, σ={sd:.3f}\n3σ={3*sd:.3f}" if is_dnl else f"Gaussian: μ={mu:.2f} ps\nσ={sd:.3f} ps")
        if is_dnl:
            ax.axvline(0.30, color="#E71F31", ls="--", lw=1.4, label="Spec B limit (±0.30 LSB)")
            ax.axvline(-0.30, color="#E71F31", ls="--", lw=1.4)
            ax.set_xlabel("DNL (LSB)")
        else:
            ax.axvline(64.3, color="#E71F31", ls="--", lw=1.4, label="Spec B min (64.3 ps)")
            ax.set_xlabel("Tuning Range (ps)")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_ylabel("Probability Density")
        ax.grid(True, alpha=0.28)
        ax.legend(fontsize=8.3, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    png_path = RES_DIR / "monte_carlo_histograms.png"
    plt.savefig(png_path, dpi=160)
    plt.close(fig)
    print(f"Saved Monte Carlo histograms: {png_path}")


if __name__ == "__main__":
    main()
