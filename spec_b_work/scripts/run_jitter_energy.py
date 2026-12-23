#!/usr/bin/env python3
"""
Full Pre-Layout Jitter (BSIM4 .noise PSD at exact V_M + 500-cycle Gaussian TRNOISE)
and Energy/Transition characterization on the finalized Xschem netlist
(`spec_b_work/spice/tb_dcdl_7bit_specB.spice`).

Unified methodology (matching `layout/pex/run_pex_jitter.py`):
  - Single PDK library: `sky130A/libs.tech/combined/sky130.lib.spice` + `.spiceinit`
  - Unified solver options: `method=gear rshunt=1e12 reltol=1e-4`
  - Isolated per-stage BSIM4 `.noise` (1 MHz -> 50 GHz) biased at exact DC switching
    threshold V_M (Vout = Vin) via diode-connected replicas for Drv, Buf S1, Buf Out
  - 500-cycle time-domain TRNOISE (white stationary approximation, i_psd at 100 MHz)
    injected at the 4 core signal nodes (MID0, STG1, MID1, OUT) with ideal VDD.

Outputs:
  - spec_b_work/results/jitter_energy_summary.txt
  - spec_b_work/results/jitter_noise_psd.raw
  - spec_b_work/results/jitter_trnoise_500cycles.raw
  - spec_b_work/results/jitter_noise_psd_and_hist.png (if matplotlib installed)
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
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

WORK = Path(__file__).resolve().parent.parent
SPICE_DIR = WORK / "spice"
BASE_SPICE = SPICE_DIR / "tb_dcdl_7bit_specB.spice"


def _find_pdk_lib() -> str:
    cands = []
    if os.environ.get("PDK_ROOT"):
        cands.append(Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/combined/sky130.lib.spice")
    cands += [
        Path("/usr/local/share/pdk/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path("/usr/share/pdk/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path("/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path.home() / ".volare/sky130A/libs.tech/combined/sky130.lib.spice",
    ]
    cands += sorted(
        (Path.home() / ".ciel/ciel/sky130/versions").glob("*/sky130A/libs.tech/combined/sky130.lib.spice"),
        reverse=True,
    )
    for c in cands:
        if c.is_file():
            return str(c)
    raise FileNotFoundError("Cannot locate sky130A/libs.tech/combined/sky130.lib.spice; set PDK_ROOT")


PDK_LIB = _find_pdk_lib()
TMP_DIR = Path("/tmp/pre_jitter_run")
RES_DIR = WORK / "results"


def write_binary_raw(path: Path, title: str, var_names: list[str], var_types: list[str], cols: list[np.ndarray]) -> None:
    nvars = len(var_names)
    npts = len(cols[0])
    header = (
        f"Title: {title}\n"
        f"Date: SKY130 DCDL Jitter Analysis\n"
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


def run_ngspice(sp_path: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    return subprocess.run(["ngspice", "-b", str(sp_path)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)


def _prepare_base_netlist(base_text: str, corner: str, temp: float, vdd: float, tpw_ns: float, tclk_ns: float) -> str:
    txt = base_text
    txt = re.sub(r"^\.lib\s+.*$", f'.lib "{PDK_LIB}" {corner}', txt, flags=re.M)
    txt = txt.replace(
        "VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
        f"VIN IN_RAW 0 PULSE(0 {vdd:.6g} 0.25n 40p 40p {tpw_ns:.4f}n {tclk_ns:.4f}n)",
    )
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd:.6g}")
    txt = re.sub(r"^\.tran\s+.*$", "", txt, flags=re.M)
    txt = re.sub(r"^\.option\s+.*$", "", txt, flags=re.M)
    txt = txt.replace(
        ".temp 27",
        f".temp {temp}\n.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4",
    )
    return txt


def extract_slew_and_energy(base_text: str, tag: str, corner: str, temp: float, vdd: float, code: int) -> dict:
    """Measure exact per-stage 40%-60% VDD slew rates and switching energy on full Xschem netlist."""
    vth = vdd / 2.0
    v_lo = 0.4 * vdd
    v_hi = 0.6 * vdd
    bits = [(code >> b) & 1 for b in range(7)]
    alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.6f}" for b in range(7))

    txt = _prepare_base_netlist(base_text, corner, temp, vdd, 0.75, 2.0)
    t_erise_end = "1.00n" if corner == "ss" else "0.90n"
    ctrl = f""".control
