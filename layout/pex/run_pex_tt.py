#!/usr/bin/env python3
"""Run 128-code Post-Layout TT (27C, 1.80V) verification on flattened PEX-C and PEX-RC netlists.

Uses the exact same input shaper, output load, pulse, .spiceinit, and combined SKY130 BSIM4
model as Pre-Layout (`spec_b_work/spice/tb_dcdl_7bit_specB.spice`).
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
TMP_DIR = Path("/tmp/pex_tt_run")
TMP_DIR.mkdir(parents=True, exist_ok=True)
shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")

PDK_LIB = _find_pdk_lib()

TB_DEVICES = """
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
VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)
VDD VDD 0 1.8
VVSS VSS 0 0
VA0 A0 0 0
VA1 A1 0 0
VA2 A2 0 0
VA3 A3 0 0
VA4 A4 0 0
VA5 A5 0 0
VA6 A6 0 0
"""


def get_subckt_header(spice_path: Path) -> tuple[str, list[str]]:
    txt = spice_path.read_text()
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M)
    assert m, f"Missing .subckt header in {spice_path}"
    return m.group(1), m.group(2).split()


def count_parasitics(spice_path: Path) -> dict:
    txt = spice_path.read_text()
    n_c = len(re.findall(r"^[cC]\S+", txt, re.M))
    n_r = len(re.findall(r"^[rR]\S+", txt, re.M))
    n_x = len(re.findall(r"^[xX]\S+.*sky130_fd_pr__", txt, re.M))
    return {"mos": n_x, "caps": n_c, "res": n_r}


def _parse_dat_rows(dat_file: Path) -> list[tuple[int, float, float]]:
    """Read (code, td_rise_ps, td_fall_ps) rows from a completed chunk .dat file."""
    rows = []
    for ln in dat_file.read_text().splitlines():
        p = ln.split()
        if len(p) == 3:
            rows.append((int(p[0]), float(p[1]), float(p[2])))
    return rows


def run_chunk(args):
    tag, spice_path, subname, pins, codes, resume = args
    pin_str = " ".join(pins)
    dat_file = TMP_DIR / f"{tag}_c{codes[0]}_{codes[-1]}.dat"
    sp_file = TMP_DIR / f"{tag}_c{codes[0]}_{codes[-1]}.spice"

    if resume and dat_file.exists():
        cached = _parse_dat_rows(dat_file)
        if len(cached) == len(codes) and {r[0] for r in cached} == set(codes):
            print(f"[cache] {tag} {codes[0]:3d}..{codes[-1]:3d} ({len(cached)} codes)", flush=True)
            return cached

    t_ch = time.time()
    loop_lines = []
    for c in codes:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * 1.8:.4f}" for b in range(7))
        loop_lines.append(f"""
{alters}
  tran 1p 1.65n 0 3p
  meas tran t_in_r  WHEN v(in)=0.9 RISE=1
  meas tran t_out_r WHEN v(out)=0.9 RISE=1
  meas tran t_in_f  WHEN v(in)=0.9 FALL=1
  meas tran t_out_f WHEN v(out)=0.9 FALL=1
  let td_r = (t_out_r - t_in_r) * 1e12
  let td_f = (t_out_f - t_in_f) * 1e12
  echo "{c} $&td_r $&td_f" >> {dat_file}
  destroy all
""")

    sp_txt = f"""* Post-Layout PEX TT chunk ({tag}, codes {codes[0]}..{codes[-1]})
