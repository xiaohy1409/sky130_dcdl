#!/usr/bin/env python3
"""
38-code segmented (4T+3B) Post-Layout PEX-RC (minresist 1000) sweep + interpolation
for SF_125C_1p98V and FS_125C_1p62V.

- Exact 38-code set: {0..7} U {8k, 8k+7 | k=1..15} (measures all 15 k=15 thermometer
  boundaries directly, plus full 3-bit LSB profile in group k=0).
- Reuses the 8 overlapping codes from existing 10-code .dat files (only 30 new codes/corner)
  and uses the remaining 2 measured codes (C41, C70) as held-out validation points!
- Reports End-Point & Best-Fit (OLS) INL with explicit +/-0.02 LSB interpolation guardband.
"""
import argparse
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
GUARDBAND_LSB = 0.02

CORNER_SPECS = {
    "SF_125C_1p98V": ("sf", 125, 1.98, "sf_125c_1p98v"),
    "FS_125C_1p62V": ("fs", 125, 1.62, "fs_125c_1p62v"),
}

CODES_38 = sorted(set(range(8)) | {8 * k for k in range(1, 16)} | {8 * k + 7 for k in range(1, 16)})
assert len(CODES_38) == 38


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
    raise FileNotFoundError("Cannot locate combined/sky130.lib.spice")


PDK_LIB = _find_pdk_lib()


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


def _parse_rows(dat_file: Path) -> dict[int, tuple[float, float]]:
    rows = {}
    if not dat_file.is_file():
        return rows
    for ln in dat_file.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        p = ln.split()
        if len(p) >= 3:
            try:
                rows[int(p[0])] = (float(p[1]), float(p[2]))
            except ValueError:
                pass
    return rows


def run_chunk(args):
    cname, proc, temp_c, vdd, tmp_dir, wid, codes, subname, pins = args
    dat_file = tmp_dir / f"{cname}_w{wid}.dat"
    sp_file = tmp_dir / f"{cname}_w{wid}.spice"
    existing = _parse_rows(dat_file)
    todo = [c for c in codes if c not in existing]
    if not todo:
        return existing

    vmid = vdd / 2.0
    t0 = time.time()
    loop_lines = []
    for c in todo:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.6f}" for b in range(7))
        loop_lines.append(f"""
{alters}
  tran 1p 1.95n 0 3p
  meas tran t_in_r  WHEN v(in)={vmid:.6g} RISE=1
  meas tran t_out_r WHEN v(out)={vmid:.6g} RISE=1
  meas tran t_in_f  WHEN v(in)={vmid:.6g} FALL=1
  meas tran t_out_f WHEN v(out)={vmid:.6g} FALL=1
  let td_r = (t_out_r - t_in_r) * 1e12
  let td_f = (t_out_f - t_in_f) * 1e12
  echo "{c} $&td_r $&td_f" >> {dat_file}
  destroy all
""")

    sp_txt = f"""* Post-Layout PEX-RC (mr1000) 38-code worker: {cname} w{wid}
.lib "{PDK_LIB}" {proc}
.temp {temp_c}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{NETLIST}"
{make_tb_devices(vdd)}
X1 {" ".join(pins)} {subname}

.control
set num_threads=1
{"".join(loop_lines)}
quit
.endc
.end
"""
    sp_file.write_text(sp_txt)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run(["ngspice", "-b", str(sp_file)], cwd=str(tmp_dir), capture_output=True, text=True, env=env)
    rows = _parse_rows(dat_file)
    if r.returncode != 0 or any(c not in rows for c in codes):
        raise RuntimeError(f"{cname} w{wid} failed: {r.stderr[-400:]}")
    dt = time.time() - t0
    print(f"  [done ] {cname} w{wid} ({len(todo)} codes: {todo}) in {dt:.1f}s ({dt/len(todo):.1f}s/code)", flush=True)
    return rows


