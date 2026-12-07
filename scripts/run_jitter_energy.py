#!/usr/bin/env python3
"""
Full Jitter (BSIM4 .noise PSD + 500-cycle TRNOISE Gaussian Transient Noise)
and Energy/Transition characterization on the finalized 5/5 PVT PASS Xschem
netlist (`spec_b_work/spice/tb_dcdl_7bit_specB.spice`).

Outputs:
  - spec_b_work/results/jitter_energy_summary.txt  (cleanly aligned report table)
  - spec_b_work/results/jitter_noise_psd_and_hist.png (Noise PSD + Integrated Noise + 500-cycle Gaussian Histograms)
  - spec_b_work/results/jitter_noise_psd.raw       (GAW-ready Noise PSD vs frequency)
  - spec_b_work/results/jitter_trnoise_500cycles.raw (GAW-ready 500-cycle delay sequence)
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
def _find_pdk_lib() -> str:
    cands = []
    if os.environ.get("PDK_ROOT"):
        cands.append(Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/ngspice/sky130.lib.spice")
    cands += [
        Path("/usr/local/share/pdk/sky130A/libs.tech/ngspice/sky130.lib.spice"),
        Path("/usr/share/pdk/sky130A/libs.tech/ngspice/sky130.lib.spice"),
        Path("/foss/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice"),
        Path.home() / ".volare/sky130A/libs.tech/ngspice/sky130.lib.spice",
    ]
    cands += sorted((Path.home() / ".ciel/ciel/sky130/versions").glob("*/sky130A/libs.tech/ngspice/sky130.lib.spice"), reverse=True)
    for c in cands:
        if c.exists():
            return str(c)
    raise FileNotFoundError("Cannot locate sky130A sky130.lib.spice; set PDK_ROOT")

PDK_LIB = _find_pdk_lib()
TMP_DIR = WORK / "spice" / "archive_exploration"
RES_DIR = WORK / "results"
RAW_DIR = RES_DIR / "raw"
PLOT_DIR = RES_DIR / "plots"
REP_DIR = RES_DIR / "reports"

N_CYCLES = 500
MAX_WORKERS = 4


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
    return subprocess.run(["ngspice", "-b", str(sp_path)], capture_output=True, text=True, env=env)


def extract_slew_and_energy(base_text: str, tag: str, corner: str, temp: float, vdd: float, code: int) -> dict:
    """Measure exact per-stage slew rates (at VDD/2) and energy/transition from real Xschem netlist."""
    vth = vdd / 2.0
    v_lo = 0.4 * vdd
    v_hi = 0.6 * vdd
    bits = [(code >> b) & 1 for b in range(7)]
    alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.4f}" for b in range(7))

    txt = base_text
    txt = txt.replace("VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
                      f"VIN IN_RAW 0 PULSE(0 {vdd} 0.25n 40p 40p 0.6n 1.6n)")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd}")
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {corner}")
    txt = txt.replace(".temp 27", f".temp {temp}\n.option num_threads=1 method=gear")

    tstop = "1.75n" if corner == "ss" else "1.45n"
    ctrl = f""".control
set num_threads=1
set filetype=ascii
{alters}
tran 0.5p {tstop} 0 1p
meas tran t_in    WHEN v(in)={vth:.4f} RISE=1
meas tran t_out   WHEN v(out)={vth:.4f} RISE=1
meas tran t_m0_hi WHEN v(x1.mid0)={v_hi:.4f} FALL=1
meas tran t_m0_lo WHEN v(x1.mid0)={v_lo:.4f} FALL=1
meas tran t_s1_lo WHEN v(x1.stg1)={v_lo:.4f} RISE=1
meas tran t_s1_hi WHEN v(x1.stg1)={v_hi:.4f} RISE=1
meas tran t_m1_hi WHEN v(x1.mid1)={v_hi:.4f} FALL=1
meas tran t_m1_lo WHEN v(x1.mid1)={v_lo:.4f} FALL=1
meas tran t_o_lo  WHEN v(out)={v_lo:.4f} RISE=1
meas tran t_o_hi  WHEN v(out)={v_hi:.4f} RISE=1
meas tran q_rise  INTEG i(vdd) FROM=0.20n TO=0.75n
meas tran q_tot   INTEG i(vdd) FROM=0.20n TO=1.40n