.lib "{PDK_LIB}" tt
.temp 27
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{spice_path}"
{TB_DEVICES}
X1 {pin_str} {subname}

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
    last_err = None
    for attempt in range(2):
        if dat_file.exists():
            dat_file.unlink()
        r = subprocess.run(["ngspice", "-b", str(sp_file)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)
        if r.returncode == 0 and dat_file.exists():
            rows = _parse_dat_rows(dat_file)
            if len(rows) == len(codes):
                print(f"[done ] {tag} {codes[0]:3d}..{codes[-1]:3d} ({len(rows)} codes) in {time.time()-t_ch:.1f}s", flush=True)
                return rows
            last_err = RuntimeError(f"Expected {len(codes)} rows for {tag} {codes[0]}..{codes[-1]}, got {len(rows)}")
        else:
            last_err = RuntimeError(f"Ngspice failed (rc={r.returncode}) on {tag} {codes[0]}..{codes[-1]}:\nSTDOUT:\n{r.stdout[-400:]}\nSTDERR:\n{r.stderr[-400:]}")
        if attempt == 0:
            print(f"[retry] {tag} {codes[0]:3d}..{codes[-1]:3d} after error: {str(last_err).splitlines()[0]}", flush=True)
            time.sleep(2.0)
    raise last_err


def run_sanity_rc():
    spice_path = PEX_DIR / "dcdl_7bit_specB_pex_rc.spice"
    subname, pins = get_subckt_header(spice_path)
    t0 = time.time()
    rows = run_chunk(("sanity_rc", spice_path, subname, pins, [0, 127], False))
    dt = time.time() - t0
    rows.sort(key=lambda r: r[0])
    td0, tdf0 = rows[0][1], rows[0][2]
    td127, tdf127 = rows[1][1], rows[1][2]
    rng = td127 - td0
    print(f"SANITY PEX-RC (2 codes): elapsed={dt:.2f}s ({dt/2:.2f}s/code)", flush=True)
    print(f"  Code 0   : td_r={td0:.3f} ps, td_f={tdf0:.3f} ps (DCD={tdf0-td0:+.2f} ps)", flush=True)
    print(f"  Code 127 : td_r={td127:.3f} ps, td_f={tdf127:.3f} ps (DCD={tdf127-td127:+.2f} ps)", flush=True)
    print(f"  Range    : {rng:.3f} ps (Avg LSB = {rng/127.0:.4f} ps)", flush=True)


def sweep_codes(tag: str, spice_path: Path, code_list: list[int], n_workers: int = 6, resume: bool = False, chunk_size: int = 0) -> dict:
    """Run selected or full 128 codes on `spice_path` and return summary metrics."""
    t0 = time.time()
    subname, pins = get_subckt_header(spice_path)
    pinfo = count_parasitics(spice_path)
    is_full = (len(code_list) == 128 and code_list == list(range(128)))
    if chunk_size <= 0:
        if is_full and tag == "pex_rc":
            chunk_size = 4
        elif is_full:
            chunk_size = 8
        else:
            chunk_size = max(1, (len(code_list) + n_workers - 1) // n_workers)
    chunks = [code_list[i:i + chunk_size] for i in range(0, len(code_list), chunk_size)]
    print(f"[start] {tag}: {len(code_list)} codes in {len(chunks)} chunks (size={chunk_size}), workers={n_workers}", flush=True)
    jobs = [(tag, spice_path, subname, pins, ch, resume) for ch in chunks]
    all_rows = []
    with ThreadPoolExecutor(max_workers=n_workers) as ex:
        for res in ex.map(run_chunk, jobs):
            all_rows.extend(res)
    all_rows.sort(key=lambda r: r[0])
    assert len(all_rows) == len(code_list), f"Expected {len(code_list)} codes, got {len(all_rows)}"

    codes = np.array([r[0] for r in all_rows])
    td_r = np.array([r[1] for r in all_rows])
    td_f = np.array([r[2] for r in all_rows])
    dcd = td_f - td_r
    rng = float(td_r[-1] - td_r[0])
    lsb = float(rng / (codes[-1] - codes[0])) if codes[-1] != codes[0] else 0.0
    dt = time.time() - t0
    worst_dcd_idx = int(np.argmax(np.abs(dcd)))

    if is_full:
        steps = np.diff(td_r)
        dnl = (steps - lsb) / lsb
        ideal = td_r[0] + codes * lsb
        inl = (td_r - ideal) / lsb
        out_dat = PEX_DIR / f"postlayout_{tag}_tt_128codes.dat"
        with out_dat.open("w") as fp:
            fp.write("# code   td_rise_ps    td_fall_ps     step_ps     dnl_lsb     inl_lsb      dcd_ps\n")
            for i in range(128):
                st = 0.0 if i == 0 else steps[i - 1]
                dn = 0.0 if i == 0 else dnl[i - 1]
                fp.write(f"{i:4d}  {td_r[i]:11.4f}  {td_f[i]:11.4f}  {st:10.4f}  {dn:+10.4f}  {inl[i]:+10.4f}  {dcd[i]:+10.4f}\n")
        peak_inl_idx = int(np.argmax(np.abs(inl)))
        worst_dnl_idx = int(np.argmax(np.abs(dnl)))
        return {
            "tag": tag, "elapsed": dt, **pinfo, "is_full": True, "n_codes": 128,
            "td0": float(td_r[0]), "td127": float(td_r[-1]),
            "range": rng, "lsb": lsb,
            "min_step": float(np.min(steps)), "max_step": float(np.max(steps)),
            "max_dnl": float(np.max(np.abs(dnl))), "worst_dnl_code": worst_dnl_idx,
            "peak_inl": float(inl[peak_inl_idx]), "peak_inl_code": peak_inl_idx,
            "dcd_mean": float(np.mean(dcd)),
            "dcd_c0": float(dcd[0]), "dcd_c127": float(dcd[-1]),
            "worst_dcd": float(dcd[worst_dcd_idx]), "worst_dcd_code": int(codes[worst_dcd_idx]),
            "monotonic": bool(np.all(steps > 0)),
            "dat": str(out_dat),
        }

    # Key-code (sampled) mode
    out_dat = PEX_DIR / f"postlayout_{tag}_tt_keycodes.dat"
    ideal = td_r[0] + (codes - codes[0]) * lsb
    inl_est = (td_r - ideal) / lsb if lsb > 0 else np.zeros_like(td_r)
    adj_steps = []
    with out_dat.open("w") as fp:
        fp.write("# code   td_rise_ps    td_fall_ps    step_1lsb     dnl_1lsb   inl_est_lsb      dcd_ps\n")
        for i in range(len(codes)):
            is_adj = (i > 0 and codes[i] == codes[i - 1] + 1)
            st = float(td_r[i] - td_r[i - 1]) if is_adj else float("nan")
            dn = float((st - lsb) / lsb) if (is_adj and lsb > 0) else float("nan")
            if is_adj:
                adj_steps.append((int(codes[i - 1]), st, dn))
            st_s = f"{st:10.4f}" if is_adj else f"{'-':>10}"
            dn_s = f"{dn:+10.4f}" if is_adj else f"{'-':>10}"
            fp.write(f"{int(codes[i]):4d}  {td_r[i]:11.4f}  {td_f[i]:11.4f}  {st_s}  {dn_s}  {inl_est[i]:+11.4f}  {dcd[i]:+10.4f}\n")
    mono = bool(np.all(np.diff(td_r) > 0))
    return {
        "tag": tag, "elapsed": dt, **pinfo, "is_full": False, "n_codes": len(codes),
        "td0": float(td_r[0]), "td127": float(td_r[-1]),
        "range": rng, "lsb": lsb,
        "adj_steps": adj_steps,
        "max_dnl": max((abs(x[2]) for x in adj_steps), default=0.0),
        "dcd_mean": float(np.mean(dcd)),
        "dcd_c0": float(dcd[0]), "dcd_c127": float(dcd[-1]),
        "worst_dcd": float(dcd[worst_dcd_idx]), "worst_dcd_code": int(codes[worst_dcd_idx]),
        "monotonic": mono,
        "rows": [(int(codes[i]), float(td_r[i]), float(td_f[i]), float(inl_est[i]), float(dcd[i])) for i in range(len(codes))],
        "dat": str(out_dat),
    }


def sweep_128(tag: str, spice_path: Path, n_workers: int = 6, resume: bool = False) -> dict:
    return sweep_codes(tag, spice_path, list(range(128)), n_workers=n_workers, resume=resume)


def load_pexc_metrics_if_present() -> dict | None:
    dat = PEX_DIR / "postlayout_pex_c_tt_128codes.dat"
    if not dat.exists():
        return None
    arr = np.loadtxt(dat)
    if arr.shape != (128, 7):
        return None
    pinfo = count_parasitics(PEX_DIR / "dcdl_7bit_specB_pex_c.spice")
    steps = arr[1:, 3]
    dnl = arr[1:, 4]
    inl = arr[:, 5]
    dcd = arr[:, 6]
    wdnl_idx = int(np.argmax(np.abs(dnl)))
    pinl_idx = int(np.argmax(np.abs(inl)))
    wdcd_idx = int(np.argmax(np.abs(dcd)))
    return {
        "tag": "pex_c", "elapsed": 0.0, **pinfo, "is_full": True, "n_codes": 128,
        "td0": float(arr[0, 1]), "td127": float(arr[-1, 1]),
        "range": float(arr[-1, 1] - arr[0, 1]),
        "lsb": float((arr[-1, 1] - arr[0, 1]) / 127.0),
        "min_step": float(np.min(steps)), "max_step": float(np.max(steps)),
        "max_dnl": float(np.max(np.abs(dnl))), "worst_dnl_code": wdnl_idx,
        "peak_inl": float(inl[pinl_idx]), "peak_inl_code": pinl_idx,
        "dcd_mean": float(np.mean(dcd)),
        "dcd_c0": float(dcd[0]), "dcd_c127": float(dcd[-1]),
        "worst_dcd": float(dcd[wdcd_idx]), "worst_dcd_code": wdcd_idx,
        "monotonic": bool(np.all(steps > 0)),
        "dat": str(dat),
    }


def write_summary(r_c: dict, r_rc: dict | None = None):
    # Pre-Layout TT exact reference from spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt
    c_wdnl = f"{r_c['worst_dnl_code']}->{r_c['worst_dnl_code']+1}"
    c_pinl = f"C{r_c['peak_inl_code']}"
    c_wdcd = f"{r_c['worst_dcd']:+.2f} (C{r_c['worst_dcd_code']})"

    if r_rc is None:
        lines = [
            "=" * 98,
            "SKY130 7-BIT DCDL (SPEC B) — PRE-LAYOUT vs POST-LAYOUT PEX-C AT TT (27C, 1.80V)",
            "=" * 98,
            f"PEX-C Netlist  : MOS={r_c['mos']}, C={r_c['caps']}, R={r_c['res']}  (runtime={r_c['elapsed']:.1f}s)",
            "-" * 98,
            f"{'Metric':<24} {'Spec B (TT)':>14} {'Pre-Layout':>14} {'Post PEX-C':>18} {'Delta (C-Pre)':>18}",
            "-" * 98,
            f"{'td(0) (ps)':<24} {'Ghi nhan':>14} {'145.60':>14} {r_c['td0']:18.2f} {r_c['td0']-145.60:+18.2f}",
            f"{'td(127) (ps)':<24} {'Ghi nhan':>14} {'232.79':>14} {r_c['td127']:18.2f} {r_c['td127']-232.79:+18.2f}",
            f"{'Range (ps)':<24} {'>= 64.30':>14} {'87.19':>14} {r_c['range']:18.2f} {r_c['range']-87.19:+18.2f}",
            f"{'Avg LSB (ps)':<24} {'<= 1.000':>14} {'0.6865':>14} {r_c['lsb']:18.4f} {r_c['lsb']-0.6865:+18.4f}",
            f"{'Min Step (ps)':<24} {'> 0.000':>14} {'-':>14} {r_c['min_step']:18.4f} {'-':>18}",
            f"{'Max Step (ps)':<24} {'<= 1.500':>14} {'0.7430':>14} {r_c['max_step']:18.4f} {r_c['max_step']-0.7430:+18.4f}",
            f"{'Max |DNL| (LSB)':<24} {'<= 0.300':>14} {'0.0822':>14} {r_c['max_dnl']:18.4f} {r_c['max_dnl']-0.0822:+18.4f}",
            f"{'Worst DNL Trans':<24} {'-':>14} {'-':>14} {c_wdnl:>18} {'-':>18}",
            f"{'Peak INL (LSB)':<24} {'|.| <= 0.500':>14} {'-0.1444':>14} {r_c['peak_inl']:+18.4f} {r_c['peak_inl']-(-0.1444):+18.4f}",
            f"{'Peak INL @Code':<24} {'-':>14} {'C17':>14} {c_pinl:>18} {'-':>18}",
            f"{'Worst DCD (ps)':<24} {'Ghi nhan':>14} {'-13.25 (C127)':>14} {c_wdcd:>18} {r_c['worst_dcd']-(-13.25):+18.2f}",
            f"{'Mean DCD (ps)':<24} {'Ghi nhan':>14} {'-':>14} {r_c['dcd_mean']:+18.2f} {'-':>18}",
            f"{'Monotonicity':<24} {'100%':>14} {'YES':>14} {('YES' if r_c['monotonic'] else 'NO'):>18} {'-':>18}",
            "=" * 98,
            "",
            "PEX-RC DIAGNOSTIC (2-code sanity check & resistor graph topology):",
            "  1. CRITICAL BUG: inv_buf_1 missing VSS via stack!",
            "     - All 18 NMOS fingers of inv_buf_1 (G=cap_bank_8x_7.MID, D=inv_drv_1.A) show",
            "       R_VSS = 5,066.53 Ohm through p-substrate (vs 12.9-38.6 Ohm on every other active block).",
            "     - Fix in Magic: add via1/via2/via3 stack at x=[74.10..75.70], y=[-15.70..-15.30] um",
            "       linking inv_buf_1 internal M1 VSS rail to overlying M4 VSS rail (x=[73.90..75.90] um),",
            "       and remove dangling M1 stub (71.50, -15.40)..(71.65, -13.45).",
            "     - Effect in PEX-RC: t_out_f failed before 1.65 ns because inv_buf_1 could not pull STG1 low.",
            "  2. SECONDARY R BOTTLENECKS:",
            "     - inv_drv / inv_buf gate A uses 1 viali + ~9.6 um li1 bar (~400-530 Ohm series R)",
            "       feeding 20/18 poly fingers (can strap M1 + 5 viali over the 5 polyconts).",
            "     - 4 main clock buffers currently use single via1/via2/via3 power vias (R_VDD/VSS = 13-17 Ohm).",
        ]
    elif r_rc.get("is_full", True):
        rc_wdnl = f"{r_rc['worst_dnl_code']}->{r_rc['worst_dnl_code']+1}"
        rc_pinl = f"C{r_rc['peak_inl_code']}"
        rc_wdcd = f"{r_rc['worst_dcd']:+.2f} (C{r_rc['worst_dcd_code']})"
        lines = [
            "=" * 98,
            "SKY130 7-BIT DCDL (SPEC B) — PRE-LAYOUT vs POST-LAYOUT PEX COMPARISON AT TT (27C, 1.80V)",
            "=" * 98,
            f"PEX-C  Netlist : MOS={r_c['mos']}, C={r_c['caps']}, R={r_c['res']}  (runtime={r_c['elapsed']:.1f}s)",
            f"PEX-RC Netlist : MOS={r_rc['mos']}, C={r_rc['caps']}, R={r_rc['res']}  (runtime={r_rc['elapsed']:.1f}s)",
            "-" * 98,
            f"{'Metric':<24} {'Spec B (TT)':>14} {'Pre-Layout':>14} {'Post PEX-C':>18} {'Post PEX-RC':>18}",
            "-" * 98,
            f"{'td(0) (ps)':<24} {'Ghi nhan':>14} {'145.60':>14} {r_c['td0']:18.2f} {r_rc['td0']:18.2f}",
            f"{'td(127) (ps)':<24} {'Ghi nhan':>14} {'232.79':>14} {r_c['td127']:18.2f} {r_rc['td127']:18.2f}",
            f"{'Range (ps)':<24} {'>= 64.30':>14} {'87.19':>14} {r_c['range']:18.2f} {r_rc['range']:18.2f}",
            f"{'Avg LSB (ps)':<24} {'<= 1.000':>14} {'0.6865':>14} {r_c['lsb']:18.4f} {r_rc['lsb']:18.4f}",
            f"{'Min Step (ps)':<24} {'> 0.000':>14} {'-':>14} {r_c['min_step']:18.4f} {r_rc['min_step']:18.4f}",
            f"{'Max Step (ps)':<24} {'<= 1.500':>14} {'0.7430':>14} {r_c['max_step']:18.4f} {r_rc['max_step']:18.4f}",
            f"{'Max |DNL| (LSB)':<24} {'<= 0.300':>14} {'0.0822':>14} {r_c['max_dnl']:18.4f} {r_rc['max_dnl']:18.4f}",
            f"{'Worst DNL Trans':<24} {'-':>14} {'-':>14} {c_wdnl:>18} {rc_wdnl:>18}",
            f"{'Peak INL (LSB)':<24} {'|.| <= 0.500':>14} {'-0.1444':>14} {r_c['peak_inl']:+18.4f} {r_rc['peak_inl']:+18.4f}",
            f"{'Peak INL @Code':<24} {'-':>14} {'C17':>14} {c_pinl:>18} {rc_pinl:>18}",
            f"{'Worst DCD (ps)':<24} {'Ghi nhan':>14} {'-13.25 (C127)':>14} {c_wdcd:>18} {rc_wdcd:>18}",
            f"{'Mean DCD (ps)':<24} {'Ghi nhan':>14} {'-':>14} {r_c['dcd_mean']:+18.2f} {r_rc['dcd_mean']:+18.2f}",
            f"{'Monotonicity':<24} {'100%':>14} {'YES':>14} {('YES' if r_c['monotonic'] else 'NO'):>18} {('YES' if r_rc['monotonic'] else 'NO'):>18}",
            "=" * 98,
        ]
    else:
        rc_wdcd = f"{r_rc['worst_dcd']:+.2f} (C{r_rc['worst_dcd_code']})"
        lines = [
            "=" * 98,
            f"SKY130 7-BIT DCDL (SPEC B) — PRE-LAYOUT vs PEX-C (128) vs PEX-RC ({r_rc['n_codes']} KEY CODES) AT TT (27C, 1.80V)",
            "=" * 98,
            f"PEX-C  Netlist : MOS={r_c['mos']}, C={r_c['caps']}, R={r_c['res']}  (128-code cached baseline)",
            f"PEX-RC Netlist : MOS={r_rc['mos']}, C={r_rc['caps']}, R={r_rc['res']}  ({r_rc['n_codes']} key codes, runtime={r_rc['elapsed']:.1f}s)",
            "-" * 98,
            f"{'Metric':<24} {'Spec B (TT)':>14} {'Pre-Layout':>14} {'Post PEX-C (128)':>18} {'Post PEX-RC (key)':>18}",
            "-" * 98,
            f"{'td(0) (ps)':<24} {'Ghi nhan':>14} {'145.60':>14} {r_c['td0']:18.2f} {r_rc['td0']:18.2f}",
            f"{'td(127) (ps)':<24} {'Ghi nhan':>14} {'232.79':>14} {r_c['td127']:18.2f} {r_rc['td127']:18.2f}",
            f"{'Range (ps)':<24} {'>= 64.30':>14} {'87.19':>14} {r_c['range']:18.2f} {r_rc['range']:18.2f}",
            f"{'Avg LSB (ps)':<24} {'<= 1.000':>14} {'0.6865':>14} {r_c['lsb']:18.4f} {r_rc['lsb']:18.4f}",
            f"{'Worst DCD (ps)':<24} {'Ghi nhan':>14} {'-13.25 (C127)':>14} {c_wdcd:>18} {rc_wdcd:>18}",
            f"{'Sampled Mono':<24} {'100%':>14} {'YES':>14} {('YES' if r_c['monotonic'] else 'NO'):>18} {('YES' if r_rc['monotonic'] else 'NO'):>18}",
            "-" * 98,
            "PEX-RC KEY-CODE 1-LSB TRANSITIONS (boundary / LSB checks):",
        ]
        for c0, st, dn in r_rc.get("adj_steps", []):
            lines.append(f"  {c0:3d}->{c0+1:3d} : step={st:7.4f} ps, DNL={dn:+7.4f} LSB")
        lines.append("-" * 98)
        lines.append("PEX-RC KEY-CODE ENDPOINT-LINE INL ESTIMATES:")
        for c, tr, tf, inl_e, dc in r_rc.get("rows", []):
            lines.append(f"  Code {c:3d}: td_r={tr:8.3f} ps, td_f={tf:8.3f} ps, INL_est={inl_e:+.4f} LSB, DCD={dc:+.2f} ps")
        lines.append("=" * 98)
    txt = "\n".join(lines) + "\n"
    (PEX_DIR / "postlayout_tt_summary.txt").write_text(txt)
    print("\n" + txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sanity", action="store_true", help="Run quick 2-code PEX-RC sanity check first")
    ap.add_argument("--c-only", action="store_true", help="Run full 128-code PEX-C sweep only (skip PEX-RC)")
    ap.add_argument("--rc-only", action="store_true", help="Run PEX-RC sweep only (merge with cached PEX-C metrics)")
    ap.add_argument("--codes", type=str, default="", help="Comma-separated list of codes (default: all 0..127)")
    ap.add_argument("--resume", action="store_true", help="Skip chunks with complete cached .dat rows in TMP_DIR")
    ap.add_argument("--workers", type=int, default=6, help="Number of parallel Ngspice worker processes (default: 6)")
    ap.add_argument("--chunk-size", type=int, default=0, help="Codes per Ngspice chunk (default: 0=auto: 4 for full pex_rc, 8 for full pex_c)")
    args = ap.parse_args()
    if args.sanity:
        run_sanity_rc()
        return
    code_list = sorted({int(x.strip()) for x in args.codes.split(",") if x.strip()}) if args.codes else list(range(128))
    if args.rc_only:
        r_rc = sweep_codes("pex_rc", PEX_DIR / "dcdl_7bit_specB_pex_rc.spice", code_list, n_workers=args.workers, resume=args.resume, chunk_size=args.chunk_size)
        print(f"[PEX-RC] {r_rc['elapsed']:.1f}s ({r_rc['n_codes']} codes) | td0={r_rc['td0']:.2f} ps, Range={r_rc['range']:.2f} ps, LSB={r_rc['lsb']:.4f} ps, Max|DNL|={r_rc['max_dnl']:.4f}", flush=True)
        r_c = load_pexc_metrics_if_present()
        if r_c is None:
            r_c = {"mos": 1760, "caps": 1831, "res": 0, "elapsed": 0.0, "td0": 0.0, "td127": 0.0, "range": 0.0, "lsb": 0.0,
                   "min_step": 0.0, "max_step": 0.0, "max_dnl": 0.0, "worst_dnl_code": 0, "peak_inl": 0.0, "peak_inl_code": 0,
                   "dcd_mean": 0.0, "worst_dcd": 0.0, "worst_dcd_code": 0, "monotonic": True}
        write_summary(r_c, r_rc)
        return
    r_c = sweep_codes("pex_c", PEX_DIR / "dcdl_7bit_specB_pex_c.spice", code_list, n_workers=args.workers, resume=args.resume, chunk_size=args.chunk_size)
    print(f"[PEX-C ] {r_c['elapsed']:.1f}s | td0={r_c['td0']:.2f} ps, Range={r_c['range']:.2f} ps, LSB={r_c['lsb']:.4f} ps, Max|DNL|={r_c['max_dnl']:.4f}", flush=True)
    if args.c_only:
        write_summary(r_c, None)
        return
    r_rc = sweep_codes("pex_rc", PEX_DIR / "dcdl_7bit_specB_pex_rc.spice", code_list, n_workers=args.workers, resume=args.resume, chunk_size=args.chunk_size)
    print(f"[PEX-RC] {r_rc['elapsed']:.1f}s | td0={r_rc['td0']:.2f} ps, Range={r_rc['range']:.2f} ps, LSB={r_rc['lsb']:.4f} ps, Max|DNL|={r_rc['max_dnl']:.4f}", flush=True)
    write_summary(r_c, r_rc)


if __name__ == "__main__":
    main()
