# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B

Thiết kế và kiểm chứng toàn diện **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** (bản đóng băng **`r7_even_nf`**) trên công nghệ mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)** cho ứng dụng hiệu chỉnh *timing-skew* trong **TI-ADC**.

- **Trạng thái nghiệm thu Pre-Layout Sign-off (Schematic Freeze — `r7_even_nf`):**
  - **10/10 chỉ tiêu Spec B ĐẠT — PASS toàn bộ `17/17` góc PVT × 128 mã** (`TT` + `{FF, SF, FS, SS} × {-40°C, 125°C} × {1.98V, 1.62V}`), **600/600 mẫu PVT + Monte Carlo Mismatch** (`ff_mm`, `tt_mm`, `ss_mm`, biên an toàn đơn điệu `≥ 19.7σ`), **Jitter `46.38 / 56.82 fs rms`** (`≤ 100 fs`), **`0` lỗi ERC**.
  - **Tối ưu sẵn sàng cho Layout SKY130:** 100% unit-cell đồng nhất (`MTGN = 1.15 µm`, `MTGP = 2.10 µm`, `MCAP = 0.42 µm`; 100% cùng `nf` chẵn: `Inv_drv 50/20µ (nf=20)`, `Inv_buf 45/18µ (nf=18)`, `inv_1x 16/8µ (nf=8)`, `bank_inv 4/2µ (nf=2)`), **100% tròn lưới sản xuất `5 nm`**, không dùng `ΔW` bất đồng nhất, Duty Cycle sạch (`48.7%` TT), toàn bộ `dcdl_7bit_specB.sch` và `decoder_4to15.sch` đã đi dây tín hiệu thật 100%.
  - 📄 **Báo cáo tổng hợp đầy đủ (Fast → Slow PVT):** [docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md](docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md)