set num_threads=1
set filetype=ascii
{alters}
tran 0.5p 1.95n 0 1p
meas tran t_in    WHEN v(in)={vth:.6g} RISE=1
meas tran t_out   WHEN v(out)={vth:.6g} RISE=1
meas tran t_m0_hi WHEN v(x1.mid0)={v_hi:.6g} FALL=1
meas tran t_m0_lo WHEN v(x1.mid0)={v_lo:.6g} FALL=1
meas tran t_s1_lo WHEN v(x1.stg1)={v_lo:.6g} RISE=1
meas tran t_s1_hi WHEN v(x1.stg1)={v_hi:.6g} RISE=1
meas tran t_m1_hi WHEN v(x1.mid1)={v_hi:.6g} FALL=1
meas tran t_m1_lo WHEN v(x1.mid1)={v_lo:.6g} FALL=1
meas tran t_o_lo  WHEN v(out)={v_lo:.6g} RISE=1
meas tran t_o_hi  WHEN v(out)={v_hi:.6g} RISE=1
meas tran q_rise  INTEG i(vdd) FROM=0.20n TO={t_erise_end}
meas tran q_tot   INTEG i(vdd) FROM=0.20n TO=1.90n

let td_ps   = (t_out - t_in) * 1e12
let sr_m0   = ({v_hi - v_lo:.6f}) / (t_m0_lo - t_m0_hi)
let sr_s1   = ({v_hi - v_lo:.6f}) / (t_s1_hi - t_s1_lo)
let sr_m1   = ({v_hi - v_lo:.6f}) / (t_m1_lo - t_m1_hi)
let sr_out  = ({v_hi - v_lo:.6f}) / (t_o_hi - t_o_lo)
let e_rise  = abs(q_rise) * {vdd} * 1e15
let e_cycle = abs(q_tot)  * {vdd} * 1e15
echo "RES td=$&td_ps sr_m0=$&sr_m0 sr_s1=$&sr_s1 sr_m1=$&sr_m1 sr_out=$&sr_out e_rise=$&e_rise e_cycle=$&e_cycle"
quit
.endc"""

    sp_path = TMP_DIR / f"jitter_slew_{tag}.spice"
    sp_path.write_text(re.sub(r"\.control.*?\.endc", ctrl, txt, flags=re.S))
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Slew sim failed for {tag}: {r.stderr[-500:]}\n{r.stdout[-500:]}")
    for ln in r.stdout.splitlines():
        if ln.startswith("RES "):
            kv = dict(tok.split("=") for tok in ln.split()[1:])
            return {k: float(v) for k, v in kv.items()}
    raise RuntimeError(f"No RES line for {tag}: {r.stdout[-400:]}")


def run_stage_bsim4_noise(tag: str, corner: str, temp: float, vdd: float, n_on_per_stage: int) -> dict:
    """
    Isolated per-stage BSIM4 .noise (1 MHz -> 50 GHz) using `combined/sky130.lib.spice`,
    biased at exact DC switching threshold V_M (Vout = Vin) via diode-connected replicas:
      - Stage Drv: Inv_drv (20/50u) + 64 unit cells (n_on ON, 64-n_on OFF) + Inv_buf gate load
      - Stage Buf S1: Inv_buf (18/45u) loaded by Inv_drv (20/50u)
      - Stage Buf Out: Inv_buf (18/45u) loaded by output testbench load (16/40u)
    """
    vth = vdd / 2.0
    n_off = 64 - n_on_per_stage
    psd_drv_file = TMP_DIR / f"psd_drv_{tag}.txt"
    psd_s1_file = TMP_DIR / f"psd_s1_{tag}.txt"
    psd_out_file = TMP_DIR / f"psd_out_{tag}.txt"

    on_block = ""
    if n_on_per_stage > 0:
        on_block = f"""
XMTGN_ON  mid_d vdd cap_on 0   sky130_fd_pr__nfet_01v8 L=0.15 W=1.15 nf=1 m={n_on_per_stage}
XMTGP_ON  mid_d 0   cap_on vdd sky130_fd_pr__pfet_01v8 L=0.15 W=2.10 nf=1 m={n_on_per_stage}
XMCAP_ON  vdd cap_on vdd vdd   sky130_fd_pr__pfet_01v8 L=0.15 W=0.42 nf=1 m={n_on_per_stage}
"""
    off_block = ""
    if n_off > 0:
        off_block = f"""
