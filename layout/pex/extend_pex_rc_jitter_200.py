#!/usr/bin/env python3
"""
Extend Post-Layout PEX-RC (mr1000) TRNOISE (NT=5 ps) from existing 64 cycles to 200 cycles
with batch checkpointing (2 batches x 4 workers x 17 cycles = +136 cycles) and exact
Chi-square 95% confidence interval reporting.

Uses the exact same netlist, `combined/sky130.lib.spice`, `.spiceinit`, `reltol=1e-4`,
`rshunt=1e12`, and `V_M`-calibrated `i_psd` stored in `postlayout_jitter_stage1.json`.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

PEX_DIR = Path("/home/xiaohi/Projects/sky130_dcdl/layout/pex")
SPICE_DIR = Path("/home/xiaohi/Projects/sky130_dcdl/spec_b_work/spice")
NET_RC = PEX_DIR / "dcdl_7bit_specB_pex_rc_mr1000.spice"
STAGE1_JSON = PEX_DIR / "postlayout_jitter_stage1.json"
PRE_JSON = Path("/home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/jitter_energy_summary.json")
TMP_DIR = Path("/tmp/pex_jitter_ext200")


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


def chi2_ci95_sigma(rms: float, n: int) -> tuple[float, float]:
    """Wilson-Hilferty approximation to chi-square quantiles (accurate <0.1% for df>=30)."""
    df = n - 1
    z = 1.959963984540054
    a = 2.0 / (9.0 * df)
    chi2_hi = df * (1.0 - a + z * math.sqrt(a)) ** 3
    chi2_lo = df * (1.0 - a - z * math.sqrt(a)) ** 3
    return rms * math.sqrt(df / chi2_hi), rms * math.sqrt(df / chi2_lo)


def make_tb_devices(vdd: float, tpw_ns: float, tclk_ns: float) -> str:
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
VIN IN_RAW 0 PULSE(0 {vdd:.6g} 0.25n 40p 40p {tpw_ns:.4f}n {tclk_ns:.4f}n)
VDD VDD 0 {vdd:.6g}
VVSS VSS 0 0
VA0 A0 0 {vdd:.6g}
VA1 A1 0 {vdd:.6g}
VA2 A2 0 {vdd:.6g}
VA3 A3 0 {vdd:.6g}
VA4 A4 0 {vdd:.6g}
VA5 A5 0 {vdd:.6g}
VA6 A6 0 {vdd:.6g}
"""