let td_ps   = (t_out - t_in) * 1e12
let sr_m0   = ({v_hi - v_lo:.4f}) / (t_m0_lo - t_m0_hi)
let sr_s1   = ({v_hi - v_lo:.4f}) / (t_s1_hi - t_s1_lo)
let sr_m1   = ({v_hi - v_lo:.4f}) / (t_m1_lo - t_m1_hi)
let sr_out  = ({v_hi - v_lo:.4f}) / (t_o_hi - t_o_lo)
let e_rise  = abs(q_rise) * {vdd} * 1e15
let e_cycle = abs(q_tot)  * {vdd} * 1e15
echo "RES td=$&td_ps sr_m0=$&sr_m0 sr_s1=$&sr_s1 sr_m1=$&sr_m1 sr_out=$&sr_out e_rise=$&e_rise e_cycle=$&e_cycle"
quit
.endc"""

    sp_path = TMP_DIR / f"jitter_slew_{tag}.spice"
    sp_path.write_text(re.sub(r"\.control.*?\.endc", ctrl, txt, flags=re.S))
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Slew sim failed for {tag}: {r.stderr[-600:]}")
    for ln in r.stdout.splitlines():
        if ln.startswith("RES "):
            kv = dict(tok.split("=") for tok in ln.split()[1:])
            return {k: float(v) for k, v in kv.items()}
    raise RuntimeError(f"No RES line for {tag}: {r.stdout[-400:]}")


def run_stage_bsim4_noise(tag: str, corner: str, temp: float, vdd: float, n_on_per_stage: int) -> dict:
    """
    Run exact BSIM4 .noise (1 MHz -> 50 GHz) on the isolated Stage-Drv (Inv_drv 20/50 + 64 TG+PMOSCAP cells)
    and isolated Stage-Buf (Inv_buf 18/45 loaded by Inv_drv 20/50), biased at VDD/2 switching point.
    Also extracts Rout of each stage at VDD/2 to calibrate TRNOISE current spectral density!
    """
    vth = vdd / 2.0
    n_off = 64 - n_on_per_stage
    psd_drv_file = TMP_DIR / f"psd_drv_{tag}.txt"
    psd_buf_file = TMP_DIR / f"psd_buf_{tag}.txt"

    on_block = ""
    if n_on_per_stage > 0:
        on_block = f"""
XMTGN_ON  mid_d vdd cap_on 0   sky130_fd_pr__nfet_01v8 L=0.15 W=1.10 nf=1 m={n_on_per_stage}
XMTGP_ON  mid_d 0   cap_on vdd sky130_fd_pr__pfet_01v8 L=0.15 W=2.25 nf=1 m={n_on_per_stage}
XMCAP_ON  vdd cap_on vdd vdd   sky130_fd_pr__pfet_01v8 L=0.15 W=0.42 nf=1 m={n_on_per_stage}
"""
    off_block = ""
    if n_off > 0:
        off_block = f"""
XMTGN_OFF mid_d 0   cap_off 0   sky130_fd_pr__nfet_01v8 L=0.15 W=1.10 nf=1 m={n_off}
XMTGP_OFF mid_d vdd cap_off vdd sky130_fd_pr__pfet_01v8 L=0.15 W=2.25 nf=1 m={n_off}
XMCAP_OFF vdd cap_off vdd vdd   sky130_fd_pr__pfet_01v8 L=0.15 W=0.42 nf=1 m={n_off}
"""

    sp_txt = f"""* Isolated Per-Stage BSIM4 .noise (1 MHz -> 50 GHz) for {tag}
