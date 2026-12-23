# Pre-Layout Schematic & Simulation — 7-bit DCDL (Spec B)

Thư mục lưu sơ đồ nguyên lý (**Xschem**), netlist SPICE, script mô phỏng (**17 góc PVT**, **Monte Carlo**, **Jitter & Energy**) và kết quả Pre-Layout của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**.

> **Xem tổng quan toàn đồ án (gồm Layout, PEX, GDSII):** [../README.md](../README.md) · [../layout/README.md](../layout/README.md) · [../REPORTING_RULES.md](../REPORTING_RULES.md)

---

## 1. Kết Quả Mô Phỏng Pre-Layout — Schematic (`combined/sky130.lib.spice`)

*Tiêu chí INL chính của Spec B là **End-Point (`|INL_EP| ≤ 0.50 LSB`)**. Toàn bộ số liệu trong bảng dưới đây đều là **ĐÃ ĐO** từ mô phỏng Ngspice (riêng `.noise` là **ĐÃ ĐO / TÍNH TOÁN** từ mô hình tách tầng tại $V_M$).*

| Thông số (Spec B) | Yêu cầu | Kết quả & điều kiện đo | Nguồn | Trạng thái |
| :--- | :---: | :--- | :--- | :--- |
| Độ phân giải | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS** |
| Max step (`17 góc PVT`, 128 mã/góc) | `≤ 1.50 ps` | `1.0810 ps` tại `SS 125°C, 1.62 V` (margin `0.419 ps`) | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS** |
| Avg LSB (`TT` 27°C, 1.80 V) | `≤ 1.00 ps` (`TT`) | `0.6865 ps` (`TT`, margin `0.314 ps`); cả 17 PVT: `0.4989 – 0.9976 ps` | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS** |
| Max `\|DNL\|` (`17 góc PVT`, 128 mã/góc) | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822`, max tại `FF 125°C 1.62 V`) | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS** |
| Max `\|INL_EP\|` (`17 góc PVT`, 128 mã/góc) | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB`: `SF 125°C 1.98 V = -0.4689` (margin `0.031 LSB`), `FF 125°C 1.62 V = +0.4674` (margin `0.033 LSB`) | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS (sát ngưỡng ở `SF/FF 125°C`)** |
| Đơn điệu (`17 PVT` + Monte Carlo) | `100%` | `17/17 PVT` (128 mã); `600/600 MC` (`ff/tt/ss_mm`, `N=200`/góc, 3 biên `k=15`); `40/40 MC` đủ 128 mã (`TT_MM`, `Max\|INL_EP\| ≤ 0.273 LSB`) | [mc600](results/monte_carlo_summary.txt) · [mc128](results/monte_carlo_128codes_tt_mm_summary.txt) | **PASS** *(trong tập mẫu đã chạy)* |
| Range `TT` / góc nhanh nhất (`FF -40°C, 1.98 V`) | `≥ 64.3 / ≥ 45.0 ps` | `87.19 ps` (`TT`, margin `+22.89 ps`) / `63.36 ps` (`FF -40°C`, margin `+18.36 ps`) | [pvt17](results/pvt_17/pvt17_fast_to_slow_summary.txt) | **PASS** |
| Jitter `TRNOISE` (`N=500`, `NT=5 ps`, Code 127) | `≤ 100 fs rms` | `TT`: `45.02 ± 1.42 fs` (`95% CI [42.4, 48.0]`) · `SS 125°C`: `63.89 ± 2.02 fs` (`95% CI [60.2, 68.1]`) | [jitter](results/jitter_energy_summary.txt) | **PASS (`TRNOISE`, mô hình nhiễu lõi)** |
| Jitter tham chiếu `.noise` tĩnh ($V_n/SR$ tại $V_M$) | *(tham khảo)* | `TT C127`: `64.78 fs` · **`SS 125°C C127`: `125.97 fs`** *(vượt `100 fs` theo xấp xỉ tĩnh tách tầng)* | [jitter](results/jitter_energy_summary.txt) | **Vượt `100 fs` ở `SS` (ước lượng tĩnh)** |

