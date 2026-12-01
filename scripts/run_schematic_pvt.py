#!/usr/bin/env python3
"""
Run full 128-code PVT sweep (SS, FF, SF, FS + copy existing TT) directly on the
current Xschem-exported schematic netlist (`spec_b_work/spice/tb_dcdl_7bit_specB.spice`)
WITHOUT modifying any schematic files.

- Caps parallel ngspice workers to 4 (safe for Ryzen 7 8745H).
- Saves separate .dat files into `spec_b_work/results/pvt_128/`.
- Automatically runs `analyze_128codes.py` with the user's engineering venv to generate
  3-subplot line dashboards (.png), summaries (.txt), metrics (.csv), and comparison_summary.csv.
"""

import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
BASE_SPICE = WORK / "spice" / "tb_dcdl_7bit_specB.spice"
PVT_SPICE_DIR = WORK / "spice" / "pvt_128"
PVT_RES_DIR = WORK / "results" / "pvt_128"
VENV_PY = Path(os.environ.get("PYTHON_BIN", "/home/xiaohi/.venvs/engineering/bin/python3"))
ANALYZER = WORK / "scripts" / "analyze_128codes.py"
MAX_WORKERS = 4


def make_corner_spice(base_text: str, corner: str, temp: float, vdd: float) -> tuple[Path, Path]:
    sp_out = PVT_SPICE_DIR / f"tb_dcdl_7bit_{corner}.spice"
    dat_out = PVT_RES_DIR / f"dcdl_7bit_128codes_{corner}.dat"
    vth = vdd / 2.0

    txt = base_text
    # Replace supply & pulse amplitude
    txt = txt.replace("VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
                      f"VIN IN_RAW 0 PULSE(0 {vdd} 0.25n 40p 40p 0.6n 1.6n)")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd}")
    # Replace PDK corner and temperature
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {corner}")
    txt = txt.replace(".temp 27", f".temp {temp}\n.option num_threads=1")
    txt = txt.replace(".control", ".control\nset num_threads=1")
    # Extend tran window slightly for SS (125C, 1.62V) so FALL=1 finishes comfortably
    if corner == "ss":
        txt = txt.replace(".tran 1p 1.45n 0 3p", ".tran 1p 1.75n 0 3p")
    # Replace datfile output path
    txt = txt.replace(
        "setcs datfile = ../results/dcdl_7bit_128codes_tt.dat",
        f"setcs datfile = {dat_out}",
    )
    # Remove rawfile writing for PVT corners (keep fast & compact)
    old_raw_block = """       * Save v(IN) once (code 0) + unique vout_<code> for all 128 codes into .raw for GAW
       let vout_$&code = v(OUT)
       if $first = 1
         write $rawfile v(IN) vout_$&code
         set appendwrite
         set first = 0
       else
         write $rawfile vout_$&code
       end"""
    txt = txt.replace(old_raw_block, "       * (raw skipped for PVT corner sweep)")

    # Replace control voltage scaling and 50% VDD measurement thresholds
    for b in range(7):
        txt = txt.replace(f"let va{b} = 1.8 * $b{b}", f"let va{b} = {vdd} * $b{b}")
    txt = txt.replace("VAL=0.9", f"VAL={vth:.4g}")

    sp_out.write_text(txt)
    return sp_out, dat_out


def run_one(corner: str, sp_path: Path) -> tuple[str, float, int]:
    t0 = time.time()
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "2"
    r = subprocess.run(["ngspice", "-b", str(sp_path)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env=env)
    dt = time.time() - t0
    if r.returncode != 0:
        print(f"[ERROR] {corner} failed ({r.returncode}): {r.stderr[:400]}")
    return corner, dt, r.returncode


def align_dat_file(dat_path: Path) -> None:
    """Reformat whitespace-delimited .dat file into cleanly aligned fixed-width columns."""
    lines = [ln.strip() for ln in dat_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(lines) < 2:
        return
    hdr = lines[0].split()
    rows = [ln.split() for ln in lines[1:]]
    # Column widths: integer cols narrow, float cols 12-char wide
    formatted_rows = []
    for r in rows:
        fr = []
        for idx, val in enumerate(r):
            if idx == 0:
                fr.append(f"{int(float(val)):4d}")
            elif idx <= 7 and len(r) >= 10:
                fr.append(f"{int(float(val)):2d}")
            else:
                try:
                    fr.append(f"{float(val):12.4f}")
                except ValueError:
                    fr.append(f"{val:>12s}")
        formatted_rows.append(fr)

    col_w = [max(len(hdr[i]), *(len(r[i]) for r in formatted_rows)) for i in range(len(hdr))]
    out_lines = ["  ".join(f"{hdr[i]:>{col_w[i]}s}" for i in range(len(hdr)))]
    for r in formatted_rows:
        out_lines.append("  ".join(f"{r[i]:>{col_w[i]}s}" for i in range(len(r))))
    dat_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def main():
    PVT_SPICE_DIR.mkdir(parents=True, exist_ok=True)
    PVT_RES_DIR.mkdir(parents=True, exist_ok=True)

    base_text = BASE_SPICE.read_text()

    corners = [
        ("tt",  27.0, 1.80),  # Nominal corner: TT, 27C, 1.80V
        ("ss", 125.0, 1.62),  # Slowest corner: SS, 125C, VDD -10%
        ("ff", -40.0, 1.98),  # Fastest corner: FF, -40C, VDD +10%
        ("sf",  27.0, 1.80),  # Skewed corner: SF, 27C, 1.80V
        ("fs",  27.0, 1.80),  # Skewed corner: FS, 27C, 1.80V
    ]

    jobs = []
    for c, temp, vdd in corners:
        sp, dat = make_corner_spice(base_text, c, temp, vdd)
        jobs.append((c, sp, dat))

    print(f"Running full 128-code PVT sweep for all 5 corners (TT, SS, FF, SF, FS) in parallel (max_workers={MAX_WORKERS})...")
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [(c, dat, ex.submit(run_one, c, sp)) for c, sp, dat in jobs]
        for c, dat, fut in futs:
            cname, dt, rc = fut.result()
            if rc == 0 and dat.exists():
                align_dat_file(dat)
            print(f"Finished {cname.upper()} (128 codes) in {dt:.1f}s (rc={rc})")

    # Keep root TT .dat in sync
    tt_pvt = PVT_RES_DIR / "dcdl_7bit_128codes_tt.dat"
    tt_root = WORK / "results" / "dcdl_7bit_128codes_tt.dat"
    if tt_pvt.exists():
        shutil.copy2(tt_pvt, tt_root)

    # Run Python analyzer across all 5 corners (TT, SS, FF, SF, FS)
    py_bin = str(VENV_PY) if VENV_PY.exists() else "python3"
    print("\nRunning multi-corner Python analyzer on all 5 PVT corners...")
    subprocess.run([py_bin, str(ANALYZER), str(PVT_RES_DIR)], check=True)


if __name__ == "__main__":
    main()