XMTGN_OFF mid_d 0   cap_off 0   sky130_fd_pr__nfet_01v8 L=0.15 W=1.15 nf=1 m={n_off}
XMTGP_OFF mid_d vdd cap_off vdd sky130_fd_pr__pfet_01v8 L=0.15 W=2.10 nf=1 m={n_off}
XMCAP_OFF vdd cap_off vdd vdd   sky130_fd_pr__pfet_01v8 L=0.15 W=0.42 nf=1 m={n_off}
"""

    sp_txt = f"""* Isolated Per-Stage BSIM4 .noise at exact V_M (1 MHz -> 50 GHz): {tag}
.lib "{PDK_LIB}" {corner}
.temp {temp}
.option num_threads=1

VDD vdd 0 {vdd:.6g}

* --- Diode-connected replicas to obtain exact switching threshold V_M (Vout = Vin) ---
XMP_RD vm_d vm_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_RD vm_d vm_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'

XMP_RB vm_b vm_b vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_RB vm_b vm_b 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'

VIN_D  in_d  0 DC {vth:.6g} AC 1
VIN_B1 in_b1 0 DC {vth:.6g} AC 1
VIN_BO in_bo 0 DC {vth:.6g} AC 1

* --- Stage Drv (Inv_drv 20/50u + 64 unit cells + Inv_buf gate load) ---
XMP_DRV mid_d in_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_DRV mid_d in_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
{on_block}
{off_block}
XMP_BLD bld_y mid_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
XMN_BLD bld_y mid_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
R_BLD   bld_y vdd 1G

* --- Stage Buf S1 (Inv_buf 18/45u -> loads Inv_drv 20/50u) ---
XMP_B1 out_b1 in_b1 vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_B1 out_b1 in_b1 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMP_DLD dld_y out_b1 vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
XMN_DLD dld_y out_b1 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
R_DLD   dld_y vdd 1G

* --- Stage Buf Out (Inv_buf 18/45u -> loads XMP_LOAD/XMN_LOAD 16/40u) ---
XMP_BO out_bo in_bo vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_BO out_bo in_bo 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMP_OLD old_y out_bo vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=40.0 nf=40
XMN_OLD old_y out_bo 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=16.0 nf=16
R_OLD   old_y vdd 1G

ITEST_D  0 mid_d  DC 0 AC 0
ITEST_B1 0 out_b1 DC 0 AC 0
ITEST_BO 0 out_bo DC 0 AC 0

.control
set num_threads=1
set filetype=ascii

op
let vmd = v(vm_d)
let vmb = v(vm_b)
echo "VM_D=$&vmd"
echo "VM_B=$&vmb"
alter @vin_d[dc]  = $&vmd
alter @vin_b1[dc] = $&vmb
alter @vin_bo[dc] = $&vmb
destroy all

noise v(mid_d) vin_d dec 50 1e6 50e9
setplot noise1
wrdata {psd_drv_file} onoise_spectrum
setplot noise2
let vn_drv = onoise_total
echo "VN_DRV=$&vn_drv"
destroy all

noise v(out_b1) vin_b1 dec 50 1e6 50e9
setplot noise1
wrdata {psd_s1_file} onoise_spectrum
setplot noise2
let vn_s1 = onoise_total
echo "VN_S1=$&vn_s1"
destroy all

noise v(out_bo) vin_bo dec 50 1e6 50e9
setplot noise1
wrdata {psd_out_file} onoise_spectrum
setplot noise2
let vn_out = onoise_total
echo "VN_OUT=$&vn_out"
destroy all

alter @vin_d[ac]  = 0
alter @vin_b1[ac] = 0
alter @vin_bo[ac] = 0
alter @itest_d[ac] = 1
ac lin 1 1e6 1e6
let rout_d = mag(v(mid_d))
echo "ROUT_DRV=$&rout_d"
destroy all

alter @itest_d[ac] = 0
alter @itest_b1[ac] = 1
ac lin 1 1e6 1e6
let rout_s1 = mag(v(out_b1))
echo "ROUT_S1=$&rout_s1"
destroy all

alter @itest_b1[ac] = 0
alter @itest_bo[ac] = 1
ac lin 1 1e6 1e6
let rout_out = mag(v(out_bo))
echo "ROUT_OUT=$&rout_out"
destroy all