.lib "{PDK_LIB}" {corner}
.temp {temp}
.option num_threads=1

VDD vdd 0 {vdd}
VIN_D in_d 0 DC {vth:.4f} AC 1
VIN_B in_b 0 DC {vth:.4f} AC 1

* --- Stage A: Inv_drv (20/50u) + 64 unit cells + Inv_buf (18/45u) input cap load ---
XMP_DRV mid_d in_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=50
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_DRV mid_d in_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
{on_block}
{off_block}
* Gate load of next stage Inv_buf (18/45u, output held at VDD/2 via big R so no noise fed back)
XMP_BLD bld_y mid_d vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=45
XMN_BLD bld_y mid_d 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
R_BLD   bld_y vdd 1G

* --- Stage B: Inv_buf (18/45u) loaded by next Inv_drv (20/50u) ---
XMP_BUF out_b in_b vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=45.0 nf=45
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMN_BUF out_b in_b 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=18.0 nf=18
+ ad='int((nf+1)/2)*W/nf*0.29' as='int((nf+2)/2)*W/nf*0.29' pd='2*int((nf+1)/2)*(W/nf+0.29)' ps='2*int((nf+2)/2)*(W/nf+0.29)' nrd='0.29/W' nrs='0.29/W'
XMP_DLD dld_y out_b vdd vdd sky130_fd_pr__pfet_01v8 L=0.15 W=50.0 nf=50
XMN_DLD dld_y out_b 0   0   sky130_fd_pr__nfet_01v8 L=0.15 W=20.0 nf=20
R_DLD   dld_y vdd 1G

* Small AC test current sources to measure exact output impedance Rout at 1 MHz (0A DC, 0A AC during noise)
ITEST_D 0 mid_d DC 0 AC 0
ITEST_B 0 out_b DC 0 AC 0

.control
set num_threads=1
set filetype=ascii

* 1. BSIM4 .noise on Stage Drv (1 MHz -> 50 GHz)
noise v(mid_d) vin_d dec 50 1e6 50e9
setplot noise1
wrdata {psd_drv_file} onoise_spectrum
setplot noise2
let vn_drv = onoise_total
echo "VN_DRV=$&vn_drv"
destroy all

* 2. BSIM4 .noise on Stage Buf (1 MHz -> 50 GHz)
noise v(out_b) vin_b dec 50 1e6 50e9
setplot noise1
wrdata {psd_buf_file} onoise_spectrum
setplot noise2
let vn_buf = onoise_total
echo "VN_BUF=$&vn_buf"
destroy all

* 3. Measure small-signal Rout of Stage Drv and Stage Buf at 1 MHz
alter @vin_d[ac] = 0
alter @vin_b[ac] = 0
alter @itest_d[ac] = 1
ac lin 1 1e6 1e6
let rout_d = mag(v(mid_d))
echo "ROUT_DRV=$&rout_d"
destroy all

alter @itest_d[ac] = 0
alter @itest_b[ac] = 1
ac lin 1 1e6 1e6
let rout_b = mag(v(out_b))
echo "ROUT_BUF=$&rout_b"
destroy all

