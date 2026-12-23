#!/usr/bin/env python3
"""
Full 128-code Post-Layout PEX-RC (minresist 1000) sweep at FF, 125C, 1.62 V.
Uses the EXACT same netlist (`dcdl_7bit_specB_pex_rc_mr1000.spice`), testbench,
PDK library (`combined/sky130.lib.spice`), and solver options (`method=gear
rshunt=1e12 reltol=1e-4`, `tran 1p 1.95n 0 3p`) as `run_pex_pvt_corners.py`.

Features:
  - 4 parallel workers (RAM-safe)
  - Saves every code incrementally to disk immediately after each `tran`
  - Resumable (`--resume`)
  - Reports Max |DNL|, Monotonicity, and BOTH End-Point INL and Best-Fit (OLS) INL.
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
OLD_10CODE_DAT = PEX_DIR / "postlayout_pvt4_mr1000_FF_125C_1p62V.dat"
TMP_DIR = Path("/tmp/pex_ff128_run")
PDK_LIB = _find_pdk_lib()

PROC = "ff"
TEMP_C = 125
VDD = 1.62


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


def _parse_rows(dat_file: Path) -> dict[int, tuple[float, float]]:
    rows = {}
    if not dat_file.is_file():
        return rows
    for ln in dat_file.read_text().splitlines():
        p = ln.split()
        if len(p) == 3:
            try:
                rows[int(p[0])] = (float(p[1]), float(p[2]))
            except ValueError:
                pass
    return rows


def run_chunk(args):
    chunk_id, codes, subname, pins, resume = args
    dat_file = TMP_DIR / f"ff125_chunk_{chunk_id:02d}.dat"
    sp_file = TMP_DIR / f"ff125_chunk_{chunk_id:02d}.spice"

    existing = _parse_rows(dat_file) if resume else {}
    todo = [c for c in codes if c not in existing]
    if not todo:
        print(f"[cache] chunk {chunk_id:02d} ({codes[0]:3d}..{codes[-1]:3d}) all {len(codes)} codes cached", flush=True)
        return existing

    if not resume and dat_file.exists():
        dat_file.unlink()

    vmid = VDD / 2.0
    t_ch = time.time()
    loop_lines = []
    for c in todo:
        bits = [(c >> b) & 1 for b in range(7)]
        alters = "\n".join(f"  alter @va{b}[dc] = {bits[b] * VDD:.6f}" for b in range(7))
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

    sp_txt = f"""* Post-Layout PEX-RC (minresist 1000) FF 125C 1.62V chunk {chunk_id}: codes {todo[0]}..{todo[-1]}