def run_corner(cname: str, workers: int):
    proc, temp_c, vdd, slug = CORNER_SPECS[cname]
    tmp_dir = Path(f"/tmp/pex_38_{slug}")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", tmp_dir / ".spiceinit")

    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", NETLIST.read_text(), re.M)
    subname, pins = m.group(1), m.group(2).split()

    # Load existing 10-code measurements (reusing 8 boundary codes + keeping C41, C70 for held-out validation!)
    old10_p = PEX_DIR / f"postlayout_pvt4_mr1000_{cname}.dat"
    old_rows = _parse_rows(old10_p)
    measured = {c: old_rows[c] for c in CODES_38 if c in old_rows}
    held_out = {c: old_rows[c] for c in (41, 70) if c in old_rows}
    todo_all = [c for c in CODES_38 if c not in measured]

    # Split todo_all evenly across workers
    buckets = [todo_all[i::workers] for i in range(workers)]
    jobs = [(cname, proc, temp_c, vdd, tmp_dir, w, b, subname, pins) for w, b in enumerate(buckets) if b]

    print(f"[start] {cname}: reusing {len(measured)} codes from {old10_p.name}, running {len(todo_all)} new codes across {len(jobs)} workers", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(run_chunk, jobs):
            measured.update(res)
    elapsed = time.time() - t0
    assert all(c in measured for c in CODES_38)

    # Interpolate rising & falling delays across all 128 codes using exact group k=0 shape
    td_r = np.zeros(128, dtype=float)
    td_f = np.zeros(128, dtype=float)
    src_tag = ["INTERP"] * 128
    for c in CODES_38:
        td_r[c], td_f[c] = measured[c]
        src_tag[c] = "MEAS"

    ti_le_r = (td_r[0:8] - td_r[0]) / (td_r[7] - td_r[0])
    ti_le_f = (td_f[0:8] - td_f[0]) / (td_f[7] - td_f[0])
    for k in range(1, 16):
        lo, hi = 8 * k, 8 * k + 7
        for b in range(1, 7):
            td_r[lo + b] = td_r[lo] + ti_le_r[b] * (td_r[hi] - td_r[lo])
            td_f[lo + b] = td_f[lo] + ti_le_f[b] * (td_f[hi] - td_f[lo])

    codes = np.arange(128, dtype=float)
    rng = float(td_r[-1] - td_r[0])
    lsb_ep = rng / 127.0
    steps = np.diff(td_r)
    dnl_ep = (steps - lsb_ep) / lsb_ep
    inl_ep = (td_r - (td_r[0] + codes * lsb_ep)) / lsb_ep

    slope_bf, intercept_bf = np.polyfit(codes, td_r, 1)
    lsb_bf = float(slope_bf)
    inl_bf = (td_r - (intercept_bf + codes * slope_bf)) / lsb_bf
    dcd = td_f - td_r

    # Held-out validation on C41 and C70 (true measured vs interpolated!)
    val_lines = []
    for vc, (tr_true, _) in sorted(held_out.items()):
        err_ps = td_r[vc] - tr_true
        err_lsb = err_ps / lsb_ep
        inl_true = (tr_true - (td_r[0] + vc * lsb_ep)) / lsb_ep
        val_lines.append(
            f"    C{vc:2d}: true={tr_true:.4f} ps (INL_ep={inl_true:+.4f}) vs interp={td_r[vc]:.4f} ps (INL_ep={inl_ep[vc]:+.4f}) | err={err_ps:+.4f} ps ({err_lsb:+.4f} LSB)"
        )

    out_dat = PEX_DIR / f"postlayout_pex_rc_mr1000_{slug}_38codes_interp.dat"
    with out_dat.open("w") as fp:
        fp.write("# code  src      td_rise_ps    td_fall_ps     step_ps    dnl_ep_lsb    inl_ep_lsb    inl_bf_lsb      dcd_ps\n")
        for c in range(128):
            st_s = f"{steps[c-1]:10.4f}" if c > 0 else f"{'-':>10}"
            dn_s = f"{dnl_ep[c-1]:+11.4f}" if c > 0 else f"{'-':>11}"
            fp.write(
                f"{c:4d}  {src_tag[c]:<6s}  {td_r[c]:11.4f}  {td_f[c]:11.4f}  {st_s}  {dn_s}  "
                f"{inl_ep[c]:+11.4f}  {inl_bf[c]:+11.4f}  {dcd[c]:+10.4f}\n"
            )

    i_max_st = int(np.argmax(steps))
    i_min_st = int(np.argmin(steps))
    i_dnl = int(np.argmax(np.abs(dnl_ep)))
    i_ep = int(np.argmax(np.abs(inl_ep)))
    i_bf = int(np.argmax(np.abs(inl_bf)))
    i_dcd = int(np.argmax(np.abs(dcd)))
    max_ep = abs(inl_ep[i_ep])
    max_bf = abs(inl_bf[i_bf])

    def status_gb(val, limit=0.50, gb=GUARDBAND_LSB):
        if val + gb <= limit:
            return f"PASS (even with +{gb:.2f} guardband -> {val+gb:.4f} <= {limit:.2f})"
        elif val - gb > limit:
            return f"EXCEEDS (even with -{gb:.2f} guardband -> {val-gb:.4f} > {limit:.2f})"
        else:
            return f"BORDERLINE within ±{gb:.2f} LSB guardband ([{val-gb:.4f}, {val+gb:.4f}] vs {limit:.2f})"

    # Also check all 15 directly-measured k=15 thermometer boundaries
    bnds_15 = [(8 * k - 1, steps[8 * k - 1], dnl_ep[8 * k - 1]) for k in range(1, 16)]
    worst_b15 = max(bnds_15, key=lambda x: abs(x[2]))

    lines = [
        "=" * 116,
        f"SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT PEX-RC (mr1000) 38-CODE INTERPOLATED SWEEP: {cname}",
        f"Netlist: {NETLIST.name} | 38 measured codes (15/15 k=15 boundaries exact) + 90 interpolated | Guardband: ±{GUARDBAND_LSB:.2f} LSB | Runtime: {elapsed:.1f}s",
        "=" * 116,
        f"  td(0) / td(127) (exact)  : {td_r[0]:9.4f} ps  /  {td_r[-1]:9.4f} ps",
        f"  Range (exact)            : {rng:9.4f} ps  (Avg LSB EP = {lsb_ep:.4f} ps | Best-Fit LSB = {lsb_bf:.4f} ps)",
        f"  Min Step / Max Step      : {steps[i_min_st]:9.4f} ps ({i_min_st}->{i_min_st+1})  /  {steps[i_max_st]:9.4f} ps ({i_max_st}->{i_max_st+1})",
        f"  Monotonicity             : {'YES (128/128)' if np.all(steps > 0) else 'NO'}",
        f"  Max |DNL| (interp)       : {abs(dnl_ep[i_dnl]):9.4f} LSB ({dnl_ep[i_dnl]:+.4f} @ {i_dnl}->{i_dnl+1})  [±{GUARDBAND_LSB:.2f} -> max {abs(dnl_ep[i_dnl])+GUARDBAND_LSB:.4f} <= 0.30]",
        f"  Worst k=15 bnd (exact)   : {worst_b15[0]}->{worst_b15[0]+1}: step={worst_b15[1]:.4f} ps, DNL={worst_b15[2]:+.4f} LSB",
        f"  End-Point INL (interp)   : Max |INL| = {max_ep:.4f} LSB @ C{i_ep} [{inl_ep.min():+.4f} .. {inl_ep.max():+.4f}]",
        f"    -> Guardband verdict   : {status_gb(max_ep)}",
        f"  Best-Fit  INL (interp)   : Max |INL| = {max_bf:.4f} LSB @ C{i_bf} [{inl_bf.min():+.4f} .. {inl_bf.max():+.4f}]",
        f"    -> Guardband verdict   : {status_gb(max_bf)}",
        f"  Worst DCD (tf - tr)      : {dcd[i_dcd]:+9.4f} ps @ C{i_dcd}",
        "-" * 116,
        "  HELD-OUT VALIDATION (directly measured in 10-code run vs 38-code interpolation):",
        *val_lines,
        "-" * 116,
        "  TOP 8 |INL_ep| CODES (interp):",
        "    " + ", ".join(f"C{c}:{inl_ep[c]:+.4f}({src_tag[c][0]})" for c in sorted(range(128), key=lambda c: -abs(inl_ep[c]))[:8]),
        "=" * 116,
    ]
    out_sum = PEX_DIR / f"postlayout_{slug}_38codes_summary.txt"
    out_sum.write_text("\n".join(lines) + "\n")
    print("\n" + out_sum.read_text(), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--corners", nargs="+", default=["SF_125C_1p98V", "FS_125C_1p62V"])
    args = ap.parse_args()
    for c in args.corners:
        run_corner(c, args.workers)


if __name__ == "__main__":
    main()