### Dữ liệu & biểu đồ nguồn
- **17 góc PVT (gồm đủ 5 góc chuẩn):** [results/pvt_17/pvt17_fast_to_slow_summary.txt](results/pvt_17/pvt17_fast_to_slow_summary.txt) · [results/pvt_17/pvt17_fast_to_slow_trends.png](results/pvt_17/pvt17_fast_to_slow_trends.png) · [results/pvt_17/pvt17_curves_delay_dnl_inl.png](results/pvt_17/pvt17_curves_delay_dnl_inl.png)
- **Monte Carlo (`tt/ss/ff_mm`, `N=200`/góc tại 3 biên `k=15` + `N=40` đủ 128 mã `TT_MM`):** [results/monte_carlo_summary.txt](results/monte_carlo_summary.txt) · [results/monte_carlo_128codes_tt_mm_summary.txt](results/monte_carlo_128codes_tt_mm_summary.txt) · [results/monte_carlo_histograms.png](results/monte_carlo_histograms.png)
- **Jitter & Energy (`@ Code 0, 64, 127`):** [results/jitter_energy_summary.txt](results/jitter_energy_summary.txt) · [results/jitter_energy_summary.json](results/jitter_energy_summary.json) · [results/jitter_noise_psd_and_hist.png](results/jitter_noise_psd_and_hist.png)
- **Báo cáo chi tiết:** [docs/PRE_LAYOUT_REPORT.md](docs/PRE_LAYOUT_REPORT.md) · [docs/DESIGN_FLOW_AND_PRINCIPLE.md](docs/DESIGN_FLOW_AND_PRINCIPLE.md)

---

## 2. Cấu Trúc Thư Mục

| Thư mục / File | Nội dung |
| :--- | :--- |
| `run.sh` | Runner nhanh: `pvt` (17 góc), `jitter`, `mc`, `analyze`, `all` |
| `xschem/` | Schematic `.sch`, symbol `.sym` và `xschemrc` tự dò PDK `sky130A` |
| `spice/` | Netlist SPICE & testbench (`tb_dcdl_7bit_specB.spice`, `tb_decoder_4to15.spice`, `tb_pmos_cv.spice`) |
| `scripts/` | Script Python: `run_pvt17.py`, `build_pvt17_report.py`, `run_jitter_energy.py`, `run_monte_carlo.py`, `analyze_128codes.py` |
| `results/` | Dữ liệu đo: `pvt_17/`, Monte Carlo, Jitter/Energy, C-V/INL |
| `docs/` | `PRE_LAYOUT_REPORT.md`, `DESIGN_FLOW_AND_PRINCIPLE.md` |

---

## 3. Cách Chạy Nhanh

```bash
# Mở schematic trong Xschem
cd xschem && xschem tb_dcdl_7bit_specB.sch

# Chạy mô phỏng tự động
cd ..
./run.sh pvt         # Chạy đủ 17 góc PVT (128 mã/góc) và xuất bảng/biểu đồ
./run.sh jitter      # Đo .noise PSD (@ V_M) + 500 chu kỳ TRNOISE + Energy
./run.sh mc          # Chạy 600 mẫu PVT + Monte Carlo Mismatch (3 biên k=15)
./run.sh analyze     # Phân tích & căn lề file .dat trong results/pvt_17
```

---

## 4. Chưa Kiểm Chứng / Hạn Chế (Pre-Layout)

1. **Chưa có ký sinh vật lý (R/C dây dẫn, contact, IR drop nguồn):** Kết quả trong thư mục này chạy trên schematic lý tưởng; ảnh hưởng ký sinh thực tế của layout được đánh giá riêng tại [../layout/README.md](../layout/README.md) (nơi `PEX-C TT` và `PEX-RC FF 125°C` chưa đạt `INL_EP ≤ 0.50 LSB`).
2. **Độ phủ Monte Carlo:** Bộ `N = 600` mẫu (`200`/góc) chỉ đo 3 biên chuyển lớn `k = 15` (`7→8, 63→64, 119→120`), chưa đo đủ 128 mã ở `FF_MM` và `SS_MM`. Bộ đo đủ 128 mã mới chạy tại `TT_MM` với `N = 40` mẫu (chưa đủ lớn để ước lượng xác suất lỗi ở mức `4σ–6σ`).
3. **Giới hạn mô hình Jitter:** `TRNOISE` chỉ bơm 4 nguồn dòng nhiễu trắng dừng (hiệu chuẩn tại `100 MHz`, phân cực $V_M$) vào 4 nút lõi (`MID0, STG1, MID1, OUT`) với nguồn `VDD` lý tưởng; chưa gồm nhiễu nguồn `VDD`, nhiễu $1/f$, `decoder_4to15` và đệm đầu vào.
4. **Sát ngưỡng INL ở góc PVT cực trị:** Hai góc `SF 125°C, 1.98 V` (`-0.4689 LSB`) và `FF 125°C, 1.62 V` (`+0.4674 LSB`) chỉ còn margin `0.031 – 0.033 LSB` trước khi cộng ký sinh layout và mismatch.