.lib "{PDK_LIB}" {PROC}
.temp {TEMP_C}
.option num_threads=1 method=gear rshunt=1e12 reltol=1e-4
.include "{NETLIST}"
{make_tb_devices(VDD)}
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
    r = subprocess.run(["ngspice", "-b", str(sp_file)], cwd=str(TMP_DIR), capture_output=True, text=True, env=env)
    rows = _parse_rows(dat_file)
    if r.returncode != 0 or any(c not in rows for c in codes):
        missing = [c for c in codes if c not in rows]
        raise RuntimeError(
            f"Chunk {chunk_id:02d} failed (rc={r.returncode}, missing={missing}):\n"
            f"STDOUT:\n{r.stdout[-400:]}\nSTDERR:\n{r.stderr[-400:]}"
        )
    dt = time.time() - t_ch
    print(f"[done ] chunk {chunk_id:02d} ({codes[0]:3d}..{codes[-1]:3d}, ran {len(todo)} codes) in {dt:5.1f}s ({dt/len(todo):4.1f}s/code)", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4, help="Parallel Ngspice workers (default: 4)")
    ap.add_argument("--chunk-size", type=int, default=8, help="Codes per Ngspice invocation (default: 8)")
    ap.add_argument("--resume", action="store_true", help="Resume from saved per-code chunk .dat files")
    args = ap.parse_args()

    TMP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SPICE_DIR / ".spiceinit", TMP_DIR / ".spiceinit")
    subname, pins = get_subckt_header(NETLIST)

    chunks = [list(range(i, min(128, i + args.chunk_size))) for i in range(0, 128, args.chunk_size)]
    jobs = [(idx, ch, subname, pins, args.resume) for idx, ch in enumerate(chunks)]

    print(
        f"[start] FF 125C 1.62V full 128-code sweep on {NETLIST.name} "
        f"({len(chunks)} chunks x {args.chunk_size} codes, workers={args.workers}, resume={args.resume})",
        flush=True,
    )
    t0 = time.time()
    all_rows = {}
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for res in ex.map(run_chunk, jobs):
            all_rows.update(res)

    assert len(all_rows) == 128, f"Expected 128 codes, got {len(all_rows)}"
    codes = np.arange(128, dtype=int)
    td_r = np.array([all_rows[c][0] for c in codes], dtype=float)
    td_f = np.array([all_rows[c][1] for c in codes], dtype=float)
    dcd = td_f - td_r

    # End-point metrics
    rng = float(td_r[-1] - td_r[0])
    lsb_ep = rng / 127.0
    steps = np.diff(td_r)
    dnl_ep = (steps - lsb_ep) / lsb_ep
    ideal_ep = td_r[0] + codes * lsb_ep
    inl_ep = (td_r - ideal_ep) / lsb_ep

    # Best-fit (OLS) metrics
    slope_bf, intercept_bf = np.polyfit(codes, td_r, 1)
    lsb_bf = float(slope_bf)
    ideal_bf = intercept_bf + codes * slope_bf
    inl_bf = (td_r - ideal_bf) / lsb_bf
    dnl_bf = (steps - lsb_bf) / lsb_bf

    # Save full 128-code .dat file
    out_dat = PEX_DIR / "postlayout_pex_rc_mr1000_ff_125c_1p62v_128codes.dat"
    with out_dat.open("w") as fp:
        fp.write("# code   td_rise_ps    td_fall_ps     step_ps    dnl_ep_lsb    inl_ep_lsb    inl_bf_lsb      dcd_ps\n")
        for c in range(128):
            st_s = f"{steps[c-1]:10.4f}" if c > 0 else f"{'-':>10}"
            dn_s = f"{dnl_ep[c-1]:+11.4f}" if c > 0 else f"{'-':>11}"
            fp.write(
                f"{c:4d}  {td_r[c]:11.4f}  {td_f[c]:11.4f}  {st_s}  {dn_s}  "
                f"{inl_ep[c]:+11.4f}  {inl_bf[c]:+11.4f}  {dcd[c]:+10.4f}\n"
            )

    # Cross-check against previous 10-code file
    max_diff_10 = 0.0
    if OLD_10CODE_DAT.is_file():
        for ln in OLD_10CODE_DAT.read_text().splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            p = ln.split()
            c_old, tr_old = int(p[0]), float(p[1])
            max_diff_10 = max(max_diff_10, abs(td_r[c_old] - tr_old))

    i_max_st = int(np.argmax(steps))
    i_min_st = int(np.argmin(steps))
    i_dnl_ep = int(np.argmax(np.abs(dnl_ep)))
    i_inl_ep = int(np.argmax(np.abs(inl_ep)))
    i_inl_ep_pos = int(np.argmax(inl_ep))
    i_inl_ep_neg = int(np.argmin(inl_ep))
    i_inl_bf = int(np.argmax(np.abs(inl_bf)))
    i_inl_bf_pos = int(np.argmax(inl_bf))
    i_inl_bf_neg = int(np.argmin(inl_bf))
    i_dcd = int(np.argmax(np.abs(dcd)))
    mono = bool(np.all(steps > 0))
    elapsed = time.time() - t0

    lines = [
        "=" * 112,
        "SKY130 7-BIT DCDL (SPEC B) — POST-LAYOUT PEX-RC (minresist 1000) FULL 128-CODE SWEEP: FF, 125C, 1.62 V",
        f"Netlist: {NETLIST.name} (MOS=1760, C=219, R=11521) | Runtime: {elapsed:.1f}s | 10-code match max |Δtd| = {max_diff_10:.5f} ps",
        "=" * 112,
        f"  td(0)                    : {td_r[0]:9.4f} ps   (fall: {td_f[0]:9.4f} ps)",
        f"  td(127)                  : {td_r[-1]:9.4f} ps   (fall: {td_f[-1]:9.4f} ps)",
        f"  Range (td127 - td0)      : {rng:9.4f} ps   (Spec worst >= 45.0 ps)",
        f"  Avg LSB (End-Point)      : {lsb_ep:9.4f} ps   | Best-Fit slope LSB : {lsb_bf:9.4f} ps (intercept {intercept_bf:.4f} ps)",
        f"  Min Step / Max Step      : {steps[i_min_st]:9.4f} ps ({i_min_st}->{i_min_st+1})  /  {steps[i_max_st]:9.4f} ps ({i_max_st}->{i_max_st+1})  (Spec <= 1.50 ps)",
        f"  Monotonicity             : {'YES (128/128)' if mono else 'NO'}",
        f"  Max |DNL| (End-Point)    : {abs(dnl_ep[i_dnl_ep]):9.4f} LSB  ({dnl_ep[i_dnl_ep]:+.4f} LSB @ {i_dnl_ep}->{i_dnl_ep+1})  (Spec <= 0.30 LSB)",
        f"  Max |DNL| (Best-Fit LSB) : {np.max(np.abs(dnl_bf)):9.4f} LSB",
        f"  End-Point INL            : Max |INL| = {abs(inl_ep[i_inl_ep]):.4f} LSB @ C{i_inl_ep}  "
        f"[min = {inl_ep[i_inl_ep_neg]:+.4f} @ C{i_inl_ep_neg}, max = {inl_ep[i_inl_ep_pos]:+.4f} @ C{i_inl_ep_pos}]",
        f"  Best-Fit  INL (OLS)      : Max |INL| = {abs(inl_bf[i_inl_bf]):.4f} LSB @ C{i_inl_bf}  "
        f"[min = {inl_bf[i_inl_bf_neg]:+.4f} @ C{i_inl_bf_neg}, max = {inl_bf[i_inl_bf_pos]:+.4f} @ C{i_inl_bf_pos}]",
        f"  Worst DCD (tf - tr)      : {dcd[i_dcd]:+9.4f} ps   @ C{i_dcd}",
        "-" * 112,
        "  MAJOR THERMOMETER BOUNDARIES:",
        f"    7->8    : step = {steps[7]:.4f} ps, DNL_ep = {dnl_ep[7]:+.4f} LSB",
        f"    63->64  : step = {steps[63]:.4f} ps, DNL_ep = {dnl_ep[63]:+.4f} LSB",
        f"    119->120: step = {steps[119]:.4f} ps, DNL_ep = {dnl_ep[119]:+.4f} LSB",
        "-" * 112,
        f"  COMPARISON AT C70 (old 10-code estimate): INL_ep(C70) = {inl_ep[70]:+.4f} LSB | INL_bf(C70) = {inl_bf[70]:+.4f} LSB",
        "  TOP 10 |INL_ep| CODES:",
    ]
    top_inl = sorted(range(128), key=lambda c: -abs(inl_ep[c]))[:10]
    lines.append("    " + ", ".join(f"C{c}:{inl_ep[c]:+.4f}" for c in top_inl))
    lines.append("  TOP 10 |DNL_ep| TRANSITIONS:")
    top_dnl = sorted(range(127), key=lambda c: -abs(dnl_ep[c]))[:10]
    lines.append("    " + ", ".join(f"{c}->{c+1}:{dnl_ep[c]:+.4f}" for c in top_dnl))
    lines.append("=" * 112)

    txt = "\n".join(lines) + "\n"
    out_sum = PEX_DIR / "postlayout_ff_125c_1p62v_128codes_summary.txt"
    out_sum.write_text(txt)
    print("\n" + txt, flush=True)


if __name__ == "__main__":
    main()
