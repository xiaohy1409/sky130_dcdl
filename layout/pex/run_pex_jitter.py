#!/usr/bin/env python3
"""
Post-Layout Jitter (BSIM4 .noise PSD at exact V_M + Gaussian TRNOISE Transient Noise)
and Energy/Transition characterization at Code 127 for TT (27C, 1.80V) and SS (125C, 1.62V).

Unified methodology (matching `spec_b_work/scripts/run_jitter_energy.py`):
  - Single PDK library: `libs.tech/combined/sky130.lib.spice` + `.spiceinit` (`ngbehavior=hsa`)
  - Unified solver options: `method=gear rshunt=1e12 reltol=1e-4`
  - BSIM4 `.noise` uses an isolated lumped per-stage equivalent circuit (R_pwr=2.5 Ohm,
    extracted C_par) biased at exact DC switching threshold V_M (Vout = Vin), combined
    with 40%-60% VDD slew rates measured directly on the full PEX netlists.
  - Time-domain TRNOISE runs directly on the full PEX netlists (`pex_rc_mr1000` & `pex_c`).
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

def _find_pdk_lib() -> str:
    candidates = []
    env_pdk = os.environ.get("PDK_ROOT", "")
    if env_pdk:
        candidates.append(Path(env_pdk) / "sky130A/libs.tech/combined/sky130.lib.spice")
    candidates.extend([
        Path("/usr/local/share/pdk/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path("/usr/share/pdk/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path("/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"),
        Path.home() / ".volare/sky130A/libs.tech/combined/sky130.lib.spice",
    ])
    candidates.extend(
        sorted((Path.home() / ".ciel/ciel/sky130/versions").glob("*/sky130A/libs.tech/combined/sky130.lib.spice"), reverse=True)
    )
    for c in candidates:
        if c.is_file():
            return str(c)
    raise FileNotFoundError("Could not locate sky130A/libs.tech/combined/sky130.lib.spice. Set PDK_ROOT.")


PEX_DIR = Path(__file__).resolve().parent
SPICE_DIR = PEX_DIR.parents[1] / "spec_b_work" / "spice"
NET_RC = PEX_DIR / "dcdl_7bit_specB_pex_rc_mr1000.spice"
NET_C = PEX_DIR / "dcdl_7bit_specB_pex_c.spice"
TMP_DIR = Path("/tmp/pex_jitter_run")
STAGE1_JSON = PEX_DIR / "postlayout_jitter_stage1.json"

PDK_LIB = _find_pdk_lib()

# Pre-Layout exact reference (loaded dynamically from spec_b_work/results/jitter_energy_summary.json if available)
PRE_JSON = PEX_DIR.parents[1] / "spec_b_work" / "results" / "jitter_energy_summary.json"
PRE_REF_FALLBACK = {
    "tt_c127": {"delay": 232.661, "sr_m0": 16.47, "sr_s1": 31.18, "vn_drv": 595.0, "vn_s1": 839.1,
                "ac_jit": 64.77, "tr_jit": 46.38, "tr_se": 1.47, "p2p": 273.3, "n_cyc": 500, "e_rise": 2656.3, "e_cyc": 5070.9},
    "ss_c127": {"delay": 336.993, "sr_m0": 9.86,  "sr_s1": 19.67, "vn_drv": 706.1, "vn_s1": 1005.2,
                "ac_jit": 125.95, "tr_jit": 65.20, "tr_se": 4.21, "p2p": 366.9, "n_cyc": 500, "e_rise": 2173.8, "e_cyc": 4294.4},
}


def load_pre_ref() -> dict:
    if PRE_JSON.is_file():
        return json.loads(PRE_JSON.read_text())
    return PRE_REF_FALLBACK

CASES = [
    ("tt_c127", "tt", 27.0, 1.80, 127),
    ("ss_c127", "ss", 125.0, 1.62, 127),
]


def get_subckt_header(spice_path: Path) -> tuple[str, list[str]]:
    txt = spice_path.read_text()
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M)
    assert m, f"Missing .subckt header in {spice_path}"
    return m.group(1), m.group(2).split()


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
VA0 A0 0 0
VA1 A1 0 0
VA2 A2 0 0
VA3 A3 0 0
VA4 A4 0 0
VA5 A5 0 0
VA6 A6 0 0
"""


