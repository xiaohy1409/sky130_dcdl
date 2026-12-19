#!/usr/bin/env python3
"""
Run the 4 additional cross-corner PVT sweeps (128 codes each) on the finalized
Xschem netlist (`tb_dcdl_7bit_specB.spice`) in parallel (max_workers=4, num_threads=1),
align all .dat files, and run `analyze_128codes.py` across all 9 corners sorted
logically from Fastest (FF) -> Nominal (TT) -> Slowest (SS).
"""
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run_schematic_pvt import align_dat_file, make_corner_spice, run_one, BASE_SPICE, PVT_SPICE_DIR, PVT_RES_DIR, VENV_PY, ANALYZER, MAX_WORKERS


def make_named_corner_spice(base_text: str, tag: str, corner: str, temp: float, vdd: float) -> tuple[Path, Path]:
    sp_out = PVT_SPICE_DIR / f"tb_dcdl_7bit_{tag}.spice"
    dat_out = PVT_RES_DIR / f"dcdl_7bit_128codes_{tag}.dat"
    vth = vdd / 2.0

    txt = base_text
    txt = txt.replace("VIN IN_RAW 0 PULSE(0 1.8 0.25n 40p 40p 0.6n 1.6n)",
                      f"VIN IN_RAW 0 PULSE(0 {vdd} 0.25n 40p 40p 0.6n 1.6n)")
    txt = txt.replace("VDD VDD 0 1.8", f"VDD VDD 0 {vdd}")
    txt = txt.replace("sky130.lib.spice tt", f"sky130.lib.spice {corner}")
    txt = txt.replace(".temp 27", f".temp {temp}\n.option num_threads=1")
    txt = txt.replace(".control", ".control\nset num_threads=1")
    if corner in ("ss", "fs", "sf") and vdd < 1.7:
        txt = txt.replace(".tran 1p 1.45n 0 3p", ".tran 1p 1.75n 0 3p")
    txt = txt.replace(
        "setcs datfile = ../results/dcdl_7bit_128codes_tt.dat",
        f"setcs datfile = {dat_out}",
    )
    old_raw_block = """       * Save v(IN) once (code 0) + unique vout_<code> for all 128 codes into .raw for GAW
       let vout_$&code = v(OUT)
       if $first = 1
         write $rawfile v(IN) vout_$&code
         set appendwrite
         set first = 0
       else
         write $rawfile vout_$&code
       end"""
    txt = txt.replace(old_raw_block, "       * (raw skipped for PVT cross-corner sweep)")
    for b in range(7):
        txt = txt.replace(f"let va{b} = 1.8 * $b{b}", f"let va{b} = {vdd} * $b{b}")
    txt = txt.replace("VAL=0.9", f"VAL={vth:.4g}")

    sp_out.write_text(txt)
    return sp_out, dat_out


def main():
    PVT_SPICE_DIR.mkdir(parents=True, exist_ok=True)
    PVT_RES_DIR.mkdir(parents=True, exist_ok=True)
    base_text = BASE_SPICE.read_text()

    cross_corners = [
        ("ff_125c_1p98v", "ff", 125.0, 1.98),  # Fast process, hot, high VDD
        ("sf_m40c_1p98v", "sf", -40.0, 1.98),  # Skewed SF, cold, high VDD
        ("fs_125c_1p62v", "fs", 125.0, 1.62),  # Skewed FS, hot, low VDD
        ("ss_m40c_1p62v", "ss", -40.0, 1.62),  # Slow process, cold (temp inversion check), low VDD
    ]

    jobs = []
    for tag, corner, temp, vdd in cross_corners:
        sp, dat = make_named_corner_spice(base_text, tag, corner, temp, vdd)
        jobs.append((tag, sp, dat))

    print(f"Running 4 cross-corner PVT sweeps (128 codes each) in parallel (max_workers={MAX_WORKERS})...")
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [(tag, dat, ex.submit(run_one, tag, sp)) for tag, sp, dat in jobs]
        for tag, dat, fut in futs:
            name, dt, rc = fut.result()
            if rc == 0 and dat.exists():
                align_dat_file(dat)
            print(f"Finished {name} (128 codes) in {dt:.1f}s (rc={rc})")

    py_bin = str(VENV_PY) if VENV_PY.exists() else "python3"
    print("\nRunning analyzer across all 9 PVT corners (sorted Fastest -> Nominal -> Slowest)...")
    subprocess.run([py_bin, str(ANALYZER), str(PVT_RES_DIR)], check=True)


if __name__ == "__main__":
    main()