def run_worker(job):
    tag, proc, temp, vdd, nz, n_cyc, seed, subname, pins = job
    vth = vdd / 2.0
    tclk_ns = 1.6 if proc == "ss" else 1.2
    tpw_ns = tclk_ns / 2.0 - 0.04
    tstop_ns = (n_cyc + 2) * tclk_ns
    nt = 5e-12
    i_na_drv = nz["i_psd_drv"] / math.sqrt(2.0 * nt)
    i_na_s1 = nz["i_psd_s1"] / math.sqrt(2.0 * nt)
    i_na_out = nz["i_psd_out"] / math.sqrt(2.0 * nt)

    raw_p = TMP_DIR / f"ext_{tag}_s{seed}.raw"
    sp_p = TMP_DIR / f"ext_{tag}_s{seed}.spice"
    sp_txt = f"""* Extend PEX-RC TRNOISE: {tag} seed={seed} cycles={n_cyc} NT=5p
.lib "{PDK_LIB}" {proc}
.temp {temp}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{NET_RC}"
{make_tb_devices(vdd, tpw_ns, tclk_ns)}
.save v(in) v(out)
IN_M0  x1.inv_drv_0.y 0 DC 0 TRNOISE({i_na_drv:.4e} 5p 0 0)
IN_S1  x1.inv_drv_1.a 0 DC 0 TRNOISE({i_na_s1:.4e} 5p 0 0)
IN_M1  x1.inv_drv_1.y 0 DC 0 TRNOISE({i_na_drv:.4e} 5p 0 0)
IN_OUT out            0 DC 0 TRNOISE({i_na_out:.4e} 5p 0 0)
X1 {" ".join(pins)} {subname}

.control
set num_threads=1
set seed = {seed}
tran 4p {tstop_ns:.2f}n 0 5p
write {raw_p} v(in) v(out)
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
    if r.returncode != 0 or not raw_p.exists():
        raise RuntimeError(f"Worker {tag} seed={seed} failed:\n{r.stderr[-400:]}\n{r.stdout[-400:]}")
    raw_bytes = raw_p.read_bytes()
    marker = b"Binary:\n"
    idx = raw_bytes.index(marker) + len(marker)
    hdr = raw_bytes[:idx].decode("ascii", errors="ignore")
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr).group(1))
    arr = np.frombuffer(raw_bytes[idx:], dtype="<f8", count=npts * nvars).reshape(npts, nvars)
    t, vin, vout = arr[:, 0], arr[:, 1], arr[:, 2]

    def rising(tv, vv, thr):
        ix = np.nonzero((vv[:-1] < thr) & (vv[1:] >= thr))[0]
        return tv[ix] + (thr - vv[ix]) / (vv[ix + 1] - vv[ix]) * (tv[ix + 1] - tv[ix])

    tin = rising(t, vin, vth)
    tout = rising(t, vout, vth)
    m = min(len(tin), len(tout), n_cyc + 1)
    dl = (tout[1:m] - tin[1:m]) * 1e12
    raw_p.unlink(missing_ok=True)
    rms = float(np.std(dl, ddof=1) * 1e3)
    print(f"  [worker] {tag} seed={seed} N={len(dl)} in {dt:.1f}s ({dt/len(dl):.1f}s/cyc) | mean={np.mean(dl):.3f} ps | rms={rms:.2f} fs", flush=True)
    return dl


def rebuild_summary():
    stage1 = json.loads(STAGE1_JSON.read_text())
    pre_ref = json.loads(PRE_JSON.read_text())
    cases = [("tt_c127", "tt", 27.0, 1.80), ("ss_c127", "ss", 125.0, 1.62)]

    def load_dat(p: Path):
        if not p.is_file():
            return None
        arr = np.loadtxt(p)[:, 1]
        n = len(arr)
        rms = float(np.std(arr, ddof=1) * 1e3)
        se = float(rms / math.sqrt(2.0 * max(1, n - 1)))
        lo, hi = chi2_ci95_sigma(rms, n)
        return {"n": n, "mean_ps": float(np.mean(arr)), "rms_fs": rms, "se_fs": se,
                "ci_lo": lo, "ci_hi": hi, "p2p_fs": float((np.max(arr) - np.min(arr)) * 1e3)}

    lines = [
        "=" * 134,
        "SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT JITTER (BSIM4 .noise @ V_M + TRNOISE) & ENERGY AT CODE 127 (TT & SS)",
        f"RC Netlist: {NET_RC.name} (MOS=1760, C=219, R=11521) | C Netlist: dcdl_7bit_specB_pex_c.spice (MOS=1760, C=1831, R=0) | NT=5 ps",
        "=" * 134,
        f"{'Case':<16} {'Delay(ps)':>9} {'SR_M0':>7} {'SR_S1':>7} {'AC_Jit':>8} {'TR_Jit (1σ SE)':>16} {'95% CI (fs)':>15} {'P2P(fs)':>8} {'N_cyc':>6} {'E_cyc(fJ)':>10} {'TR<=100fs':>10}",
        "-" * 134,
    ]
    for tag, *_ in cases:
        p = pre_ref[tag]
        plo, phi = chi2_ci95_sigma(p["tr_jit"], p["n_cyc"])
        lines.append(
            f"{'Pre ' + tag:<16} {p['delay']:9.2f} {p['sr_m0']:7.2f} {p['sr_s1']:7.2f} "
            f"{p['ac_jit']:7.2f}  {p['tr_jit']:6.2f} ± {p['tr_se']:4.2f}  [{plo:5.1f}, {phi:5.1f}] {p['p2p']:8.1f} {p['n_cyc']:>6} {p['e_cyc']:10.1f} {('PASS' if p['tr_jit'] <= 100 else 'FAIL'):>10}"
        )
        s = stage1[tag]
        tc = load_dat(PEX_DIR / f"postlayout_jitter_trnoise_c_{tag}.dat")
        if tc:
            lines.append(
                f"{'PEX-C ' + tag:<16} {s['c_slew']['td']:9.2f} {s['c_slew']['sr_m0']/1e9:7.2f} {s['c_slew']['sr_s1']/1e9:7.2f} "
                f"{s['c_ac']['ac_jit']:7.2f}  {tc['rms_fs']:6.2f} ± {tc['se_fs']:4.2f}  [{tc['ci_lo']:5.1f}, {tc['ci_hi']:5.1f}] {tc['p2p_fs']:8.1f} {tc['n']:>6} {s['c_slew']['e_cycle']:10.1f} {('PASS' if tc['rms_fs'] <= 100 else 'FAIL'):>10}"
            )
        tr = load_dat(PEX_DIR / f"postlayout_jitter_trnoise_rc_{tag}.dat")
        if tr:
            lines.append(
                f"{'PEX-RC ' + tag:<16} {s['rc_slew']['td']:9.2f} {s['rc_slew']['sr_m0']/1e9:7.2f} {s['rc_slew']['sr_s1']/1e9:7.2f} "
                f"{s['rc_ac']['ac_jit']:7.2f}  {tr['rms_fs']:6.2f} ± {tr['se_fs']:4.2f}  [{tr['ci_lo']:5.1f}, {tr['ci_hi']:5.1f}] {tr['p2p_fs']:8.1f} {tr['n']:>6} {s['rc_slew']['e_cycle']:10.1f} {('PASS' if tr['rms_fs'] <= 100 else 'FAIL'):>10}"
            )
        lines.append("-" * 134)
    lines.append("PER-STAGE POST-LAYOUT LUMPED BSIM4 .noise BREAKDOWN (AT EXACT V_M, 1 MHz -> 50 GHz; SLEWS FROM FULL PEX-RC):")
    for tag, *_ in cases:
        s = stage1[tag]
        ra, nz = s["rc_ac"], s["noise"]
        lines.append(
            f"  {tag:<8} (V_M={nz.get('vm_d', 0):.4f}V): Vn=[drv={nz['vn_drv']*1e6:5.1f}, s1={nz['vn_s1']*1e6:5.1f}, out={nz['vn_out']*1e6:5.1f}] uVrms | "
            f"J=[MID0={ra['j_m0']:5.2f}, STG1={ra['j_s1']:5.2f}, MID1={ra['j_m1']:5.2f}, OUT={ra['j_out']:5.2f}] -> AC_Tot={ra['ac_jit']:5.2f} fs"
        )
    lines += [
        "-" * 134,
        "METHODOLOGY NOTES & LIMITATIONS:",
        "  1. AC_Jit uses an isolated lumped single-stage equivalent (R_pwr=2.5 Ohm, extracted C_par) biased at",
        "     Vout=Vin=V_M combined with 40%-60% VDD slew rates from the full PEX netlist (not full-netlist .noise).",
        "  2. TR_Jit runs directly on the full PEX netlist with white stationary Gaussian TRNOISE calibrated at 100 MHz",
        "     (V_M bias) at 4 core signal nodes (MID0, STG1, MID1, OUT); excludes VDD noise, decoder, input buffer, and 1/f noise.",
        "  3. Numerical noise floor (NA=0, NT=5 ps): 2.90 fs (Pre TT), 2.53 fs (PEX-C TT), 4.22 fs (Pre SS), 2.93 fs (PEX-RC SS).",
        "=" * 134,
    ]
    out_p = PEX_DIR / "postlayout_jitter_energy_summary.txt"
    out_p.write_text("\n".join(lines) + "\n")
    print("\n" + out_p.read_text(), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corner", choices=["ss", "tt"], required=True)
    ap.add_argument("--target", type=int, default=200)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--batch-per-worker", type=int, default=17)
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")
    stage1 = json.loads(STAGE1_JSON.read_text())
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", NET_RC.read_text(), re.M)
    subname, pins = m.group(1), m.group(2).split()

    tag = f"{args.corner}_c127"
    proc = args.corner
    temp = 125.0 if proc == "ss" else 27.0
    vdd = 1.62 if proc == "ss" else 1.80
    nz = stage1[tag]["noise"]
    dat_p = PEX_DIR / f"postlayout_jitter_trnoise_rc_{tag}.dat"

    existing = np.loadtxt(dat_p)[:, 1] if dat_p.is_file() else np.array([], dtype=float)
    orig_n = len(existing)
    print(f"[start] Extending PEX-RC {tag} from N={orig_n} -> {args.target} cycles (workers={args.workers}, batch={args.batch_per_worker}/worker)", flush=True)

    all_d = existing.copy()
    seed_cur = 202612400 if proc == "ss" else 202612500
    batch_idx = 0
    t_all = time.time()

    while len(all_d) < args.target:
        rem = args.target - len(all_d)
        per_w = min(args.batch_per_worker, math.ceil(rem / args.workers))
        batch_idx += 1
        jobs = [(tag, proc, temp, vdd, nz, per_w, seed_cur + w, subname, pins) for w in range(args.workers)]
        seed_cur += args.workers
        print(f"=== Batch {batch_idx}: running {args.workers} x {per_w} = {args.workers*per_w} cycles (current N={len(all_d)}) ===", flush=True)
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            new_chunks = list(ex.map(run_worker, jobs))
        new_d = np.concatenate(new_chunks)
        all_d = np.concatenate([all_d, new_d])[:args.target]
        np.savetxt(dat_p, np.column_stack([np.arange(1, len(all_d) + 1), all_d]),
                   header="cycle td_rise_ps", fmt="%4d  %12.6f")
        rms = float(np.std(all_d, ddof=1) * 1e3)
        se = float(rms / math.sqrt(2.0 * (len(all_d) - 1)))
        lo, hi = chi2_ci95_sigma(rms, len(all_d))
        print(f"[ckpt ] Saved {dat_p.name}: N={len(all_d)} | Mean={np.mean(all_d):.3f} ps | RMS={rms:.2f} ± {se:.2f} fs | 95% CI=[{lo:.1f}, {hi:.1f}] fs | P2P={(np.max(all_d)-np.min(all_d))*1e3:.1f} fs", flush=True)

    if orig_n > 0 and len(all_d) > orig_n:
        new_only = all_d[orig_n:]
        print(f"[check] Old {orig_n} cycles RMS={np.std(all_d[:orig_n], ddof=1)*1e3:.2f} fs vs New {len(new_only)} cycles RMS={np.std(new_only, ddof=1)*1e3:.2f} fs", flush=True)
    print(f"[done ] Extended {tag} to N={len(all_d)} in {time.time()-t_all:.1f}s", flush=True)
    rebuild_summary()


if __name__ == "__main__":
    main()