- **Trạng thái Full-Custom Layout (`sky130A` — Magic 8.3 & Netgen LVS):**
  - Hoàn tất **`11/11` loại subcell** (`inv_1x`, `nor2`, `nand2`, `buf_2x`, `decoder_4to15`, `tg_cap_unit`, `inv_4_2`, `cap_bank_8x`, `cap_bank_8x_lsb`, `inv_drv`, `inv_buf`), tất cả đạt **`Full DRC = 0` lỗi** và **Netgen LVS `Circuits match uniquely`**.
  - Khối top-level **`layout/mag/dcdl_7bit_specB.mag`** đạt diện tích **`93.925 × 76.805 µm = 7,213.9 µm²` (`0.0072 mm²`)**, đã xong bố trí 24 subcell, vòng nguồn `m4` (`VDD`/`VSS`), `ptap` Guard Bar, 2 vòng clock `MID0`/`MID1` (`m4`), dây `STG1` và nhóm LSB `A2..A0`; đang nối nốt `T3..T15` & 11 port top-level → xem chi tiết ở **[Mục 6](#6-tiến-độ-full-custom-layout-sky130a--magic--netgen-lvs)** và [`layout/README.md`](layout/README.md).

![Kiến trúc 7-bit DCDL 2 tầng cân bằng 4T+3B](docs/schematics/arch_4t3b_2stage.png)

---

## 1. Bảng Nghiệm Thu Tổng Hợp (Spec B — Pre-Layout Schematic Freeze `r7_even_nf`)

| STT | Thông số | Mục tiêu (Spec B) | Kết quả đo (SKY130 `r7_even_nf`) | Trạng thái |
| :-: | :--- | :---: | :---: | :-: |
| 1 | Tổng số bit | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | **`1.0810 ps`** *(SS 125°C, 1.62 V)* | **PASS** |
| 3 | LSB trung bình (TT) | `≤ 1.00 ps` | **`0.6865 ps`** *(TT 27°C, 1.80 V)* | **PASS** |
| 4 | Max \|DNL\| (17 góc PVT) | `≤ 0.30 LSB` | **`0.0654 – 0.1154 LSB`** *(TT: `0.0822 LSB`)* | **PASS** |
| 5 | Max \|INL\| (17 góc PVT) | `≤ 0.50 LSB` | **`0.1409 – 0.4689 LSB`** *(TT: `−0.1444 LSB`, **17/17 góc**)* | **PASS** |
| 6 | Đơn điệu (17 PVT + MC 3σ) | `100%` | **`17/17` PVT & `600/600` `ff/tt/ss_mm`** *(lề `≥ 19.7σ`)* | **PASS** |
| 7 | Range ở worst corner | `≥ 45.0 ps` | **`63.36 ps`** *(FF −40°C, 1.98 V)* | **PASS** |
| 8 | Range danh định (TT) | `≥ 64.3 ps` | **`87.19 ps`** *(TT 27°C, 1.80 V)* | **PASS** |
| 9 | Jitter DCDL (500-cyc `TRNOISE`) | `≤ 100 fs rms` | **`46.38 fs`** (TT) / **`56.82 fs`** (SS 125°C) @ Code 127 | **PASS** |
| 10 | Năng lượng / chu kỳ (TT @ 1 GHz) | `TBD (ghi nhận)` | **`3.15 – 5.07 pJ/chu kỳ`** (`3.15 – 5.07 mW @ 1 GHz`) | **Ghi nhận** |

### Kết quả kiểm chứng chi tiết
- **Đầy đủ 17 góc PVT × 128 mã (sắp xếp Nhanh nhất `FF -40°C 1.98V` → Danh định `TT` → Chậm nhất `SS 125°C 1.62V`):**
  - **`17/17` PASS toàn diện:** `td(0) = 106.32 → 145.60 → 210.36 ps`, `Range = 63.36 – 126.70 ps`, `Max Step = 1.0810 ps`, `Max |DNL| = 0.1154 LSB`, `Peak INL ∈ [-0.4689, +0.4674] LSB` (`100%` đơn điệu).
  - **Duty Cycle @ 1 GHz (ngõ vào 50%):** tại TT đạt **`48.7%`** (`DCD = -13.25 ps`), trải trong `47.1% – 51.4%` qua cả 17 góc PVT.
  - Xem chi tiết tại [docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md](docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md), [results/reports/pvt_17/pvt17_fast_to_slow_summary.txt](results/reports/pvt_17/pvt17_fast_to_slow_summary.txt) và biểu đồ [results/plots/pvt_17/pvt17_fast_to_slow_trends.png](results/plots/pvt_17/pvt17_fast_to_slow_trends.png) / [results/plots/pvt_17/pvt17_curves_delay_dnl_inl.png](results/plots/pvt_17/pvt17_curves_delay_dnl_inl.png).
- **PVT + Monte Carlo Mismatch (`ff_mm` −40°C/1.98V, `tt_mm` 27°C/1.80V, `ss_mm` 125°C/1.62V — `N = 200` mẫu/góc, tổng `600` mẫu):**
  - `600/600` (**100.0%**) đơn điệu tuyệt đối tại cả 3 biên chuyển lớn (`7→8`, `63→64`, `119→120`), biên an toàn đơn điệu đạt **`17.5σ` (`ff_mm`)**, **`23.0σ` (`tt_mm`)**, **`23.3σ` (`ss_mm`)**.
  - `|μ| + 3σ` DNL: `0.187 LSB` (`ff_mm`), `0.158 LSB` (`tt_mm`), `0.157 LSB` (`ss_mm`) — đều thấp xa mức `0.30 LSB` → xem [results/reports/monte_carlo_summary.txt](results/reports/monte_carlo_summary.txt) và [results/plots/monte_carlo_histograms.png](results/plots/monte_carlo_histograms.png).
- **Jitter (BSIM4 `.noise` PSD + 500 chu kỳ `TRNOISE` Gaussian) & Energy:** `AC Jitter = 68.16 fs` (TT) / `58.97 fs` (SS), `TRNOISE = 46.38 fs` (TT) / `56.82 fs` (SS) → xem [results/reports/jitter_energy_summary.txt](results/reports/jitter_energy_summary.txt) và [results/plots/jitter_noise_psd_and_hist.png](results/plots/jitter_noise_psd_and_hist.png).

---

## 2. Cấu trúc thư mục

| Thư mục / File | Nội dung |
| :--- | :--- |
| **`xschemrc`** | File cấu hình portable ở gốc repo (mở Xschem từ gốc repo hay `xschem/` đều đủ 100% symbol) |
| **`run.sh`** | Script rút gọn chạy nhanh 17-PVT, Jitter, Monte Carlo và Analyze |
| **`xschem/`** | Toàn bộ schematic `.sch` (đi dây thật 100%), symbol `.sym` và `xschemrc` tự dò PDK SKY130 |
| **`spice/`** | Netlist SPICE xuất trực tiếp từ Xschem (`r7_even_nf`) và `.spiceinit` chuẩn |
| **`scripts/`** | 4 script Python kiểm chứng tự động (17-PVT, Jitter, Monte Carlo, Analyzer) |
| **`results/raw/`** | Toàn bộ file dạng sóng `.raw` cho GAW (`tt_gaw`, `jitter`, `monte_carlo`, `pmos_cv`) |
| **`results/data/`** | Toàn bộ bảng số liệu `.dat` và `.csv` (Monte Carlo và `pvt_17/` 17 góc PVT) |
| **`results/plots/`** | Toàn bộ biểu đồ PNG độ phân giải cao (C-V/INL, Jitter, Monte Carlo, `pvt_17/`) |
| **`results/reports/`** | Toàn bộ báo cáo tóm tắt `.txt`/`.md` (`jitter`, `monte_carlo`, `pvt_17/`) |
| **`layout/`** | Full-Custom Layout SKY130A: `.mag` (`dcdl_7bit_specB` & 11 subcell), báo cáo LVS, hình minh họa top-level (`layout/images/`), script DRC/LVS ([layout/README.md](layout/README.md)) |
| **`docs/`** | Báo cáo nghiệm thu ([PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md](docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md)), nguyên lý (`DESIGN_FLOW_AND_PRINCIPLE.md`), hướng dẫn viết báo cáo (`REPORT_WRITING_GUIDELINES.md`) và ảnh schematic (`docs/schematics/`) |

---

## 3. Hướng dẫn mở Schematic & chạy mô phỏng (chạy được ngay trên Máy ảo VM)

> **Yêu cầu công cụ:** `xschem`, `ngspice`, `gaw`, `python3` (cần `numpy`; có thêm `matplotlib` để tự xuất biểu đồ PNG).
> Nếu máy ảo/Ubuntu chưa cài đủ `gaw` hoặc thư viện Python, cài nhanh bằng 1 lệnh:
> ```bash
> sudo apt update && sudo apt install -y gaw python3 python3-numpy python3-matplotlib
> ```
>
> `xschemrc` (đặt sẵn ở cả **gốc repo** và **`xschem/`**) tự động dò `sky130A` theo thứ tự: `$PDK_ROOT` → `/usr/local/share/pdk` (VM VirtualBox) → `/usr/share/pdk` → `/foss/pdks` → `~/.volare` → `~/.ciel`, giúp mở schematic từ gốc repo hay trong `xschem/` đều **không bị missing symbol** trên mọi máy ảo.

### Mở schematic & tự chỉnh testbench trong Xschem
```bash
# Mở trực tiếp từ gốc repo hoặc từ trong xschem/ đều được:
xschem xschem/dcdl_7bit_specB.sch
xschem xschem/decoder_4to15.sch
xschem xschem/tb_dcdl_7bit_specB.sch
```

### Chạy các bài kiểm chứng tự động (gọn qua `./run.sh`)
```bash
./run.sh pvt         # Chạy đầy đủ 17 góc PVT × 128 mã (kèm td0, Duty Cycle, biểu đồ & report)
./run.sh jitter      # Đo BSIM4 .noise PSD + 500 chu kỳ TRNOISE Gaussian + Energy
./run.sh mc          # Chạy 600 mẫu PVT+MC Mismatch (tt_mm, ss_mm, ff_mm — 200 mẫu/góc)
./run.sh analyze     # Tự căn lề & phân tích lại toàn bộ .dat trong results/data/pvt_17
```

---

## 4. Xem dạng sóng & dữ liệu trực tiếp trên GAW

| File `.raw` | Nội dung hiển thị trong GAW | Lệnh mở nhanh |
| :--- | :--- | :--- |
| **`dcdl_7bit_128codes_tt_gaw.raw`** | Toàn bộ dạng sóng 128 mã ngõ ra `OUT` (TT) gom 1 plot | `gaw results/raw/dcdl_7bit_128codes_tt_gaw.raw` |
| **`invbuf_waveforms_c0_c64_c127.raw`** | Dạng sóng `IN`, `MID0`, `STG1`, `OUT` tại Code `0, 64, 127` | `gaw results/raw/invbuf_waveforms_c0_c64_c127.raw` |
| **`pmos_cv.raw`** | Đặc tuyến $C(V_{cap})$ thật của PMOS vs NMOS MOSCAP | `gaw results/raw/pmos_cv.raw` |
| **`dcdl_inl_vs_code.raw`** | Phân tách độ cong `inl_drv_ps`, `inl_buf_ps`, `inl_out_ps` theo Code | `gaw results/raw/dcdl_inl_vs_code.raw` |
| **`jitter_noise_psd.raw`** | Phổ mật độ nhiễu BSIM4 (`Noise PSD`, `nV/√Hz`) `1 MHz → 50 GHz` | `gaw results/raw/jitter_noise_psd.raw` |
| **`jitter_trnoise_500cycles.raw`** | Chuỗi độ rung Jitter (`Δt`, `fs`) qua 500 chu kỳ `TRNOISE` | `gaw results/raw/jitter_trnoise_500cycles.raw` |
| **`monte_carlo_200runs.raw`** | DNL (`7→8, 63→64, 119→120`) và Range qua 3 góc PVT+MC (`ff/tt/ss_mm`) | `gaw results/raw/monte_carlo_200runs.raw` |

---

## 5. Ghi chú kỹ thuật & Kế hoạch Layout PEX (Schematic Freeze `r7_even_nf`)

1. **Cơ chế đạt `17/17` góc PVT bằng TG bất đối xứng đồng nhất (`1.15 / 2.10 µm` + `CAP 0.42 µm`):**
   - Việc chọn Transmission Gate bất đối xứng tỷ lệ `W_P / W_N ≈ 1.83` (tất cả 128 unit-cell giống hệt nhau, tròn lưới `5 nm`) giúp cân bằng điện trở đóng $R_{\text{on}}(V)$ giữa PMOS và NMOS theo điện áp nút `MID`, thu hẹp tổng độ trải đỉnh–đỉnh INL qua cả 17 góc xuống **`0.936 LSB`** và căn tâm hoàn hảo vào cửa sổ `±0.50 LSB` (`[-0.4689, +0.4674] LSB`) mà không cần làm lệch Inverter hay phá Duty Cycle (`48.7%` TT).
2. **Phương pháp đo Jitter trên Ngspice (`BSIM4 .noise + 500-cycle TRNOISE`):**
   - Đo đầy đủ cả **4 nút nội bộ** (`MID0`, `STG1`, `MID1`, `OUT`) tại Code 127 (`TRNOISE = 46.38 fs` TT / `56.82 fs` SS 125°C, `AC = 68.16 / 58.97 fs`, sử dụng `method=gear` chạy bền đủ 500 chu kỳ).
   - *Ghi chú công cụ:* Ngspice không có bộ giải `PSS/PNoise` như Cadence SpectreRF nên `.noise` tại $V_{DD}/2$ + `TRNOISE` là phương pháp chuẩn tĩnh (quasi-static).
3. **Phạm vi Schematic Freeze & Bước tiếp theo (Layout + PEX):**
   - Các bảng ở mục 1 là kết quả **Pre-Layout Sign-off** (chưa bao gồm ký sinh dây kim loại). Giai đoạn Full-Custom Layout trên Magic/Netgen đã triển khai xong toàn bộ thư viện subcell và floorplan top-level (xem mục 6 dưới đây); sau khi hoàn thiện nối dây top-level và đạt **DRC = 0 / LVS PASS**, mạch sẽ được trích xuất **PEX (R+C)** để kiểm chứng lại toàn bộ 128 mã và các góc PVT.

---

## 6. Tiến Độ Full-Custom Layout (`sky130A` — Magic & Netgen LVS)

### Hình minh họa Top-Level & Floorplan (`layout/mag/dcdl_7bit_specB.mag`)

![Top-Level Full-Custom Layout](layout/images/dcdl_7bit_specB_toplevel_layout.png)

![Exact-Scale Architectural Floorplan](layout/images/dcdl_7bit_specB_floorplan.png)

### Bảng kiểm chứng các khối Layout (`grid = 0.05 µm`, `drc(full)` + Netgen LVS)

| STT | Cell (`layout/mag/`) | Kích thước (`W × H`, µm) | Diện tích (µm²) | Full DRC | Netgen LVS | Ghi chú |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `inv_1x` | `5.050 × 7.600` | `38.38` | `0` lỗi | **PASS** | `P 16 µm / N 8 µm (nf=8)` — [report](layout/lvs/inv_1x/lvs_report.out) |
| 2 | `nor2` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** | `P 2.0 µm / N 0.5 µm` — [report](layout/lvs/nor2/lvs_report.out) |
| 3 | `nand2` | `5.150 × 7.600` | `39.14` | `0` lỗi | **PASS** | `P 8.0 µm / N 8.0 µm` — [report](layout/lvs/nand2/lvs_report.out) |
| 4 | `buf_2x` | `9.615 × 7.600` | `73.07` | `0` lỗi | **PASS** | Ghép `2 × inv_1x` (verified qua decoder) |
| 5 | **`decoder_4to15`** | `67.300 × 38.430` | `2,586.34` | `0` lỗi | **PASS** | 66 cổng, 21 port (`B3..B0, T1..T15`) — [report](layout/lvs/decoder_4to15/lvs_report.out) |
| 6 | `tg_cap_unit` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** | `MCAP 0.42` + `TG 2.10/1.15` (verified qua bank) |
| 7 | `inv_4_2` | `2.000 × 7.600` | `15.20` | `0` lỗi | **PASS** | `P 4.0 / N 2.0 µm (nf=2)` (verified qua bank) |
| 8 | **`cap_bank_8x`** | `17.155 × 7.600` | `130.38` | `0` lỗi | **PASS** | 28 linh kiện, 15 nút, thuần `m1` nội bộ — [report](layout/lvs/cap_bank_8x/lvs_report.out) |
| 9 | **`cap_bank_8x_lsb`** | `19.625 × 7.600` | `149.15` | `0` lỗi | **PASS** | 32 linh kiện, 19 nút (`EN_T, A2, A1, A0`) — [report](layout/lvs/cap_bank_8x_lsb/lvs_report.out) |
| 10 | **`inv_drv`** | `10.310 × 8.000` | `82.48` | `0` lỗi | **PASS** | `P 50 / N 20 µm (nf=20)`, 5 `polycont` + `li1` |
| 11 | **`inv_buf`** | `9.610 × 8.000` | `76.88` | `0` lỗi | **PASS** | `P 45 / N 18 µm (nf=18)`, 5 `polycont` + `li1` |
| 12 | **`dcdl_7bit_specB`** *(Top)* | `93.925 × 76.805` | `7,213.91` | *WIP* | *WIP* | Đã đặt đủ 24 subcell, vòng nguồn `m4` + `MID0/MID1` + `ptap` + `A2..A0`; còn nối `T3..T15` & 11 port |

### Mở Layout trong Magic & chạy kiểm chứng DRC/LVS
```bash
# Mở xem top-level trong Magic (tự dò PDK qua layout/.magicrc)
cd layout/mag
magic -d XR dcdl_7bit_specB.mag

# Chạy lại Full DRC + Netgen LVS cho từng subcell
cd ..
./scripts/run_drc_lvs.sh decoder_4to15
./scripts/run_drc_lvs.sh cap_bank_8x
./scripts/run_drc_lvs.sh cap_bank_8x_lsb
```

Xem chi tiết kiến trúc định tuyến và hướng dẫn đầy đủ tại **[`layout/README.md`](layout/README.md)**.