quit
.endc
.end
"""
    sp_path = TMP_DIR / f"jitter_noise_{tag}.spice"
    sp_path.write_text(sp_txt)
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"Noise sim failed for {tag}: {r.stderr[-600:]}")

    res = {}
    for ln in r.stdout.splitlines():
        for k in ["VN_DRV", "VN_BUF", "ROUT_DRV", "ROUT_BUF"]:
            if ln.startswith(k + "="):
                res[k.lower()] = float(ln.split("=")[1])

    drv_psd = np.loadtxt(psd_drv_file)  # cols: freq, onoise_spectrum (V/sqrt(Hz))
    buf_psd = np.loadtxt(psd_buf_file)
    res["freq"] = drv_psd[:, 0]
    res["psd_drv"] = drv_psd[:, 1]
    res["psd_buf"] = buf_psd[:, 1]
    # Flat mid-band PSD around 100 MHz (thermal white noise floor, V/sqrt(Hz))
    idx_100m = int(np.argmin(np.abs(res["freq"] - 1e8)))
    res["i_psd_drv"] = res["psd_drv"][idx_100m] / res["rout_drv"]  # A/sqrt(Hz)
    res["i_psd_buf"] = res["psd_buf"][idx_100m] / res["rout_buf"]  # A/sqrt(Hz)
    return res


def run_trnoise_500(base_text: str, tag: str, corner: str, temp: float, vdd: float, code: int,
                    i_psd_drv: float, i_psd_buf: float, n_cycles: int = N_CYCLES) -> tuple[str, np.ndarray, float]:
    """
    Run genuine time-domain Transient Noise simulation (500 clock cycles) on the full
    Xschem netlist using Ngspice Gaussian TRNOISE current sources calibrated directly
    from the BSIM4 .noise current spectral densities!
    """
    t0 = time.time()
    vth = vdd / 2.0
    tclk_ns = 1.2 if corner == "ss" else 1.0
    tpw_ns = tclk_ns / 2.0 - 0.04
    tstop_ns = (n_cycles + 2) * tclk_ns

    # TRNOISE time step NT = 5 ps -> Nyquist bandwidth f_N = 1/(2*NT) = 100 GHz (>> circuit BW ~10 GHz)
    # White Gaussian RMS amplitude I_NA = i_psd * sqrt(f_N) = i_psd / sqrt(2*NT)
    nt = 5e-12
    i_na_drv = i_psd_drv / math.sqrt(2.0 * nt)
    i_na_buf = i_psd_buf / math.sqrt(2.0 * nt)

    bits = [(code >> b) & 1 for b in range(7)]
    alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * vdd:.4f}" for b in range(7))

    # Inject 4 independent Gaussian TRNOISE current sources at the 4 signal nodes (MID0, STG1, MID1, OUT)
    # CRITICAL: .save v(in) v(out) reduces RAM from ~8 GB to < 10 MB!
    trnoise_sources = f"""
.save v(in) v(out)
* Calibrated BSIM4 Gaussian Transient Noise sources (NT=5p, f_N=100 GHz)
IN_M0  x1.mid0 0 DC 0 TRNOISE({i_na_drv:.4e} 5p 0 0)
IN_S1  x1.stg1 0 DC 0 TRNOISE({i_na_buf:.4e} 5p 0 0)
IN_M1  x1.mid1 0 DC 0 TRNOISE({i_na_drv:.4e} 5p 0 0)
IN_OUT out     0 DC 0 TRNOISE({i_na_buf:.4e} 5p 0 0)
"""
    txt = base_text
    txt = txt.replace("VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
                      f"VIN IN_RAW 0 PULSE(0 {vdd} 0.25n 40p 40p {tpw_ns:.3f}n {tclk_ns:.3f}n)")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd}")
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {corner}")
    txt = txt.replace(".temp 27", f".temp {temp}\n.option num_threads=1 method=gear")
    txt = txt.replace("x1 IN OUT VDD VSS", trnoise_sources + "\nx1 IN OUT VDD VSS")

    out_dat = TMP_DIR / f"trnoise_{n_cycles}_{tag}.dat"
    ctrl = f""".control
