#!/usr/bin/env python3
"""Run full 17-corner PVT x 128-code directly on spec_b_work/spice/tb_dcdl_7bit_specB.spice."""
import os, re, subprocess
import concurrent.futures
from pathlib import Path
import numpy as np

WORK = Path("/home/xiaohi/Projects/sky130_dcdl/spec_b_work")
BASE_SPICE = WORK / "spice" / "tb_dcdl_7bit_specB.spice"
OUT_DIR = WORK / "results" / "pvt_17"
TMP_DIR = WORK / "spice" / "archive_exploration" / "pvt17_r7_tmp"
OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_DIR.mkdir(parents=True, exist_ok=True)

ALL_17 = [
    ("TT_27C_1p80V",  "tt",  27, 1.80),
    ("FF_m40C_1p62V", "ff", -40, 1.62),
    ("FF_m40C_1p98V", "ff", -40, 1.98),
    ("FF_125C_1p62V", "ff", 125, 1.62),
    ("FF_125C_1p98V", "ff", 125, 1.98),
    ("SF_m40C_1p62V", "sf", -40, 1.62),
    ("SF_m40C_1p98V", "sf", -40, 1.98),
    ("SF_125C_1p62V", "sf", 125, 1.62),
    ("SF_125C_1p98V", "sf", 125, 1.98),
    ("FS_m40C_1p62V", "fs", -40, 1.62),
    ("FS_m40C_1p98V", "fs", -40, 1.98),
    ("FS_125C_1p62V", "fs", 125, 1.62),
    ("FS_125C_1p98V", "fs", 125, 1.98),
    ("SS_m40C_1p62V", "ss", -40, 1.62),
    ("SS_m40C_1p98V", "ss", -40, 1.98),
    ("SS_125C_1p62V", "ss", 125, 1.62),
    ("SS_125C_1p98V", "ss", 125, 1.98),
]


def run_corner(args):
    cname, lib, temp, vdd, base_txt = args
    vmid = vdd * 0.5
    dat = OUT_DIR / f"dcdl_7bit_128codes_{cname}.dat"
    sp = TMP_DIR / f"pvt17_{cname}.spice"
    ctrl = [
        ".control",
        "set numdgt=10",
        "save v(IN) v(OUT)",
        f"echo code tp_rise_ps tp_fall_ps > {dat}",
    ]
    for c in range(128):
        for b in range(7):
            ctrl.append(f"alter VA{b} dc = {vdd * ((c >> b) & 1):.6g}")
        ctrl.append("run")
        ctrl.append(f"meas tran tr TRIG v(IN) VAL={vmid:.6g} RISE=1 TARG v(OUT) VAL={vmid:.6g} RISE=1")
        ctrl.append(f"meas tran tf TRIG v(IN) VAL={vmid:.6g} FALL=1 TARG v(OUT) VAL={vmid:.6g} FALL=1")
        ctrl.append("let tr_ps = tr * 1e12")
        ctrl.append("let tf_ps = tf * 1e12")
        ctrl.append(f"echo {c} $&tr_ps $&tf_ps >> {dat}")
        ctrl.append("destroy all")
    ctrl += ["quit 0", ".endc"]

    txt = base_txt
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {lib}")
    txt = txt.replace(".temp 27", f".temp {temp}\n.option num_threads=1")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd:.6g}")
    txt = txt.replace("VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
                      f"VIN IN_RAW 0 PULSE(0 {vdd:.6g} 0.25n 40p 40p 0.6n 1.6n)")
    txt = re.sub(r"\.control.*?\.endc", "\n".join(ctrl), txt, flags=re.S)
    sp.write_text(txt)

    si = TMP_DIR / ".spiceinit"
    if not si.exists():
        si.write_text("set ngbehavior=hsa\nset num_threads=1\n")
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    r = subprocess.run(["ngspice", "-b", str(sp)], cwd=str(TMP_DIR), env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cname} failed: {r.stderr[-400:]}")
    arr = np.loadtxt(dat, skiprows=1)
    tr, tf, codes = arr[:, 1], arr[:, 2], arr[:, 0]
    rng = tr[-1] - tr[0]
    lsb = rng / 127.0
    steps = np.diff(tr)
    dnl = (steps - lsb) / lsb
    inl = (tr - (tr[0] + codes * lsb)) / lsb
    dcd = tf - tr
    ok = bool(np.all(steps > 0)) and (rng >= (64.3 if lib == "tt" else 45.0)) and (np.max(steps) <= 1.50) and (np.max(np.abs(dnl)) <= 0.30) and (np.max(np.abs(inl)) <= 0.50)
    print(f"[DONE] {cname:<15s} | td0={tr[0]:6.2f} | Rng={rng:6.2f} | MaxStp={np.max(steps):.4f} | |DNL|={np.max(np.abs(dnl)):.4f} | PeakINL={inl[int(np.argmax(np.abs(inl)))]:+.4f} | DCD={dcd[int(np.argmax(np.abs(dcd)))]:+.2f} | {'PASS' if ok else 'FAIL'}", flush=True)
    return (tr[0], cname, ok)


if __name__ == "__main__":
    base_txt = BASE_SPICE.read_text()
    jobs = [(cn, lb, t, v, base_txt) for cn, lb, t, v in ALL_17]
    res = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as ex:
        for item in ex.map(run_corner, jobs):
            res.append(item)
    n_pass = sum(1 for _, _, ok in res if ok)
    print(f"\n=== ALL 17 CORNERS COMPLETED: {n_pass}/17 PASS ===")