quit
.endc
.end
"""
    sp_path = TMP_DIR / f"jitter_noise_{tag}.spice"
    sp_path.write_text(sp_txt)
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Noise sim failed for {tag}: {r.stderr[-500:]}\n{r.stdout[-500:]}")

    res = {}
    for ln in r.stdout.splitlines():
        for k in ["VM_D", "VM_B", "VN_DRV", "VN_S1", "VN_OUT", "ROUT_DRV", "ROUT_S1", "ROUT_OUT"]:
            if ln.startswith(k + "="):
                res[k.lower()] = float(ln.split("=")[1])

    drv_psd = np.loadtxt(psd_drv_file)
    s1_psd = np.loadtxt(psd_s1_file)
    out_psd = np.loadtxt(psd_out_file)
    res["freq"] = drv_psd[:, 0]
    res["psd_drv"] = drv_psd[:, 1]
    res["psd_s1"] = s1_psd[:, 1]
    res["psd_out"] = out_psd[:, 1]
    idx_100m = int(np.argmin(np.abs(res["freq"] - 1e8)))
    res["i_psd_drv"] = float(res["psd_drv"][idx_100m] / res["rout_drv"])
    res["i_psd_s1"] = float(res["psd_s1"][idx_100m] / res["rout_s1"])
    res["i_psd_out"] = float(res["psd_out"][idx_100m] / res["rout_out"])
    return res


def _run_trnoise_worker(args) -> tuple[str, np.ndarray, float]:
    base_text, tag, corner, temp, vdd, code, i_psd_drv, i_psd_s1, i_psd_out, n_cycles, nt_ps, seed = args
    t0 = time.time()
    vth = vdd / 2.0
    tclk_ns = 1.6 if corner == "ss" else 1.2
    tpw_ns = tclk_ns / 2.0 - 0.04
    tstop_ns = (n_cycles + 2) * tclk_ns
    tstep_ps = 4.0 if nt_ps >= 4.0 else 1.5

    nt = nt_ps * 1e-12
    i_na_drv = i_psd_drv / math.sqrt(2.0 * nt)
    i_na_s1 = i_psd_s1 / math.sqrt(2.0 * nt)
    i_na_out = i_psd_out / math.sqrt(2.0 * nt)

    bits = [(code >> b) & 1 for b in range(7)]
    alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.6f}" for b in range(7))

    trnoise_sources = f"""
.save v(in) v(out)
* Calibrated BSIM4 Gaussian Transient Noise sources (NT={nt_ps:g}p, white stationary @ 100 MHz, V_M bias)
IN_M0  x1.mid0 0 DC 0 TRNOISE({i_na_drv:.4e} {nt_ps:g}p 0 0)
IN_S1  x1.stg1 0 DC 0 TRNOISE({i_na_s1:.4e} {nt_ps:g}p 0 0)
IN_M1  x1.mid1 0 DC 0 TRNOISE({i_na_drv:.4e} {nt_ps:g}p 0 0)
IN_OUT out     0 DC 0 TRNOISE({i_na_out:.4e} {nt_ps:g}p 0 0)
"""
    txt = _prepare_base_netlist(base_text, corner, temp, vdd, tpw_ns, tclk_ns)
    txt = txt.replace("x1 IN OUT VDD VSS", trnoise_sources + "\nx1 IN OUT VDD VSS")

    raw_p = TMP_DIR / f"trnoise_{tag}_s{seed}.raw"
    ctrl = f""".control