set num_threads=1
set seed = 20261130
{alters}
tran 4p {tstop_ns:.1f}n 0 5p
write {TMP_DIR / f'trnoise_{tag}.raw'} v(in) v(out)
quit
.endc"""

    sp_path = TMP_DIR / f"jitter_trnoise_{tag}.spice"
    sp_path.write_text(re.sub(r"\.control.*?\.endc", ctrl, txt, flags=re.S))
    r = run_ngspice(sp_path)
    if r.returncode != 0:
        raise RuntimeError(f"TRNOISE sim failed for {tag}: {r.stderr[-600:]}")

    # Parse binary .raw file (time, v(in), v(out)) and find all rising 50% crossings with linear interpolation
    raw_p = TMP_DIR / f"trnoise_{tag}.raw"
    raw_bytes = raw_p.read_bytes()
    marker = b"Binary:\n"
    idx = raw_bytes.index(marker) + len(marker)
    hdr_txt = raw_bytes[:idx].decode("ascii", errors="ignore")
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr_txt).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr_txt).group(1))
    arr = np.frombuffer(raw_bytes[idx:], dtype="<f8", count=npts * nvars).reshape(npts, nvars)
    t = arr[:, 0]
    vin = arr[:, 1]
    vout = arr[:, 2]

    def rising_crossings(tv, vv, thresh):
        mask = (vv[:-1] < thresh) & (vv[1:] >= thresh)
        ix = np.nonzero(mask)[0]
        frac = (thresh - vv[ix]) / (vv[ix + 1] - vv[ix])
        return tv[ix] + frac * (tv[ix + 1] - tv[ix])

    tin_r = rising_crossings(t, vin, vth)
    tout_r = rising_crossings(t, vout, vth)
    m = min(len(tin_r), len(tout_r), n_cycles + 1)
    # Drop cycle 0 (startup transient), keep next n_cycles
    delays_ps = (tout_r[1:m] - tin_r[1:m]) * 1e12
    np.savetxt(out_dat, np.column_stack([np.arange(1, len(delays_ps) + 1), delays_ps]),
               header="cycle td_rise_ps", fmt="%4d  %12.6f")
    # Clean up large temporary raw
    raw_p.unlink(missing_ok=True)
    return tag, delays_ps, time.time() - t0


def main():
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    for _d in (RAW_DIR, PLOT_DIR, REP_DIR):
        _d.mkdir(parents=True, exist_ok=True)
    base_text = BASE_SPICE.read_text()

    cases = [
        ("tt_c0",   "tt",  27.0, 1.80,   0,  0),
        ("tt_c64",  "tt",  27.0, 1.80,  64, 32),
        ("tt_c127", "tt",  27.0, 1.80, 127, 64),
        ("ss_c127", "ss", 125.0, 1.62, 127, 64),
    ]

    print("=== STEP 1: Extracting Slew Rates, Energy & BSIM4 .noise PSD (1 MHz -> 50 GHz) ===")
    ac_results = {}
    for tag, corner, temp, vdd, code, n_on in cases:
        slew = extract_slew_and_energy(base_text, tag, corner, temp, vdd, code)
        nz = run_stage_bsim4_noise(tag, corner, temp, vdd, n_on)

        # Per-stage jitter: sigma_t = Vn_rms / SR (in fs)
        jt_m0  = (nz["vn_drv"] / slew["sr_m0"])  * 1e15
        jt_s1  = (nz["vn_buf"] / slew["sr_s1"])  * 1e15
        jt_m1  = (nz["vn_drv"] / slew["sr_m1"])  * 1e15
        jt_out = (nz["vn_buf"] / slew["sr_out"]) * 1e15
        jt_tot = math.sqrt(jt_m0**2 + jt_s1**2 + jt_m1**2 + jt_out**2)

        ac_results[tag] = {
            "corner": corner.upper(), "temp": temp, "vdd": vdd, "code": code,
            **slew, **nz,
            "jt_m0": jt_m0, "jt_s1": jt_s1, "jt_m1": jt_m1, "jt_out": jt_out, "jt_ac_tot": jt_tot,
        }
        print(f"  {tag:8s}: td={slew['td']:6.2f} ps | AC Jitter={jt_tot:5.2f} fs "
              f"(MID0={jt_m0:.1f}, STG1={jt_s1:.1f}, MID1={jt_m1:.1f}, OUT={jt_out:.1f}) | "
              f"E_rise={slew['e_rise']:6.1f} fJ, E_cycle={slew['e_cycle']:6.1f} fJ")

    # Save GAW-ready Noise PSD .raw file (freq vs psd_drv & psd_buf in nV/sqrt(Hz)!)
    f_axis = ac_results["tt_c127"]["freq"]
    write_binary_raw(
        RAW_DIR / "jitter_noise_psd.raw",
        "SKY130 BSIM4 Output Noise PSD (nV/sqrt(Hz))",
        ["frequency", "psd_drv_tt_c0_nV", "psd_drv_tt_c127_nV", "psd_buf_tt_nV", "psd_drv_ss_c127_nV"],
        ["frequency", "notype", "notype", "notype", "notype"],
        [
            f_axis,
            ac_results["tt_c0"]["psd_drv"] * 1e9,
            ac_results["tt_c127"]["psd_drv"] * 1e9,
            ac_results["tt_c127"]["psd_buf"] * 1e9,
            ac_results["ss_c127"]["psd_drv"] * 1e9,
        ],
    )
    print(f"Saved GAW Noise PSD raw: {RAW_DIR / 'jitter_noise_psd.raw'}")

    print(f"\n=== STEP 2: Running {N_CYCLES}-Cycle Gaussian TRNOISE Transient Simulations (4 workers) ===")
    tr_results = {}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = []
        for tag, corner, temp, vdd, code, _ in cases:
            r_ac = ac_results[tag]
            futs.append(ex.submit(
                run_trnoise_500, base_text, tag, corner, temp, vdd, code,
                r_ac["i_psd_drv"], r_ac["i_psd_buf"], N_CYCLES
            ))
        for fut in futs:
            tag, delays_ps, dt = fut.result()
            jt_tr_fs = float(np.std(delays_ps, ddof=1) * 1e3)
            mean_ps = float(np.mean(delays_ps))
            p2p_fs = float((np.max(delays_ps) - np.min(delays_ps)) * 1e3)
            tr_results[tag] = {"delays_ps": delays_ps, "mean_ps": mean_ps, "jt_tr_fs": jt_tr_fs, "p2p_fs": p2p_fs, "n": len(delays_ps)}
            print(f"  Finished {tag:8s} ({len(delays_ps)} cycles in {dt:.1f}s): "
                  f"Mean={mean_ps:.3f} ps | RMS Jitter={jt_tr_fs:.2f} fs (p-p={p2p_fs:.1f} fs)")

    # Save GAW-ready 500-cycle delay jitter sequence .raw
    n_min = min(tr_results[t]["n"] for t in tr_results)
    cyc = np.arange(1, n_min + 1, dtype=float)
    write_binary_raw(
        RAW_DIR / "jitter_trnoise_500cycles.raw",
        f"DCDL {n_min}-Cycle TRNOISE Delay Deviation (fs)",
        ["cycle", "dt_tt_c0_fs", "dt_tt_c64_fs", "dt_tt_c127_fs", "dt_ss_c127_fs"],
        ["notype", "notype", "notype", "notype", "notype"],
        [
            cyc,
            (tr_results["tt_c0"]["delays_ps"][:n_min]   - tr_results["tt_c0"]["mean_ps"]) * 1e3,
            (tr_results["tt_c64"]["delays_ps"][:n_min]  - tr_results["tt_c64"]["mean_ps"]) * 1e3,
            (tr_results["tt_c127"]["delays_ps"][:n_min] - tr_results["tt_c127"]["mean_ps"]) * 1e3,
            (tr_results["ss_c127"]["delays_ps"][:n_min] - tr_results["ss_c127"]["mean_ps"]) * 1e3,
        ],
    )

    # --- Write cleanly aligned summary report ---
    lines = [
        "==========================================================================================================",
        f"SKY130 7-BIT DCDL (SPEC B) — JITTER (BSIM4 .noise + {N_CYCLES}-CYCLE TRNOISE GAUSSIAN) & ENERGY REPORT",
        "==========================================================================================================",
        f"{'Case':<9s}  {'Corner':>6s}  {'Temp':>5s}  {'VDD':>5s}  {'Code':>4s}  {'Delay(ps)':>9s}  "
        f"{'AC_Jit(fs)':>10s}  {'TR_Jit(fs)':>10s}  {'P2P(fs)':>8s}  {'E_rise(fJ)':>10s}  {'E_cyc(fJ)':>9s}  {'Spec<=100fs':>11s}",
        "-" * 116,
    ]
    for tag, _, _, _, _, _ in cases:
        a = ac_results[tag]
        t = tr_results[tag]
        status = "PASS" if (t["jt_tr_fs"] <= 100.0 and a["jt_ac_tot"] <= 100.0) else "CHECK"
        lines.append(
            f"{tag:<9s}  {a['corner']:>6s}  {a['temp']:4.0f}C  {a['vdd']:4.2f}V  {a['code']:4d}  "
            f"{t['mean_ps']:9.3f}  {a['jt_ac_tot']:10.2f}  {t['jt_tr_fs']:10.2f}  {t['p2p_fs']:8.1f}  "
            f"{a['e_rise']:10.1f}  {a['e_cycle']:9.1f}  {status:>11s}"
        )
    lines += [
        "-" * 116,
        "",
        "PER-STAGE BSIM4 NOISE-TO-JITTER BREAKDOWN (AT VDD/2 SWITCHING POINT, 1 MHz -> 50 GHz):",
        f"{'Case':<9s}  {'SR_MID0':>9s}  {'SR_STG1':>9s}  {'Vn_Drv':>9s}  {'Vn_Buf':>9s}  "
        f"{'J_MID0':>8s}  {'J_STG1':>8s}  {'J_MID1':>8s}  {'J_OUT':>8s}  {'J_Total':>8s}",
        f"{'':<9s}  {'(V/ns)':>9s}  {'(V/ns)':>9s}  {'(uVrms)':>9s}  {'(uVrms)':>9s}  "
        f"{'(fs)':>8s}  {'(fs)':>8s}  {'(fs)':>8s}  {'(fs)':>8s}  {'(fs)':>8s}",
        "-" * 96,
    ]
    for tag, _, _, _, _, _ in cases:
        a = ac_results[tag]
        lines.append(
            f"{tag:<9s}  {a['sr_m0']/1e9:9.2f}  {a['sr_s1']/1e9:9.2f}  {a['vn_drv']*1e6:9.1f}  {a['vn_buf']*1e6:9.1f}  "
            f"{a['jt_m0']:8.2f}  {a['jt_s1']:8.2f}  {a['jt_m1']:8.2f}  {a['jt_out']:8.2f}  {a['jt_ac_tot']:8.2f}"
        )

    rep_txt = "\n".join(lines) + "\n"
    rep_path = REP_DIR / "jitter_energy_summary.txt"
    rep_path.write_text(rep_txt, encoding="utf-8")
    print("\n" + rep_txt)

    # --- Plot 2x2 publication-grade figure: PSD + Cumulative Noise + 2 Gaussian Histograms ---
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8), dpi=160)
    fig.suptitle(f"SKY130 7-bit DCDL (Spec B) — BSIM4 Noise PSD & {N_CYCLES}-Cycle Gaussian Transient Noise Jitter",
                 fontsize=13, fontweight="bold", y=0.98)

    # (0,0) Output Noise PSD (log-log)
    ax = axes[0, 0]
    ax.loglog(f_axis / 1e6, ac_results["tt_c0"]["psd_drv"] * 1e9, color="#1A73A0", lw=2.0, label="Inv_drv + Cap (TT, Code 0)")
    ax.loglog(f_axis / 1e6, ac_results["tt_c127"]["psd_drv"] * 1e9, color="#E71F31", lw=2.2, label="Inv_drv + Cap (TT, Code 127)")
    ax.loglog(f_axis / 1e6, ac_results["ss_c127"]["psd_drv"] * 1e9, color="#E67E22", lw=2.0, ls="--", label="Inv_drv + Cap (SS 125°C, Code 127)")
    ax.loglog(f_axis / 1e6, ac_results["tt_c127"]["psd_buf"] * 1e9, color="#137333", lw=1.8, ls=":", label="Inv_buf (TT)")
    ax.set_title("1. Output Noise PSD — Phổ mật độ nhiễu BSIM4 (SKY130)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("Noise PSD (nV / √Hz)")
    ax.grid(True, which="both", alpha=0.28)
    ax.legend(fontsize=8.3, loc="lower left")

    # (0,1) Cumulative Integrated Output Noise vs Frequency
    ax = axes[0, 1]
    for tag, lbl, col in [
        ("tt_c0",   "Inv_drv TT Code 0",   "#1A73A0"),
        ("tt_c127", "Inv_drv TT Code 127", "#E71F31"),
        ("ss_c127", "Inv_drv SS Code 127", "#E67E22"),
    ]:
        f = ac_results[tag]["freq"]
        p2 = ac_results[tag]["psd_drv"] ** 2
        cum = np.sqrt(np.concatenate([[0.0], np.cumsum(0.5 * (p2[:-1] + p2[1:]) * np.diff(f))])) * 1e6
        ax.semilogx(f / 1e6, cum, lw=2.2, color=col, label=f"{lbl} (Total={cum[-1]:.1f} µVrms)")
    ax.set_title("2. Nhiễu tích phân tích lũy (Integrated Output Noise)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Integration Upper Frequency (MHz)")
    ax.set_ylabel("Cumulative V_n,rms (µV)")
    ax.grid(True, which="both", alpha=0.28)
    ax.legend(fontsize=8.5, loc="lower right")

    # (1,0) 500-cycle Gaussian Histogram — TT Code 127
    for ax, tag, title_str, col in [
        (axes[1, 0], "tt_c127", "3. Transient Noise Histogram — TT (27°C, 1.80 V, Code 127)", "#1A73A0"),
        (axes[1, 1], "ss_c127", "4. Transient Noise Histogram — SS (125°C, 1.62 V, Code 127)", "#E71F31"),
    ]:
        dt_fs = (tr_results[tag]["delays_ps"] - tr_results[tag]["mean_ps"]) * 1e3
        sig = tr_results[tag]["jt_tr_fs"]
        ac_sig = ac_results[tag]["jt_ac_tot"]
        ax.hist(dt_fs, bins=26, density=True, color=col, alpha=0.55, edgecolor="white", label=f"{len(dt_fs)} cycles histogram")
        xs = np.linspace(dt_fs.min() - 20, dt_fs.max() + 20, 200)
        gauss = (1.0 / (sig * math.sqrt(2.0 * math.pi))) * np.exp(-0.5 * (xs / sig) ** 2)
        ax.plot(xs, gauss, color="#191E26", lw=2.3, label=f"Gaussian fit: σ_rms = {sig:.2f} fs\n(BSIM4 .noise ref = {ac_sig:.2f} fs)")
        ax.axvline(0, color="gray", ls=":", lw=1.0)
        ax.set_title(title_str, fontsize=10.2, fontweight="bold")
        ax.set_xlabel("Delay Deviation Δt = t_d − mean(t_d) (fs)")
        ax.set_ylabel("Probability Density")
        ax.grid(True, alpha=0.28)
        ax.legend(fontsize=8.5, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    png_path = PLOT_DIR / "jitter_noise_psd_and_hist.png"
    plt.savefig(png_path, dpi=160)
    plt.close(fig)
    print(f"Saved Jitter PSD + Gaussian Histogram plot: {png_path}")


if __name__ == "__main__":
    main()