def run_ngspice(sp_path: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    return subprocess.run(["ngspice", "-b", str(sp_path)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)


def extract_pex_slew_energy(netlist: Path, tag: str, proc: str, temp: float, vdd: float, code: int = 127) -> dict:
    """Measure exact per-stage 40%-60% VDD slew rates and switching energy directly on PEX netlist."""
    subname, pins = get_subckt_header(netlist)
    vth = vdd / 2.0
    v_lo = 0.4 * vdd
    v_hi = 0.6 * vdd
    bits = [(code >> b) & 1 for b in range(7)]
    alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.6f}" for b in range(7))
    t_erise_end = "1.00n" if proc == "ss" else "0.90n"

    sp_txt = f"""* Post-Layout Slew & Energy: {tag}
.lib "{PDK_LIB}" {proc}
.temp {temp}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{netlist}"
{make_tb_devices(vdd, 0.75, 2.0)}
X1 {" ".join(pins)} {subname}

.control
set num_threads=1
{alters}
tran 0.5p 1.95n 0 1p
meas tran t_in    WHEN v(in)={vth:.6g} RISE=1
meas tran t_out   WHEN v(out)={vth:.6g} RISE=1
meas tran t_m0_hi WHEN v(x1.inv_drv_0.y)={v_hi:.6g} FALL=1
meas tran t_m0_lo WHEN v(x1.inv_drv_0.y)={v_lo:.6g} FALL=1
meas tran t_s1_lo WHEN v(x1.inv_drv_1.a)={v_lo:.6g} RISE=1
meas tran t_s1_hi WHEN v(x1.inv_drv_1.a)={v_hi:.6g} RISE=1
meas tran t_m1_hi WHEN v(x1.inv_drv_1.y)={v_hi:.6g} FALL=1
meas tran t_m1_lo WHEN v(x1.inv_drv_1.y)={v_lo:.6g} FALL=1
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
.endc
.end
"""
    sp_path = TMP_DIR / f"slew_{tag}.spice"
    sp_path.write_text(sp_txt)
    t0 = time.time()
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Slew sim failed for {tag}:\n{r.stdout[-500:]}\n{r.stderr[-400:]}")
    for ln in r.stdout.splitlines():
        if ln.startswith("RES "):
            kv = {tok.split("=")[0]: float(tok.split("=")[1]) for tok in ln.split()[1:]}
            kv["elapsed"] = time.time() - t0
            print(f"[slew ] {tag:10s} ({kv['elapsed']:.1f}s): td={kv['td']:.2f} ps, SR=[{kv['sr_m0']/1e9:.2f}, {kv['sr_s1']/1e9:.2f}, {kv['sr_m1']/1e9:.2f}, {kv['sr_out']/1e9:.2f}] V/ns, E_rise={kv['e_rise']:.1f}, E_cyc={kv['e_cycle']:.1f} fJ", flush=True)
            return kv
    raise RuntimeError(f"Missing RES line for {tag}:\n{r.stdout[-600:]}")


def run_postlayout_bsim4_noise(tag: str, proc: str, temp: float, vdd: float) -> dict:
    """
    Isolated lumped Post-Layout BSIM4 .noise (1 MHz -> 50 GHz) using combined/sky130.lib.spice,
    biased at exact DC switching threshold V_M (Vout = Vin) via diode-connected replicas:
      - Stage Drv: Inv_drv (20/50u) + 64 ON TG+MCAP + Inv_buf gate + C_par=94.3f + R_pwr=2.5 Ohm
      - Stage Buf S1: Inv_buf (18/45u) + Inv_drv gate + C_par=19.1f + R_pwr=2.5 Ohm
      - Stage Buf Out: Inv_buf (18/45u) + Load (16/40u) + C_par=8.33f + R_pwr=2.5 Ohm
    """
    vth = vdd / 2.0
    psd_drv_f = TMP_DIR / f"psd_drv_{tag}.txt"
    psd_s1_f = TMP_DIR / f"psd_s1_{tag}.txt"
    psd_out_f = TMP_DIR / f"psd_out_{tag}.txt"

    sp_txt = f"""* Isolated Lumped Post-Layout BSIM4 .noise at exact V_M (1 MHz -> 50 GHz): {tag}
.lib "{PDK_LIB}" {proc}
.temp {temp}
.option num_threads=1

VDD vdd 0 {vdd:.6g}

* --- Diode-connected replicas to find exact switching threshold V_M (Vout = Vin) ---
RVDD_RD vdd vdd_rd 2.5
RVSS_RD 0   vss_rd 2.5
XMP_RD vm_d vm_d vdd_rd vdd_rd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_RD vm_d vm_d vss_rd vss_rd sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'

RVDD_RB vdd vdd_rb 2.5
RVSS_RB 0   vss_rb 2.5
XMP_RB vm_b vm_b vdd_rb vdd_rb sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_RB vm_b vm_b vss_rb vss_rb sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'

VIN_D in_d 0 DC {vth:.6g} AC 1
VIN_B1 in_b1 0 DC {vth:.6g} AC 1
VIN_BO in_bo 0 DC {vth:.6g} AC 1

* --- Stage Drv (MID0 / MID1, all 64 cells ON at Code 127) ---
RVDD_D vdd vdd_d 2.5
RVSS_D 0   vss_d 2.5
XMP_DRV mid_d in_d vdd_d vdd_d sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_DRV mid_d in_d vss_d vss_d sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMTGN_ON mid_d vdd cap_on 0   sky130_fd_pr__nfet_01v8 L=0.15 W=1.15 nf=1 m=64
XMTGP_ON mid_d 0   cap_on vdd sky130_fd_pr__pfet_01v8 L=0.15 W=2.10 nf=1 m=64
XMCAP_ON vdd cap_on vdd vdd   sky130_fd_pr__pfet_01v8 L=0.15 W=0.42 nf=1 m=64
CPAR_DRV mid_d 0 94.3f
XMP_BLD bld_y mid_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
XMN_BLD bld_y mid_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
R_BLD   bld_y vdd 1G

* --- Stage Buf S1 (STG1 -> loads Inv_drv 20/50u) ---
RVDD_B1 vdd vdd_b1 2.5
RVSS_B1 0   vss_b1 2.5
XMP_B1 out_b1 in_b1 vdd_b1 vdd_b1 sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_B1 out_b1 in_b1 vss_b1 vss_b1 sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
CPAR_B1 out_b1 0 19.1f
XMP_DLD dld_y out_b1 vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=20
XMN_DLD dld_y out_b1 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
R_DLD   dld_y vdd 1G

* --- Stage Buf Out (OUT -> loads XMP_LOAD/XMN_LOAD 16/40u) ---
RVDD_BO vdd vdd_bo 2.5
RVSS_BO 0   vss_bo 2.5
XMP_BO out_bo in_bo vdd_bo vdd_bo sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_BO out_bo in_bo vss_bo vss_bo sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
CPAR_BO out_bo 0 8.33f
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
wrdata {psd_drv_f} onoise_spectrum
setplot noise2
let vn_drv = onoise_total
echo "VN_DRV=$&vn_drv"
destroy all

noise v(out_b1) vin_b1 dec 50 1e6 50e9
setplot noise1
wrdata {psd_s1_f} onoise_spectrum
setplot noise2
let vn_s1 = onoise_total
echo "VN_S1=$&vn_s1"
destroy all

noise v(out_bo) vin_bo dec 50 1e6 50e9
setplot noise1
wrdata {psd_out_f} onoise_spectrum
setplot noise2
let vn_out = onoise_total
echo "VN_OUT=$&vn_out"
destroy all

alter @vin_d[ac] = 0
alter @vin_b1[ac] = 0
alter @vin_bo[ac] = 0
alter @itest_d[ac] = 1
ac lin 1 1e6 1e6
let r_d = mag(v(mid_d))
echo "ROUT_DRV=$&r_d"
destroy all

alter @itest_d[ac] = 0
alter @itest_b1[ac] = 1
ac lin 1 1e6 1e6
let r_s1 = mag(v(out_b1))
echo "ROUT_S1=$&r_s1"
destroy all

alter @itest_b1[ac] = 0
alter @itest_bo[ac] = 1
ac lin 1 1e6 1e6
let r_out = mag(v(out_bo))
echo "ROUT_OUT=$&r_out"
destroy all

quit
.endc
.end
"""
    sp_path = TMP_DIR / f"noise_{tag}.spice"
    sp_path.write_text(sp_txt)
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Noise sim failed for {tag}:\n{r.stdout[-500:]}\n{r.stderr[-400:]}")

    res = {}
    for ln in r.stdout.splitlines():
        for k in ["VM_D", "VM_B", "VN_DRV", "VN_S1", "VN_OUT", "ROUT_DRV", "ROUT_S1", "ROUT_OUT"]:
            if ln.startswith(k + "="):
                res[k.lower()] = float(ln.split("=")[1])

    drv_psd = np.loadtxt(psd_drv_f)
    s1_psd = np.loadtxt(psd_s1_f)
    out_psd = np.loadtxt(psd_out_f)
    idx_100m = int(np.argmin(np.abs(drv_psd[:, 0] - 1e8)))
    res["i_psd_drv"] = float(drv_psd[idx_100m, 1] / res["rout_drv"])
    res["i_psd_s1"] = float(s1_psd[idx_100m, 1] / res["rout_s1"])
    res["i_psd_out"] = float(out_psd[idx_100m, 1] / res["rout_out"])
    res["freq"] = drv_psd[:, 0].tolist()
    res["psd_drv_nV"] = (drv_psd[:, 1] * 1e9).tolist()
    res["psd_s1_nV"] = (s1_psd[:, 1] * 1e9).tolist()
    print(f"[noise] {tag:10s} (V_M={res['vm_d']:.4f}V): Vn=[drv={res['vn_drv']*1e6:.1f}, s1={res['vn_s1']*1e6:.1f}, out={res['vn_out']*1e6:.1f}] uVrms | "
          f"Rout=[{res['rout_drv']:.1f}, {res['rout_s1']:.1f}, {res['rout_out']:.1f}] Ohm | "
          f"i_psd=[{res['i_psd_drv']*1e12:.2f}, {res['i_psd_s1']*1e12:.2f}] pA/√Hz", flush=True)
    return res


def _run_trnoise_worker(args) -> tuple[np.ndarray, float]:
    netlist, tag, proc, temp, vdd, i_psd_drv, i_psd_s1, i_psd_out, n_cyc, nt_ps, seed = args
    subname, pins = get_subckt_header(netlist)
    vth = vdd / 2.0
    tclk_ns = 1.6 if proc == "ss" else 1.2
    tpw_ns = tclk_ns / 2.0 - 0.04
    tstop_ns = (n_cyc + 2) * tclk_ns
    tstep_ps = 4.0 if nt_ps >= 4.0 else 1.5
    nt = nt_ps * 1e-12
    i_na_drv = i_psd_drv / math.sqrt(2.0 * nt)
    i_na_s1 = i_psd_s1 / math.sqrt(2.0 * nt)
    i_na_out = i_psd_out / math.sqrt(2.0 * nt)
    alters = "\n".join(f"  alter @va{b}[dc] = {vdd:.6f}" for b in range(7))  # Code 127 = all 1s
    raw_p = TMP_DIR / f"trn_{tag}_s{seed}.raw"
    sp_p = TMP_DIR / f"trn_{tag}_s{seed}.spice"

    sp_txt = f"""* Post-Layout TRNOISE: {tag} seed={seed} cycles={n_cyc} NT={nt_ps:g}p
.lib "{PDK_LIB}" {proc}
.temp {temp}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{netlist}"
{make_tb_devices(vdd, tpw_ns, tclk_ns)}
.save v(in) v(out)
IN_M0  x1.inv_drv_0.y 0 DC 0 TRNOISE({i_na_drv:.4e} {nt_ps:g}p 0 0)
IN_S1  x1.inv_drv_1.a 0 DC 0 TRNOISE({i_na_s1:.4e} {nt_ps:g}p 0 0)
IN_M1  x1.inv_drv_1.y 0 DC 0 TRNOISE({i_na_drv:.4e} {nt_ps:g}p 0 0)
IN_OUT out            0 DC 0 TRNOISE({i_na_out:.4e} {nt_ps:g}p 0 0)
X1 {" ".join(pins)} {subname}

.control
set num_threads=1
set seed = {seed}
{alters}
tran {tstep_ps:g}p {tstop_ns:.2f}n 0 {nt_ps:g}p
write {raw_p} v(in) v(out)
quit
.endc
.end
"""
    sp_p.write_text(sp_txt)
    t0 = time.time()
    r = run_ngspice(sp_p)
    if r.returncode != 0 or not raw_p.exists():
        raise RuntimeError(f"TRNOISE failed for {tag} seed={seed}:\n{r.stdout[-500:]}\n{r.stderr[-400:]}")
    raw_bytes = raw_p.read_bytes()
    marker = b"Binary:\n"
    idx = raw_bytes.index(marker) + len(marker)
    hdr = raw_bytes[:idx].decode("ascii", errors="ignore")
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr).group(1))
    arr = np.frombuffer(raw_bytes[idx:], dtype="<f8", count=npts * nvars).reshape(npts, nvars)
    t, vin, vout = arr[:, 0], arr[:, 1], arr[:, 2]

    def rising(tv, vv, thresh):
        ix = np.nonzero((vv[:-1] < thresh) & (vv[1:] >= thresh))[0]
        return tv[ix] + (thresh - vv[ix]) / (vv[ix + 1] - vv[ix]) * (tv[ix + 1] - tv[ix])

    tin_r = rising(t, vin, vth)
    tout_r = rising(t, vout, vth)
    m = min(len(tin_r), len(tout_r), n_cyc + 1)
    delays_ps = (tout_r[1:m] - tin_r[1:m]) * 1e12  # drop startup cycle 0
    raw_p.unlink(missing_ok=True)
    return delays_ps, time.time() - t0


