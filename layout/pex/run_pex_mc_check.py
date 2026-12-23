#!/usr/bin/env python3
"""
Post-Layout PEX-RC (minresist 1000) Monte Carlo Mismatch verification (N=52 samples, 4 workers)
at worst-case mismatch corner FF_MM (-40C, 1.98 V) on codes [0, 63, 64, 127]:
  - Measures Range, Avg LSB, Step(63->64), and DNL(63->64, k=15 worst-case carry boundary)
    directly on the extracted PEX-RC netlist with official SKY130 `ff_mm` Pelgrom mismatch.
  - Uses `tstop = 0.90n` (rising edge finishes by ~0.56 ns at FF -40C) for 2x speedup.
  - Saves every MC sample incrementally to disk.
"""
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

PEX_DIR = Path(__file__).resolve().parent
SPICE_DIR = PEX_DIR.parents[1] / "spec_b_work" / "spice"
NETLIST = PEX_DIR / "dcdl_7bit_specB_pex_rc_mr1000.spice"
TMP_DIR = Path("/tmp/pex_mc_ff_mm")


def _find_pdk_lib() -> str:
    cands = []
    if os.environ.get("PDK_ROOT"):
        cands.append(Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/combined/sky130.lib.spice")
    cands.extend(
        sorted((Path.home() / ".ciel/ciel/sky130/versions").glob("*/sky130A/libs.tech/combined/sky130.lib.spice"), reverse=True)
    )
    for c in cands:
        if c.is_file():
            return str(c)
    raise FileNotFoundError("Cannot find combined/sky130.lib.spice")


PDK_LIB = _find_pdk_lib()
CODES = [0, 63, 64, 127]


def chi2_ci95_sigma(s: float, n: int) -> tuple[float, float]:
    df = n - 1
    z = 1.959963984540054
    a = 2.0 / (9.0 * df)
    chi2_hi = df * (1.0 - a + z * math.sqrt(a)) ** 3
    chi2_lo = df * (1.0 - a - z * math.sqrt(a)) ** 3
    return s * math.sqrt(df / chi2_hi), s * math.sqrt(df / chi2_lo)


def make_tb_devices(vdd: float) -> str:
    return f"""
XMP_IN1 net1 IN_RAW VDD VDD sky130_fd_pr__pfet_01v8 L=0.15 W=40.0 nf=40 ad=5.8 as=6.09 pd=51.6 ps=54.18 nrd=0.00725 nrs=0.00725
+ sa=0 sb=0 sd=0 mult=1
XMN_IN1 net1 IN_RAW VSS VSS sky130_fd_pr__nfet_01v8 L=0.15 W=16.0 nf=16 ad=2.32 as=2.61 pd=20.64 ps=23.22 nrd=0.018125
+ nrs=0.018125 sa=0 sb=0 sd=0 mult=1
XMP_IN2 IN net1 VDD VDD sky130_fd_pr__pfet_01v8 L=0.15 W=30.0 nf=30 ad=4.35 as=4.64 pd=38.7 ps=41.28 nrd=0.00966666666666667
+ nrs=0.00966666666666667 sa=0 sb=0 sd=0 mult=1
XMN_IN2 IN net1 VSS VSS sky130_fd_pr__nfet_01v8 L=0.15 W=12.0 nf=12 ad=1.74 as=2.03 pd=15.48 ps=18.06 nrd=0.0241666666666667
+ nrs=0.0241666666666667 sa=0 sb=0 sd=0 mult=1
XMP_LOAD OUT_LOAD OUT VDD VDD sky130_fd_pr__pfet_01v8 L=0.15 W=40.0 nf=40 ad=5.8 as=6.09 pd=51.6 ps=54.18 nrd=0.00725 nrs=0.00725
+ sa=0 sb=0 sd=0 mult=1
XMN_LOAD OUT_LOAD OUT VSS VSS sky130_fd_pr__nfet_01v8 L=0.15 W=16.0 nf=16 ad=2.32 as=2.61 pd=20.64 ps=23.22 nrd=0.018125
+ nrs=0.018125 sa=0 sb=0 sd=0 mult=1
VIN IN_RAW 0 PULSE(0 {vdd:.6g} 0.25n 40p 40p 0.75n 2.0n)
VDD VDD 0 {vdd:.6g}
VVSS VSS 0 0
VA0 A0 0 0
VA1 A1 0 0
VA2 A2 0 0
VA3 A3 0 0
VA4 A4 0 0
VA5 A5 0 0
VA6 A6 0 0
"""


def run_worker(job):
    wid, n_runs, seed, subname, pins = job
    vdd, vth, temp = 1.98, 0.99, -40.0
    dat_p = TMP_DIR / f"mc_pexrc_ff_mm_w{wid}.dat"
    sp_p = TMP_DIR / f"mc_pexrc_ff_mm_w{wid}.spice"

    code_blocks = []
    for c in CODES:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"    alter @va{b}[dc] = {bits[b]*vdd:.6f}" for b in range(7))
        code_blocks.append(f"""{alters}
    tran 1p 0.90n 0 3p
    meas tran tr_{c} TRIG v(in) VAL={vth:.6g} RISE=1 TARG v(out) VAL={vth:.6g} RISE=1
    let d_{c} = tr_{c} * 1e12
    set s_{c} = $&d_{c}
    destroy all""")

    sp_txt = f"""* Post-Layout PEX-RC Monte Carlo Mismatch FF_MM (-40C, 1.98V) worker {wid}
.lib "{PDK_LIB}" ff_mm
.temp {temp}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.save v(in) v(out)
.include "{NETLIST}"
{make_tb_devices(vdd)}
X1 {" ".join(pins)} {subname}

.control
set num_threads=1
set filetype=ascii
set seed = {seed}
echo "run t0 t63 t64 t127" > {dat_p}

set mc_idx = 1
while $mc_idx <= {n_runs}
  reset
{chr(10).join(code_blocks)}
  echo "$mc_idx $s_0 $s_63 $s_64 $s_127" >> {dat_p}
  set mc_idx = `echo "$mc_idx + 1" | bc`
end

quit
.endc
.end
"""
    sp_p.write_text(sp_txt)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    t0 = time.time()
    r = subprocess.run(["ngspice", "-b", str(sp_p)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)
    dt = time.time() - t0
    if r.returncode != 0 or not dat_p.is_file():
        raise RuntimeError(f"Worker {wid} failed (rc={r.returncode}):\n{r.stderr[-400:]}\n{r.stdout[-400:]}")
    arr = np.loadtxt(dat_p, skiprows=1)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if len(arr) != n_runs:
        raise RuntimeError(f"Worker {wid} expected {n_runs} rows, got {len(arr)}")
    rng = arr[:, 4] - arr[:, 1]
    step63 = arr[:, 3] - arr[:, 2]
    dnl63 = (step63 - rng / 127.0) / (rng / 127.0)
    print(f"  [worker] w{wid}: {len(arr)} MC runs in {dt:.1f}s ({dt/len(arr):.1f}s/run) | "
          f"Range={np.mean(rng):.2f}±{np.std(rng,ddof=1):.2f} ps | DNL(63->64)={np.mean(dnl63):+.4f}±{np.std(dnl63,ddof=1):.4f} LSB", flush=True)
    return arr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=52, help="Total MC runs (default: 52 = 4 x 13)")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", NETLIST.read_text(), re.M)
    subname, pins = m.group(1), m.group(2).split()

    per_w = math.ceil(args.runs / args.workers)
    jobs = [(w, per_w, 202612801 + w * 9973, subname, pins) for w in range(args.workers)]
    print(f"[start] Post-Layout PEX-RC Monte Carlo FF_MM (-40C, 1.98V): {args.workers} x {per_w} = {args.workers*per_w} runs on codes {CODES}", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        parts = list(ex.map(run_worker, jobs))
    all_arr = np.vstack(parts)[:args.runs]
    n = len(all_arr)
    t0_v, t63_v, t64_v, t127_v = all_arr[:, 1], all_arr[:, 2], all_arr[:, 3], all_arr[:, 4]
    rng = t127_v - t0_v
    lsb = rng / 127.0
    step63 = t64_v - t63_v
    dnl63 = (step63 - lsb) / lsb

    # Verify mismatch actually activated
    assert np.std(t63_v, ddof=1) > 1e-4, "Mismatch appears inactive (zero variance across MC runs)!"

    out_dat = PEX_DIR / "postlayout_mc_pex_rc_ff_mm_63_64.dat"
    np.savetxt(
        out_dat,
        np.column_stack([np.arange(1, n + 1), t0_v, t63_v, t64_v, t127_v, rng, lsb, step63, dnl63]),
        header="run t0_ps t63_ps t64_ps t127_ps range_ps lsb_ps step63_ps dnl63_lsb",
        fmt="%4d %10.4f %10.4f %10.4f %10.4f %10.4f %9.5f %9.5f %+10.5f",
    )

    sig_dnl = float(np.std(dnl63, ddof=1))
    mu_dnl = float(np.mean(dnl63))
    ci_lo, ci_hi = chi2_ci95_sigma(sig_dnl, n)
    mono_cnt = int(np.sum(step63 > 0))
    elapsed = time.time() - t0

    lines = [
        "=" * 106,
        f"SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT PEX-RC MONTE CARLO MISMATCH CHECK (FF_MM, -40C, 1.98V, N={n})",
        f"Netlist: {NETLIST.name} | Boundary: 63->64 (k=15 major carry) | Runtime: {elapsed:.1f}s",
        "=" * 106,
        f"{'Metric':<24} {'Mean':>10} {'Sigma(1s)':>11} {'95% CI(1s)':>17} {'3*Sigma':>10} {'Min':>10} {'Max':>10}",
        "-" * 106,
        f"{'Range (ps)':<24} {np.mean(rng):10.3f} {np.std(rng,ddof=1):11.4f} {'-':>17} {3*np.std(rng,ddof=1):10.4f} {np.min(rng):10.3f} {np.max(rng):10.3f}",
        f"{'Avg LSB (ps)':<24} {np.mean(lsb):10.4f} {np.std(lsb,ddof=1):11.5f} {'-':>17} {3*np.std(lsb,ddof=1):10.5f} {np.min(lsb):10.4f} {np.max(lsb):10.4f}",
        f"{'Step 63->64 (ps)':<24} {np.mean(step63):10.4f} {np.std(step63,ddof=1):11.4f} {'-':>17} {3*np.std(step63,ddof=1):10.4f} {np.min(step63):10.4f} {np.max(step63):10.4f}",
        f"{'DNL 63->64 (LSB)':<24} {mu_dnl:+10.4f} {sig_dnl:11.4f} [{ci_lo:.4f}, {ci_hi:.4f}] {3*sig_dnl:10.4f} {np.min(dnl63):+10.4f} {np.max(dnl63):+10.4f}",
        "-" * 106,
        f"  Monotonicity at 63->64 : {mono_cnt}/{n} ({mono_cnt/n*100:.1f}%) | Min 3-sigma DNL = {mu_dnl - 3*sig_dnl:+.4f} LSB (> -1.00 LSB)",
        f"  Pre-Layout ref (N=200) : FF_MM 63->64 Mean = -0.0392 LSB, Sigma(1s) = 0.0392 LSB, 3s = 0.1176 LSB",
        "=" * 106,
    ]
    out_sum = PEX_DIR / "postlayout_mc_ff_mm_summary.txt"
    out_sum.write_text("\n".join(lines) + "\n")
    print("\n" + out_sum.read_text(), flush=True)


if __name__ == "__main__":
    main()