set num_threads=1
set seed = {seed}
{alters}
tran {tstep_ps:g}p {tstop_ns:.2f}n 0 {nt_ps:g}p
write {raw_p} v(in) v(out)
quit
.endc"""

    sp_path = TMP_DIR / f"jitter_trnoise_{tag}_s{seed}.spice"
    sp_path.write_text(re.sub(r"\.control.*?\.endc", ctrl, txt, flags=re.S))
    r = run_ngspice(sp_path)
    if r.returncode != 0 or not raw_p.exists():
        raise RuntimeError(f"TRNOISE sim failed for {tag} seed={seed}: {r.stderr[-500:]}\n{r.stdout[-400:]}")

    raw_bytes = raw_p.read_bytes()
    marker = b"Binary:\n"
    idx = raw_bytes.index(marker) + len(marker)
    hdr_txt = raw_bytes[:idx].decode("ascii", errors="ignore")
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr_txt).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr_txt).group(1))
    arr = np.frombuffer(raw_bytes[idx:], dtype="<f8", count=npts * nvars).reshape(npts, nvars)
    t, vin, vout = arr[:, 0], arr[:, 1], arr[:, 2]

    def rising_crossings(tv, vv, thresh):
        ix = np.nonzero((vv[:-1] < thresh) & (vv[1:] >= thresh))[0]
        return tv[ix] + (thresh - vv[ix]) / (vv[ix + 1] - vv[ix]) * (tv[ix + 1] - tv[ix])

    tin_r = rising_crossings(t, vin, vth)
    tout_r = rising_crossings(t, vout, vth)
    m = min(len(tin_r), len(tout_r), n_cycles + 1)
    delays_ps = (tout_r[1:m] - tin_r[1:m]) * 1e12
    raw_p.unlink(missing_ok=True)
    return tag, delays_ps, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycles", type=int, default=500, help="Total TRNOISE cycles per case (default: 500)")
    ap.add_argument("--nt-ps", type=float, default=5.0, help="TRNOISE NT / maxstep in ps (default: 5.0)")
    ap.add_argument("--workers", type=int, default=8, help="Parallel Ngspice workers (default: 8)")
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")
    base_text = BASE_SPICE.read_text()

    cases = [
        ("tt_c0",   "tt",  27.0, 1.80,   0,  0),
        ("tt_c64",  "tt",  27.0, 1.80,  64, 32),
        ("tt_c127", "tt",  27.0, 1.80, 127, 64),
        ("ss_c127", "ss", 125.0, 1.62, 127, 64),
    ]

    print("=== STEP 1: Slew Rates, Energy & Unified BSIM4 .noise at exact V_M (combined lib) ===", flush=True)
    ac_results = {}
    with ThreadPoolExecutor(max_workers=min(args.workers, 8)) as ex:
        slew_futs = {c[0]: ex.submit(extract_slew_and_energy, base_text, c[0], c[1], c[2], c[3], c[4]) for c in cases}
        nz_futs = {c[0]: ex.submit(run_stage_bsim4_noise, c[0], c[1], c[2], c[3], c[5]) for c in cases}
        for tag, corner, temp, vdd, code, _ in cases:
            slew = slew_futs[tag].result()
            nz = nz_futs[tag].result()
            jt_m0 = (nz["vn_drv"] / slew["sr_m0"]) * 1e15
            jt_s1 = (nz["vn_s1"] / slew["sr_s1"]) * 1e15
            jt_m1 = (nz["vn_drv"] / slew["sr_m1"]) * 1e15
            jt_out = (nz["vn_out"] / slew["sr_out"]) * 1e15
            jt_tot = math.sqrt(jt_m0**2 + jt_s1**2 + jt_m1**2 + jt_out**2)
            ac_results[tag] = {
                "corner": corner.upper(), "temp": temp, "vdd": vdd, "code": code,
                **slew, **nz,
                "jt_m0": jt_m0, "jt_s1": jt_s1, "jt_m1": jt_m1, "jt_out": jt_out, "jt_ac_tot": jt_tot,
            }
            print(
                f"  {tag:8s}: td={slew['td']:6.2f} ps | V_M={nz['vm_d']:.4f} V | "
                f"AC_Jit={jt_tot:6.2f} fs (MID0={jt_m0:.1f}, STG1={jt_s1:.1f}, MID1={jt_m1:.1f}, OUT={jt_out:.1f}) | "
                f"i_psd=[{nz['i_psd_drv']*1e12:.2f}, {nz['i_psd_s1']*1e12:.2f}] pA/√Hz | "
                f"E_rise={slew['e_rise']:6.1f} fJ, E_cyc={slew['e_cycle']:6.1f} fJ",
                flush=True,
            )

    # Save GAW-ready Noise PSD .raw file
    f_axis = ac_results["tt_c127"]["freq"]
    write_binary_raw(
        RES_DIR / "jitter_noise_psd.raw",
        "SKY130 BSIM4 Output Noise PSD at V_M (nV/sqrt(Hz))",
        ["frequency", "psd_drv_tt_c0_nV", "psd_drv_tt_c127_nV", "psd_s1_tt_nV", "psd_drv_ss_c127_nV"],
        ["frequency", "notype", "notype", "notype", "notype"],
        [
            f_axis,
            ac_results["tt_c0"]["psd_drv"] * 1e9,
            ac_results["tt_c127"]["psd_drv"] * 1e9,
            ac_results["tt_c127"]["psd_s1"] * 1e9,
            ac_results["ss_c127"]["psd_drv"] * 1e9,
        ],
    )

    print(f"\n=== STEP 2: Running {args.cycles}-Cycle TRNOISE (NT={args.nt_ps:g} ps, workers={args.workers}) ===", flush=True)
    shards_per_case = max(1, args.workers // len(cases))
    per_shard = math.ceil(args.cycles / shards_per_case)
    jobs = []
    for ci, (tag, corner, temp, vdd, code, _) in enumerate(cases):
        r_ac = ac_results[tag]
        for sh in range(shards_per_case):
            jobs.append((
                base_text, tag, corner, temp, vdd, code,
                r_ac["i_psd_drv"], r_ac["i_psd_s1"], r_ac["i_psd_out"],
                per_shard, args.nt_ps, 202612220 + ci * 100 + sh,
            ))

    by_tag = {c[0]: [] for c in cases}
    t_tr0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for tag, delays_ps, dt in ex.map(_run_trnoise_worker, jobs):
            by_tag[tag].append(delays_ps)
            print(f"  [shard] {tag:8s} ({len(delays_ps)} cyc in {dt:.1f}s): rms={np.std(delays_ps, ddof=1)*1e3:.2f} fs", flush=True)

    tr_results = {}
    for tag, *_ in cases:
        all_d = np.concatenate(by_tag[tag])[:args.cycles]
        n = len(all_d)
        jt_tr_fs = float(np.std(all_d, ddof=1) * 1e3)
        se_fs = float(jt_tr_fs / math.sqrt(2.0 * max(1, n - 1)))
        mean_ps = float(np.mean(all_d))
        p2p_fs = float((np.max(all_d) - np.min(all_d)) * 1e3)
        tr_results[tag] = {
            "delays_ps": all_d, "mean_ps": mean_ps, "jt_tr_fs": jt_tr_fs,
            "se_fs": se_fs, "p2p_fs": p2p_fs, "n": n,
        }
        print(
            f"  => {tag:8s}: N={n} | Mean={mean_ps:.3f} ps | TR_Jit={jt_tr_fs:.2f} ± {se_fs:.2f} fs | P2P={p2p_fs:.1f} fs",
            flush=True,
        )
    print(f"Step 2 completed in {time.time() - t_tr0:.1f}s", flush=True)

    # Save GAW-ready delay jitter sequence .raw
    n_min = min(tr_results[t]["n"] for t in tr_results)
    cyc = np.arange(1, n_min + 1, dtype=float)
    write_binary_raw(
        RES_DIR / "jitter_trnoise_500cycles.raw",
        f"DCDL {n_min}-Cycle TRNOISE Delay Deviation (fs)",
        ["cycle", "dt_tt_c0_fs", "dt_tt_c64_fs", "dt_tt_c127_fs", "dt_ss_c127_fs"],
        ["notype", "notype", "notype", "notype", "notype"],
        [
            cyc,
            (tr_results["tt_c0"]["delays_ps"][:n_min] - tr_results["tt_c0"]["mean_ps"]) * 1e3,
            (tr_results["tt_c64"]["delays_ps"][:n_min] - tr_results["tt_c64"]["mean_ps"]) * 1e3,
            (tr_results["tt_c127"]["delays_ps"][:n_min] - tr_results["tt_c127"]["mean_ps"]) * 1e3,
            (tr_results["ss_c127"]["delays_ps"][:n_min] - tr_results["ss_c127"]["mean_ps"]) * 1e3,
        ],
    )

    # Save JSON for downstream scripts (e.g. layout/pex/run_pex_jitter.py)
    json_out = {}
    for tag, *_ in cases:
        a, t = ac_results[tag], tr_results[tag]
        json_out[tag] = {
            "delay": t["mean_ps"], "sr_m0": a["sr_m0"] / 1e9, "sr_s1": a["sr_s1"] / 1e9,
            "vm_d": a["vm_d"], "vn_drv": a["vn_drv"] * 1e6, "vn_s1": a["vn_s1"] * 1e6, "vn_out": a["vn_out"] * 1e6,
            "i_psd_drv_pA": a["i_psd_drv"] * 1e12, "i_psd_s1_pA": a["i_psd_s1"] * 1e12,
            "ac_jit": a["jt_ac_tot"], "tr_jit": t["jt_tr_fs"], "tr_se": t["se_fs"],
            "p2p": t["p2p_fs"], "n_cyc": t["n"], "e_rise": a["e_rise"], "e_cyc": a["e_cycle"],
        }
    (RES_DIR / "jitter_energy_summary.json").write_text(json.dumps(json_out, indent=2), encoding="utf-8")

    # Write cleanly aligned summary report
    lines = [
        "=" * 124,
        f"SKY130 7-BIT DCDL (SPEC B) — PRE-LAYOUT JITTER (BSIM4 .noise @ V_M + {args.cycles}-CYCLE TRNOISE) & ENERGY",
        f"Library: combined/sky130.lib.spice (.spiceinit) | Options: method=gear rshunt=1e12 reltol=1e-4 | NT={args.nt_ps:g} ps",
        "=" * 124,
        f"{'Case':<8s} {'Corner':>6s} {'Temp':>5s} {'VDD':>5s} {'Code':>4s} {'Delay(ps)':>9s} "
        f"{'AC_Jit(fs)':>10s} {'TR_Jit(fs)':>16s} {'P2P(fs)':>8s} {'E_rise(fJ)':>10s} {'E_cyc(fJ)':>9s} {'TR<=100fs':>10s}",
        "-" * 124,
    ]
    for tag, *_ in cases:
        a = ac_results[tag]
        t = tr_results[tag]
        status = "PASS" if t["jt_tr_fs"] <= 100.0 else "FAIL"
        tr_str = f"{t['jt_tr_fs']:6.2f} ± {t['se_fs']:4.2f}"
        lines.append(
            f"{tag:<8s} {a['corner']:>6s} {a['temp']:4.0f}C {a['vdd']:4.2f}V {a['code']:4d} "
            f"{t['mean_ps']:9.3f} {a['jt_ac_tot']:10.2f} {tr_str:>16s} {t['p2p_fs']:8.1f} "
            f"{a['e_rise']:10.1f} {a['e_cycle']:9.1f} {status:>10s}"
        )
    lines += [
        "-" * 124,
        "",
        "PER-STAGE BSIM4 .noise BREAKDOWN (ISOLATED STAGE MODEL AT EXACT DC SWITCHING THRESHOLD V_M, 1 MHz -> 50 GHz):",
        f"{'Case':<8s} {'V_M(V)':>7s} {'SR_M0':>7s} {'SR_S1':>7s} {'Vn_Drv':>8s} {'Vn_S1':>8s} {'Vn_Out':>8s} "
        f"{'J_M0':>7s} {'J_S1':>7s} {'J_M1':>7s} {'J_OUT':>7s} {'AC_Tot':>8s}",
        "-" * 102,
    ]
    for tag, *_ in cases:
        a = ac_results[tag]
        lines.append(
            f"{tag:<8s} {a['vm_d']:7.4f} {a['sr_m0']/1e9:7.2f} {a['sr_s1']/1e9:7.2f} "
            f"{a['vn_drv']*1e6:8.1f} {a['vn_s1']*1e6:8.1f} {a['vn_out']*1e6:8.1f} "
            f"{a['jt_m0']:7.2f} {a['jt_s1']:7.2f} {a['jt_m1']:7.2f} {a['jt_out']:7.2f} {a['jt_ac_tot']:8.2f}"
        )
    lines += [
        "-" * 102,
        "METHODOLOGY NOTES & LIMITATIONS:",
        "  1. AC_Jit uses isolated per-stage BSIM4 .noise (1 MHz -> 50 GHz) at Vout=Vin=V_M combined with",
        "     full-netlist 40%-60% VDD slew rates (quasi-static Vn/SR approximation).",
        "  2. TR_Jit injects white stationary Gaussian TRNOISE current sources calibrated at 100 MHz (V_M bias)",
        "     into the 4 core signal nodes (MID0, STG1, MID1, OUT) on the full netlist (ideal VDD; excludes",
        "     supply noise, decoder, input buffer, and 1/f flicker noise). Uncertainty shown is 1-sigma SE = rms/sqrt(2(N-1)).",
    ]
    rep_txt = "\n".join(lines) + "\n"
    (RES_DIR / "jitter_energy_summary.txt").write_text(rep_txt, encoding="utf-8")
    print("\n" + rep_txt, flush=True)

    if not HAS_MPL:
        print("[info] matplotlib not installed; skipped PNG redraw.", flush=True)
        return

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8), dpi=160)
    fig.suptitle(f"SKY130 7-bit DCDL (Spec B) — BSIM4 Noise PSD (@ V_M) & {args.cycles}-Cycle TRNOISE Jitter",
                 fontsize=13, fontweight="bold", y=0.98)
    ax = axes[0, 0]
    ax.loglog(f_axis / 1e6, ac_results["tt_c0"]["psd_drv"] * 1e9, color="#1A73A0", lw=2.0, label="Inv_drv + Cap (TT, C0)")
    ax.loglog(f_axis / 1e6, ac_results["tt_c127"]["psd_drv"] * 1e9, color="#E71F31", lw=2.2, label="Inv_drv + Cap (TT, C127)")
    ax.loglog(f_axis / 1e6, ac_results["ss_c127"]["psd_drv"] * 1e9, color="#E67E22", lw=2.0, ls="--", label="Inv_drv + Cap (SS 125°C, C127)")
    ax.loglog(f_axis / 1e6, ac_results["tt_c127"]["psd_s1"] * 1e9, color="#137333", lw=1.8, ls=":", label="Inv_buf S1 (TT)")
    ax.set_title("1. Output Noise PSD — BSIM4 (SKY130 combined @ V_M)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("Noise PSD (nV / √Hz)")
    ax.grid(True, which="both", alpha=0.28)
    ax.legend(fontsize=8.3, loc="lower left")

    ax = axes[0, 1]
    for tag, lbl, col in [
        ("tt_c0", "Inv_drv TT C0", "#1A73A0"),
        ("tt_c127", "Inv_drv TT C127", "#E71F31"),
        ("ss_c127", "Inv_drv SS C127", "#E67E22"),
    ]:
        f = ac_results[tag]["freq"]
        p2 = ac_results[tag]["psd_drv"] ** 2
        cum = np.sqrt(np.concatenate([[0.0], np.cumsum(0.5 * (p2[:-1] + p2[1:]) * np.diff(f))])) * 1e6
        ax.semilogx(f / 1e6, cum, lw=2.2, color=col, label=f"{lbl} (Total={cum[-1]:.1f} µVrms)")
    ax.set_title("2. Cumulative Integrated Output Noise", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Integration Upper Frequency (MHz)")
    ax.set_ylabel("Cumulative V_n,rms (µV)")
    ax.grid(True, which="both", alpha=0.28)
    ax.legend(fontsize=8.5, loc="lower right")

    for ax, tag, title_str, col in [
        (axes[1, 0], "tt_c127", "3. TRNOISE Histogram — TT (27°C, 1.80 V, C127)", "#1A73A0"),
        (axes[1, 1], "ss_c127", "4. TRNOISE Histogram — SS (125°C, 1.62 V, C127)", "#E71F31"),
    ]:
        dt_fs = (tr_results[tag]["delays_ps"] - tr_results[tag]["mean_ps"]) * 1e3
        sig = tr_results[tag]["jt_tr_fs"]
        se = tr_results[tag]["se_fs"]
        ac_sig = ac_results[tag]["jt_ac_tot"]
        ax.hist(dt_fs, bins=26, density=True, color=col, alpha=0.55, edgecolor="white", label=f"{len(dt_fs)} cycles")
        xs = np.linspace(dt_fs.min() - 20, dt_fs.max() + 20, 200)
        gauss = (1.0 / (sig * math.sqrt(2.0 * math.pi))) * np.exp(-0.5 * (xs / sig) ** 2)
        ax.plot(xs, gauss, color="#191E26", lw=2.3, label=f"TRNOISE: {sig:.2f} ± {se:.2f} fs\n(.noise Vn/SR ref: {ac_sig:.2f} fs)")
        ax.axvline(0, color="gray", ls=":", lw=1.0)
        ax.set_title(title_str, fontsize=10.2, fontweight="bold")
        ax.set_xlabel("Delay Deviation Δt (fs)")
        ax.set_ylabel("Probability Density")
        ax.grid(True, alpha=0.28)
        ax.legend(fontsize=8.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(RES_DIR / "jitter_noise_psd_and_hist.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
