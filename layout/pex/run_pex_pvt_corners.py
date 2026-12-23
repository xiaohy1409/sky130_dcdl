#!/usr/bin/env python3
"""Run Post-Layout PEX-RC (minresist 1000) key-code verification across 5 key PVT corners.

Corners:
  1. SS_125C_1p62V  (slowest / worst-case step & range margin)
  2. FF_m40C_1p98V  (fastest / smallest range margin)
  3. FF_125C_1p62V  (cross-corner: Pre-Layout max |DNL| & positive Peak INL)
  4. SF_125C_1p98V  (cross-corner: Pre-Layout worst negative Peak INL)
  5. FS_125C_1p62V  (cross-corner: FS family worst positive Peak INL & slow-PMOS/fast-NMOS)

Key codes per corner (10 codes -> exact boundaries 7->8, 63->64, 119->120 + INL probes):
  [0, 7, 8, 41, 63, 64, 70, 119, 120, 127]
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
NETLIST = PEX_DIR / "dcdl_7bit_specB_pex_rc_mr1000.spice"
TT_GOLDEN_DAT = PEX_DIR / "postlayout_pex_rc_tt_128codes.dat"
TMP_DIR = Path("/tmp/pex_pvt_run")

PDK_LIB = _find_pdk_lib()

KEY_CODES = [0, 7, 8, 41, 63, 64, 70, 119, 120, 127]

# (name, proc, temp_c, vdd_v)
CORNERS = [
    ("SS_125C_1p62V", "ss", 125, 1.62),
    ("FF_m40C_1p98V", "ff", -40, 1.98),
    ("FF_125C_1p62V", "ff", 125, 1.62),
    ("SF_125C_1p98V", "sf", 125, 1.98),
    ("FS_125C_1p62V", "fs", 125, 1.62),
]

# Pre-Layout exact TT/PVT reference from spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt
PRE_REF = {
    "TT_27C_1p80V":  {"td0": 145.60, "td127": 232.79, "range": 87.19,  "lsb": 0.6865, "max_step": 0.7430, "max_dnl": 0.0822, "peak_inl": -0.1444, "inl_code": "C17", "dcd": -13.25},
    "SS_125C_1p62V": {"td0": 210.36, "td127": 337.06, "range": 126.70, "lsb": 0.9976, "max_step": 1.0810, "max_dnl": 0.0836, "peak_inl": +0.2659, "inl_code": "C78", "dcd": -28.67},
    "FF_m40C_1p98V": {"td0": 106.32, "td127": 169.68, "range": 63.36,  "lsb": 0.4989, "max_step": 0.5480, "max_dnl": 0.0984, "peak_inl": -0.3535, "inl_code": "C33", "dcd": -4.52},
    "FF_125C_1p62V": {"td0": 153.12, "td127": 242.61, "range": 89.49,  "lsb": 0.7047, "max_step": 0.7860, "max_dnl": 0.1154, "peak_inl": +0.4674, "inl_code": "C76", "dcd": +1.00},
    "SF_125C_1p98V": {"td0": 134.67, "td127": 222.51, "range": 87.84,  "lsb": 0.6917, "max_step": 0.7280, "max_dnl": 0.0762, "peak_inl": -0.4689, "inl_code": "C33", "dcd": -19.57},
    "FS_125C_1p62V": {"td0": 180.66, "td127": 288.98, "range": 108.32, "lsb": 0.8529, "max_step": 0.9420, "max_dnl": 0.1044, "peak_inl": +0.4052, "inl_code": "C76", "dcd": -15.50},
}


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


def get_subckt_header(spice_path: Path) -> tuple[str, list[str]]:
    txt = spice_path.read_text()
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M)
    assert m, f"Missing .subckt header in {spice_path}"
    return m.group(1), m.group(2).split()


def _parse_rows(dat_file: Path) -> list[tuple[int, float, float]]:
    rows = []
    for ln in dat_file.read_text().splitlines():
        p = ln.split()
        if len(p) == 3:
            rows.append((int(p[0]), float(p[1]), float(p[2])))
    return rows


def run_chunk(args):
    cname, proc, temp_c, vdd, subname, pins, codes, resume = args
    dat_file = TMP_DIR / f"{cname}_c{codes[0]}_{codes[-1]}.dat"
    sp_file = TMP_DIR / f"{cname}_c{codes[0]}_{codes[-1]}.spice"

    if resume and dat_file.exists():
        cached = _parse_rows(dat_file)
        if len(cached) == len(codes) and {r[0] for r in cached} == set(codes):
            print(f"[cache] {cname:13s} {codes}", flush=True)
            return cname, cached

    vmid = vdd / 2.0
    t_ch = time.time()
    loop_lines = []
    for c in codes:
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

    sp_txt = f"""* Post-Layout PEX-RC (minresist 1000) PVT chunk: {cname} codes={codes}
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
    last_err = None
    for attempt in range(2):
        if dat_file.exists():
            dat_file.unlink()
        r = subprocess.run(["ngspice", "-b", str(sp_file)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)
        if r.returncode == 0 and dat_file.exists():
            rows = _parse_rows(dat_file)
            if len(rows) == len(codes):
                print(f"[done ] {cname:13s} {codes} in {time.time()-t_ch:.1f}s", flush=True)
                return cname, rows
            last_err = RuntimeError(f"Expected {len(codes)} rows for {cname} {codes}, got {len(rows)}\nSTDOUT:\n{r.stdout[-500:]}")
        else:
            last_err = RuntimeError(f"Ngspice failed (rc={r.returncode}) for {cname} {codes}:\nSTDOUT:\n{r.stdout[-500:]}\nSTDERR:\n{r.stderr[-400:]}")
        if attempt == 0:
            print(f"[retry] {cname:13s} {codes}: {str(last_err).splitlines()[0]}", flush=True)
            time.sleep(2.0)
    raise last_err


def load_tt_golden() -> dict:
    arr = np.loadtxt(TT_GOLDEN_DAT)
    steps = arr[1:, 3]
    dnl = arr[1:, 4]
    inl = arr[:, 5]
    dcd = arr[:, 6]
    wdnl_i = int(np.argmax(np.abs(dnl)))
    pinl_i = int(np.argmax(np.abs(inl)))
    wdcd_i = int(np.argmax(np.abs(dcd)))
    return {
        "name": "TT_27C_1p80V*",
        "pre_key": "TT_27C_1p80V",
        "td0": float(arr[0, 1]), "td127": float(arr[-1, 1]),
        "range": float(arr[-1, 1] - arr[0, 1]),
        "lsb": float((arr[-1, 1] - arr[0, 1]) / 127.0),
        "max_step": float(np.max(steps)),
        "max_dnl": float(np.max(np.abs(dnl))),
        "max_dnl_str": f"{np.max(np.abs(dnl)):.4f} ({wdnl_i}->{wdnl_i+1})",
        "peak_inl": float(inl[pinl_i]),
        "inl_code": f"C{pinl_i}",
        "worst_dcd": float(dcd[wdcd_i]),
        "dcd_code": f"C{wdcd_i}",
        "mono": bool(np.all(steps > 0)),
        "bnds": {c: (float(arr[c + 1, 3]), float(arr[c + 1, 4])) for c in (7, 63, 119)},
    }


def _load_existing_corner_dat(dat_path: Path) -> list[tuple[int, float, float]]:
    rows = []
    for ln in dat_path.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        p = ln.split()
        if len(p) >= 3:
            rows.append((int(p[0]), float(p[1]), float(p[2])))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4, help="Parallel Ngspice workers (default: 4)")
    ap.add_argument("--resume", action="store_true", help="Reuse complete cached chunk .dat files in TMP_DIR")
    ap.add_argument("--reuse-existing", action="store_true", help="Reuse already completed corner .dat files in PEX_DIR")
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")

    subname, pins = get_subckt_header(NETLIST)
    by_corner = {c[0]: [] for c in CORNERS}
    jobs = []
    for cname, proc, temp_c, vdd in CORNERS:
        existing_dat = PEX_DIR / f"postlayout_pvt4_mr1000_{cname}.dat"
        if args.reuse_existing and existing_dat.is_file():
            cached = _load_existing_corner_dat(existing_dat)
            if [r[0] for r in sorted(cached, key=lambda r: r[0])] == KEY_CODES:
                print(f"[reuse] {cname:13s} from {existing_dat.name}", flush=True)
                by_corner[cname].extend(cached)
                continue
        for i in range(0, len(KEY_CODES), 2):
            ch = KEY_CODES[i:i + 2]
            jobs.append((cname, proc, temp_c, vdd, subname, pins, ch, args.resume))

    print(f"[start] PEX-RC mr1000 {len(CORNERS)}-corner PVT sweep: {len(jobs)} chunks to run, workers={args.workers}", flush=True)
    t0 = time.time()
    if jobs:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            for cname, rows in ex.map(run_chunk, jobs):
                by_corner[cname].extend(rows)

    summaries = [load_tt_golden()]
    for cname, proc, temp_c, vdd in CORNERS:
        rows = sorted(by_corner[cname], key=lambda r: r[0])
        assert [r[0] for r in rows] == KEY_CODES, f"Missing codes for {cname}: {rows}"
        codes = np.array([r[0] for r in rows])
        td_r = np.array([r[1] for r in rows])
        td_f = np.array([r[2] for r in rows])
        dcd = td_f - td_r
        rng = float(td_r[-1] - td_r[0])
        lsb = rng / 127.0
        ideal = td_r[0] + codes * lsb
        inl_est = (td_r - ideal) / lsb

        out_dat = PEX_DIR / f"postlayout_pvt4_mr1000_{cname}.dat"
        bnds = {}
        with out_dat.open("w") as fp:
            fp.write("# code   td_rise_ps    td_fall_ps    step_1lsb     dnl_1lsb   inl_est_lsb      dcd_ps\n")
            for i in range(len(codes)):
                is_adj = (i > 0 and codes[i] == codes[i - 1] + 1)
                st = float(td_r[i] - td_r[i - 1]) if is_adj else float("nan")
                dn = float((st - lsb) / lsb) if is_adj else float("nan")
                if is_adj:
                    bnds[int(codes[i - 1])] = (st, dn)
                st_s = f"{st:10.4f}" if is_adj else f"{'-':>10}"
                dn_s = f"{dn:+10.4f}" if is_adj else f"{'-':>10}"
                fp.write(f"{int(codes[i]):4d}  {td_r[i]:11.4f}  {td_f[i]:11.4f}  {st_s}  {dn_s}  {inl_est[i]:+11.4f}  {dcd[i]:+10.4f}\n")

        max_bnd_c = max(bnds, key=lambda c: bnds[c][0])
        max_dnl_c = max(bnds, key=lambda c: abs(bnds[c][1]))
        pinl_i = int(np.argmax(np.abs(inl_est)))
        wdcd_i = int(np.argmax(np.abs(dcd)))
        summaries.append({
            "name": cname,
            "pre_key": cname,
            "td0": float(td_r[0]), "td127": float(td_r[-1]),
            "range": rng, "lsb": lsb,
            "max_step": bnds[max_bnd_c][0],
            "max_dnl": abs(bnds[max_dnl_c][1]),
            "max_dnl_str": f"{abs(bnds[max_dnl_c][1]):.4f} ({max_dnl_c}->{max_dnl_c+1})",
            "peak_inl": float(inl_est[pinl_i]),
            "inl_code": f"C{int(codes[pinl_i])}",
            "worst_dcd": float(dcd[wdcd_i]),
            "dcd_code": f"C{int(codes[wdcd_i])}",
            "mono": bool(np.all(np.diff(td_r) > 0)),
            "bnds": bnds,
        })

    dt = time.time() - t0
    lines = [
        "=" * 124,
        f"SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT PEX-RC {len(CORNERS)}-CORNER PVT CHECK (minresist 1000 mOhm, 10 key codes)",
        f"Netlist: {NETLIST.name} (MOS=1760, C=219, R=11521) | Runtime: {dt:.1f}s | *TT is 128-code minresist 0 Golden Ref",
        "=" * 124,
        f"{'Corner':<15} {'td0(ps)':>8} {'td127':>8} {'Range':>8} {'AvgLSB':>8} {'MaxBndStp':>10} {'Max|DNL|':>18} {'PeakINL_est':>13} {'WorstDCD':>12} {'Mono':>6}",
        "-" * 124,
    ]
    for s in summaries:
        lines.append(
            f"{s['name']:<15} {s['td0']:8.2f} {s['td127']:8.2f} {s['range']:8.2f} {s['lsb']:8.4f} "
            f"{s['max_step']:10.4f} {s['max_dnl_str']:>18} {s['peak_inl']:+8.4f} ({s['inl_code']:<3}) "
            f"{s['worst_dcd']:+7.2f}({s['dcd_code']:<3}) {('YES' if s['mono'] else 'NO'):>6}"
        )
    lines.append("-" * 124)
    lines.append("PRE-LAYOUT COMPARISON (full 128 codes):")
    for s in summaries:
        p = PRE_REF[s["pre_key"]]
        lines.append(
            f"  {s['pre_key']:<13} Pre: td0={p['td0']:6.2f}, td127={p['td127']:6.2f}, Range={p['range']:6.2f} ps, LSB={p['lsb']:.4f}, "
            f"MaxStp={p['max_step']:.4f}, |DNL|={p['max_dnl']:.4f}, INL={p['peak_inl']:+.4f}({p['inl_code']}), DCD={p['dcd']:+.2f}"
        )
    lines.append("-" * 124)
    lines.append("MAJOR THERMOMETER BOUNDARIES (PEX-RC):")
    for s in summaries:
        b = s["bnds"]
        parts = [f"{c}->{c+1}: {b[c][0]:.4f}ps ({b[c][1]:+.4f}LSB)" for c in (7, 63, 119)]
        lines.append(f"  {s['name']:<15} | " + " | ".join(parts))
    lines.append("=" * 124)

    txt = "\n".join(lines) + "\n"
    out_sum = PEX_DIR / "postlayout_pvt4_mr1000_summary.txt"
    out_sum.write_text(txt)
    print("\n" + txt, flush=True)


if __name__ == "__main__":
    main()
