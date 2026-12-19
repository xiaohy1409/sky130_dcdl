# Pre-Layout Schematic & Simulation — 7-bit DCDL (Spec B)

Thư mục lưu sơ đồ nguyên lý (**Xschem**), netlist SPICE, script mô phỏng tự động (**17 góc PVT**, **Monte Carlo**, **Jitter & Energy**) và kết quả bản cuối của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**.

> **Xem tổng quan toàn đồ án (gồm cả Layout, PEX, GDSII):** [../README.md](../README.md) · [../layout/README.md](../layout/README.md)

---

## 1. Kết Quả Mô Phỏng Pre-Layout (17 góc PVT · 600 mẫu MC · Jitter)

| Thông số (Spec B) | Yêu cầu | Kết quả đo | Trạng thái |
| :--- | :---: | :---: | :-: |
| Độ phân giải | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| Max step (17 góc PVT) | `≤ 1.50 ps` | `1.0810 ps` (`SS 125°C, 1.62 V`) | **PASS** |
| LSB trung bình (`TT`) | `≤ 1.00 ps` | `0.6865 ps` (`0.4989 – 0.9976 ps` cả 17 PVT) | **PASS** |
| Max `\|DNL\|` (17 góc PVT) | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822 LSB`) | **PASS** |
| Max `\|INL\|` (17 góc PVT) | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB` (`[-0.469, +0.467]`) | **PASS** |
| Đơn điệu (17 PVT + MC `3σ`) | `100%` | `17/17 PVT` & `600/600 MC` | **PASS** |
| Range danh định (`TT`) / Worst (`FF -40°C`) | `≥ 64.3 / ≥ 45.0 ps` | `87.19 ps` / `63.36 ps` | **PASS** |
| Jitter (`TRNOISE` 500 chu kỳ @ C127) | `≤ 100 fs rms` | `46.38 fs` (`TT`) / `56.82 fs` (`SS 125°C`) | **PASS** |

- **17 góc PVT (đã gồm đủ 5 góc chuẩn):** [results/pvt_17/pvt17_fast_to_slow_summary.txt](results/pvt_17/pvt17_fast_to_slow_summary.txt) · [results/pvt_17/pvt17_fast_to_slow_trends.png](results/pvt_17/pvt17_fast_to_slow_trends.png) · [results/pvt_17/pvt17_curves_delay_dnl_inl.png](results/pvt_17/pvt17_curves_delay_dnl_inl.png)
- **Monte Carlo (`tt/ss/ff_mm`, 200 mẫu/góc):** [results/monte_carlo_summary.txt](results/monte_carlo_summary.txt) · [results/monte_carlo_histograms.png](results/monte_carlo_histograms.png)
- **Jitter & Energy (`@ Code 127`):** [results/jitter_energy_summary.txt](results/jitter_energy_summary.txt) · [results/jitter_noise_psd_and_hist.png](results/jitter_noise_psd_and_hist.png)
- **Báo cáo chi tiết:** [docs/PRE_LAYOUT_REPORT.md](docs/PRE_LAYOUT_REPORT.md) · [docs/DESIGN_FLOW_AND_PRINCIPLE.md](docs/DESIGN_FLOW_AND_PRINCIPLE.md)

---

## 2. Cấu Trúc Thư Mục

| Thư mục / File | Nội dung |
| :--- | :--- |
| `run.sh` | Runner nhanh: `pvt` (17 góc), `jitter`, `mc`, `analyze`, `all` |
| `xschem/` | Schematic `.sch`, symbol `.sym` và `xschemrc` tự dò PDK `sky130A` |
| `spice/` | Netlist SPICE & testbench (`tb_dcdl_7bit_specB.spice`, `tb_decoder_4to15.spice`, `tb_pmos_cv.spice`) |
| `scripts/` | Script Python: `run_pvt17.py`, `build_pvt17_report.py`, `run_jitter_energy.py`, `run_monte_carlo.py`, `analyze_128codes.py` |
| `results/` | Dữ liệu bản cuối: `pvt_17/`, Monte Carlo, Jitter/Energy, C-V/INL |
| `docs/` | `PRE_LAYOUT_REPORT.md`, `DESIGN_FLOW_AND_PRINCIPLE.md` |

---

## 3. Cách Chạy Nhanh

```bash
# Mở schematic trong Xschem
cd xschem && xschem tb_dcdl_7bit_specB.sch

# Chạy mô phỏng tự động
cd ..
./run.sh pvt         # Chạy đủ 17 góc PVT (128 mã/góc) và xuất bảng/biểu đồ
./run.sh jitter      # Đo .noise PSD + 500 chu kỳ TRNOISE + Energy
./run.sh mc          # Chạy 600 mẫu PVT + Monte Carlo Mismatch
./run.sh analyze     # Phân tích & căn lề file .dat trong results/pvt_17
```