def run_trnoise_parallel(netlist: Path, tag: str, proc: str, temp: float, vdd: float,
                         nz: dict, total_cycles: int, n_workers: int, seed_base: int, nt_ps: float = 5.0) -> dict:
    per_w = math.ceil(total_cycles / n_workers)
    jobs = [
        (netlist, tag, proc, temp, vdd, nz["i_psd_drv"], nz["i_psd_s1"], nz["i_psd_out"], per_w, nt_ps, seed_base + w)
        for w in range(n_workers)
    ]
    t0 = time.time()
    chunks = []
    with ThreadPoolExecutor(max_workers=n_workers) as ex:
        for wi, (delays_ps, dt) in enumerate(ex.map(_run_trnoise_worker, jobs)):
            chunks.append(delays_ps)
            print(f"  [worker] {tag:10s} w{wi}: {len(delays_ps)} cycles in {dt:.1f}s ({dt/max(1,len(delays_ps)):.1f}s/cyc)", flush=True)
    all_d = np.concatenate(chunks)[:total_cycles]
    elapsed = time.time() - t0
    n = len(all_d)
    rms_fs = float(np.std(all_d, ddof=1) * 1e3)
    se_fs = float(rms_fs / math.sqrt(2.0 * max(1, n - 1)))
    mean_ps = float(np.mean(all_d))
    p2p_fs = float((np.max(all_d) - np.min(all_d)) * 1e3)
    out_dat = PEX_DIR / f"postlayout_jitter_trnoise_{tag}.dat"
    np.savetxt(out_dat, np.column_stack([np.arange(1, n + 1), all_d]),
               header="cycle td_rise_ps", fmt="%4d  %12.6f")
    print(f"[trn  ] {tag:12s}: {n} cycles in {elapsed:.1f}s ({elapsed/n:.2f}s/cyc eff) | "
          f"Mean={mean_ps:.3f} ps | RMS={rms_fs:.2f} ± {se_fs:.2f} fs | P2P={p2p_fs:.1f} fs", flush=True)
    return {"tag": tag, "n": n, "elapsed": elapsed, "mean_ps": mean_ps,
            "rms_fs": rms_fs, "se_fs": se_fs, "p2p_fs": p2p_fs, "delays_ps": all_d, "dat": str(out_dat)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage1-only", action="store_true", help="Run slew/energy/BSIM4 .noise + 5-cycle RC speed probe")
    ap.add_argument("--force-stage1", action="store_true", help="Recompute Stage 1 (.noise @ V_M and slews)")
    ap.add_argument("--trnoise-rc-cycles", type=int, default=0, help="Total TRNOISE cycles on PEX-RC mr1000 per corner")
    ap.add_argument("--trnoise-c-cycles", type=int, default=0, help="Total TRNOISE cycles on PEX-C per corner")
    ap.add_argument("--nt-ps", type=float, default=5.0, help="TRNOISE NT / maxstep in ps (default: 5.0)")
    ap.add_argument("--workers", type=int, default=4, help="Parallel Ngspice workers (default: 4)")
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")

    if args.stage1_only or args.force_stage1 or not STAGE1_JSON.exists():
        print("=== STAGE 1: Post-Layout Slew, Energy (PEX-RC & PEX-C) & BSIM4 .noise @ V_M (Code 127) ===", flush=True)
        with ThreadPoolExecutor(max_workers=2) as ex:
            rc_slews = list(ex.map(lambda c: extract_pex_slew_energy(NET_RC, f"rc_{c[0]}", c[1], c[2], c[3], c[4]), CASES))
            c_slews = list(ex.map(lambda c: extract_pex_slew_energy(NET_C, f"c_{c[0]}", c[1], c[2], c[3], c[4]), CASES))
        stage1 = {}
        for idx, (tag, proc, temp, vdd, code) in enumerate(CASES):
            nz = run_postlayout_bsim4_noise(tag, proc, temp, vdd)
            sl_rc = rc_slews[idx]
            sl_c = c_slews[idx]

            def ac_pack(sl):
                jm0 = (nz["vn_drv"] / sl["sr_m0"]) * 1e15
                js1 = (nz["vn_s1"] / sl["sr_s1"]) * 1e15
                jm1 = (nz["vn_drv"] / sl["sr_m1"]) * 1e15
                jo = (nz["vn_out"] / sl["sr_out"]) * 1e15
                return {"j_m0": jm0, "j_s1": js1, "j_m1": jm1, "j_out": jo,
                        "ac_jit": math.sqrt(jm0**2 + js1**2 + jm1**2 + jo**2)}

            stage1[tag] = {
                "proc": proc, "temp": temp, "vdd": vdd, "code": code,
                "rc_slew": sl_rc, "c_slew": sl_c, "noise": nz,
                "rc_ac": ac_pack(sl_rc), "c_ac": ac_pack(sl_c),
            }
            ra = stage1[tag]["rc_ac"]
            print(f"  => {tag} RC AC_Jit={ra['ac_jit']:.2f} fs (MID0={ra['j_m0']:.1f}, STG1={ra['j_s1']:.1f}, MID1={ra['j_m1']:.1f}, OUT={ra['j_out']:.1f})", flush=True)
        STAGE1_JSON.write_text(json.dumps(stage1, indent=2))
    else:
        stage1 = json.loads(STAGE1_JSON.read_text())

    if args.stage1_only:
        print("=== SPEED PROBE: 5-cycle TRNOISE on PEX-RC mr1000 (TT C127) ===", flush=True)
        nz_tt = stage1["tt_c127"]["noise"]
        d_p, dt_p = _run_trnoise_worker((NET_RC, "probe_tt", "tt", 27.0, 1.80,
                                         nz_tt["i_psd_drv"], nz_tt["i_psd_s1"], nz_tt["i_psd_out"], 5, args.nt_ps, 999))
        print(f"PROBE DONE: {len(d_p)} cycles in {dt_p:.1f}s ({dt_p/len(d_p):.2f}s/cycle), mean={np.mean(d_p):.3f} ps, rms={np.std(d_p, ddof=1)*1e3:.2f} fs", flush=True)
        return

    tr_rc, tr_c = {}, {}
    if args.trnoise_rc_cycles > 0:
        print(f"=== STAGE 2A: Post-Layout PEX-RC TRNOISE ({args.trnoise_rc_cycles} cycles/corner, NT={args.nt_ps:g} ps) ===", flush=True)
        for ci, (tag, proc, temp, vdd, code) in enumerate(CASES):
            tr_rc[tag] = run_trnoise_parallel(NET_RC, f"rc_{tag}", proc, temp, vdd,
                                              stage1[tag]["noise"], args.trnoise_rc_cycles,
                                              args.workers, seed_base=202612220 + ci * 100, nt_ps=args.nt_ps)
    if args.trnoise_c_cycles > 0:
        print(f"=== STAGE 2B: Post-Layout PEX-C TRNOISE ({args.trnoise_c_cycles} cycles/corner, NT={args.nt_ps:g} ps) ===", flush=True)
        for ci, (tag, proc, temp, vdd, code) in enumerate(CASES):
            tr_c[tag] = run_trnoise_parallel(NET_C, f"c_{tag}", proc, temp, vdd,
                                             stage1[tag]["noise"], args.trnoise_c_cycles,
                                             args.workers, seed_base=202612620 + ci * 100, nt_ps=args.nt_ps)
    else:
        for tag, *_ in CASES:
            p = PEX_DIR / f"postlayout_jitter_trnoise_c_{tag}.dat"
            if p.is_file():
                arr = np.loadtxt(p)[:, 1]
                n = len(arr)
                rms = float(np.std(arr, ddof=1) * 1e3)
                tr_c[tag] = {
                    "tag": f"c_{tag}", "n": n, "mean_ps": float(np.mean(arr)),
                    "rms_fs": rms, "se_fs": float(rms / math.sqrt(2.0 * max(1, n - 1))),
                    "p2p_fs": float((np.max(arr) - np.min(arr)) * 1e3), "delays_ps": arr, "dat": str(p),
                }
    if not tr_rc:
        for tag, *_ in CASES:
            p = PEX_DIR / f"postlayout_jitter_trnoise_rc_{tag}.dat"
            if p.is_file():
                arr = np.loadtxt(p)[:, 1]
                n = len(arr)
                rms = float(np.std(arr, ddof=1) * 1e3)
                tr_rc[tag] = {
                    "tag": f"rc_{tag}", "n": n, "mean_ps": float(np.mean(arr)),
                    "rms_fs": rms, "se_fs": float(rms / math.sqrt(2.0 * max(1, n - 1))),
                    "p2p_fs": float((np.max(arr) - np.min(arr)) * 1e3), "delays_ps": arr, "dat": str(p),
                }

    pre_ref = load_pre_ref()

    # Write summary table
    lines = [
        "=" * 124,
        "SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT JITTER (BSIM4 .noise @ V_M + TRNOISE) & ENERGY AT CODE 127 (TT & SS)",
        f"RC Netlist: {NET_RC.name} (MOS=1760, C=219, R=11521) | C Netlist: {NET_C.name} (MOS=1760, C=1831, R=0) | NT={args.nt_ps:g} ps",
        "=" * 124,
        f"{'Case':<16} {'Delay(ps)':>9} {'SR_M0':>7} {'SR_S1':>7} {'AC_Jit':>8} {'TR_Jit (1σ SE)':>16} {'P2P(fs)':>8} {'N_cyc':>6} {'E_rise':>8} {'E_cyc':>8} {'TR<=100fs':>10}",
        "-" * 124,
    ]
    for tag, proc, temp, vdd, code in CASES:
        p = pre_ref[tag]
        p_se = p.get("tr_se", p["tr_jit"] / math.sqrt(2.0 * max(1, p.get("n_cyc", 500) - 1)))
        p_n = p.get("n_cyc", 500)
        lines.append(
            f"{'Pre ' + tag:<16} {p['delay']:9.2f} {p['sr_m0']:7.2f} {p['sr_s1']:7.2f} "
            f"{p['ac_jit']:7.2f}  {p['tr_jit']:6.2f} ± {p_se:4.2f}  {p['p2p']:8.1f} {p_n:>6} {p['e_rise']:8.1f} {p['e_cyc']:8.1f} {('PASS' if p['tr_jit'] <= 100 else 'FAIL'):>10}"
        )
        s = stage1[tag]
        if tag in tr_c:
            tc = tr_c[tag]
            lines.append(
                f"{'PEX-C ' + tag:<16} {s['c_slew']['td']:9.2f} {s['c_slew']['sr_m0']/1e9:7.2f} {s['c_slew']['sr_s1']/1e9:7.2f} "
                f"{s['c_ac']['ac_jit']:7.2f}  {tc['rms_fs']:6.2f} ± {tc['se_fs']:4.2f}  {tc['p2p_fs']:8.1f} {tc['n']:>6} "
                f"{s['c_slew']['e_rise']:8.1f} {s['c_slew']['e_cycle']:8.1f} {('PASS' if tc['rms_fs'] <= 100 else 'FAIL'):>10}"
            )
        if tag in tr_rc:
            tr = tr_rc[tag]
            lines.append(
                f"{'PEX-RC ' + tag:<16} {s['rc_slew']['td']:9.2f} {s['rc_slew']['sr_m0']/1e9:7.2f} {s['rc_slew']['sr_s1']/1e9:7.2f} "
                f"{s['rc_ac']['ac_jit']:7.2f}  {tr['rms_fs']:6.2f} ± {tr['se_fs']:4.2f}  {tr['p2p_fs']:8.1f} {tr['n']:>6} "
                f"{s['rc_slew']['e_rise']:8.1f} {s['rc_slew']['e_cycle']:8.1f} {('PASS' if tr['rms_fs'] <= 100 else 'FAIL'):>10}"
            )
        lines.append("-" * 124)
    lines.append("PER-STAGE POST-LAYOUT LUMPED BSIM4 .noise BREAKDOWN (AT EXACT V_M, 1 MHz -> 50 GHz; SLEWS FROM FULL PEX-RC):")
    for tag, *_ in CASES:
        s = stage1[tag]
        ra, nz = s["rc_ac"], s["noise"]
        lines.append(
            f"  {tag:<8} (V_M={nz.get('vm_d', 0):.4f}V): Vn=[drv={nz['vn_drv']*1e6:5.1f}, s1={nz['vn_s1']*1e6:5.1f}, out={nz['vn_out']*1e6:5.1f}] uVrms | "
            f"J=[MID0={ra['j_m0']:5.2f}, STG1={ra['j_s1']:5.2f}, MID1={ra['j_m1']:5.2f}, OUT={ra['j_out']:5.2f}] -> AC_Tot={ra['ac_jit']:5.2f} fs"
        )
    lines += [
        "-" * 124,
        "METHODOLOGY NOTES & LIMITATIONS:",
        "  1. AC_Jit uses a hand-built lumped single-stage equivalent (R_pwr=2.5 Ohm, extracted C_par) biased at",
        "     Vout=Vin=V_M combined with 40%-60% VDD slew rates measured on the full PEX netlist (not full-netlist .noise).",
        "  2. TR_Jit runs directly on the full PEX netlist with white stationary Gaussian TRNOISE calibrated at 100 MHz",
        "     (V_M bias) at 4 core signal nodes (MID0, STG1, MID1, OUT); excludes VDD noise, decoder, input buffer, and 1/f noise.",
        "=" * 124,
    ]
    txt = "\n".join(lines) + "\n"
    (PEX_DIR / "postlayout_jitter_energy_summary.txt").write_text(txt)
    print("\n" + txt, flush=True)

    # Generate comparison plot (Noise PSD + TRNOISE Jitter Histograms)
    if not HAS_MPL:
        print("[warn ] matplotlib not available; skipping PNG plot generation.", flush=True)
        return
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), dpi=140)
    f_arr = np.array(stage1["tt_c127"]["noise"]["freq"]) / 1e9
    axes[0].loglog(f_arr, stage1["tt_c127"]["noise"]["psd_drv_nV"], label="TT Drv (MID0/1)", lw=1.8)
    axes[0].loglog(f_arr, stage1["tt_c127"]["noise"]["psd_s1_nV"], label="TT Buf (STG1)", lw=1.8)
    axes[0].loglog(f_arr, stage1["ss_c127"]["noise"]["psd_drv_nV"], "--", label="SS Drv (MID0/1)", lw=1.8)
    axes[0].set_title("Post-Layout BSIM4 Noise PSD (C127)")
    axes[0].set_xlabel("Frequency (GHz)")
    axes[0].set_ylabel("Output Noise (nV/√Hz)")
    axes[0].grid(True, which="both", alpha=0.3)
    axes[0].legend(fontsize=8)

    for ax, (tag, title) in zip(axes[1:], [("tt_c127", "TT (27°C, 1.80 V) — Code 127"), ("ss_c127", "SS (125°C, 1.62 V) — Code 127")]):
        if tag in tr_c:
            dc = (tr_c[tag]["delays_ps"] - tr_c[tag]["mean_ps"]) * 1e3
            ax.hist(dc, bins=24, density=True, alpha=0.45, color="#1f77b4",
                    label=f"PEX-C (N={tr_c[tag]['n']}): σ={tr_c[tag]['rms_fs']:.1f} fs")
        if tag in tr_rc:
            dr = (tr_rc[tag]["delays_ps"] - tr_rc[tag]["mean_ps"]) * 1e3
            ax.hist(dr, bins=18, density=True, alpha=0.65, color="#d62728",
                    label=f"PEX-RC (N={tr_rc[tag]['n']}): σ={tr_rc[tag]['rms_fs']:.1f} fs")
        ax.axvline(0, color="k", lw=0.8, ls="--")
        ax.set_title(title)
        ax.set_xlabel("Delay Variation Δt_d (fs)")
        ax.set_ylabel("Density")
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=8)

    fig.suptitle("SKY130 7-bit DCDL (Spec B) — Post-Layout Jitter at Code 127", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(PEX_DIR / "postlayout_jitter_histograms.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
