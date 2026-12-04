# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B

Thiết kế và kiểm chứng toàn diện **7-bit Segmented (`4T + 3B`) 2-Stage Balanced TG + PMOS MOSCAP DCDL** trên công nghệ mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)** cho ứng dụng hiệu chỉnh *timing-skew* trong **TI-ADC**.

- **Trạng thái trung thực (Schematic Verification):**
  - Đạt **10/10 chỉ tiêu Spec B trên 5 góc PVT chuẩn** (`TT`, `SS 125°C/1.62V`, `FF −40°C/1.98V`, `SF`, `FS`) và **600/600 mẫu PVT + Monte Carlo Mismatch** (`tt_mm`, `ss_mm`, `ff_mm`), 0 lỗi ERC.
  - **CHƯA ĐẠT toàn bộ 17 góc PVT biên chéo:** khi quét đủ **17 góc PVT × 128 mã**, mạch chỉ đạt **`12/17` góc** — riêng **5 góc biên chéo cực nóng `125°C`** (`FF/SF/FS/SS 125°C, 1.98V` và `FF 125°C, 1.62V`) bị **FAIL tiêu chí `|INL| ≤ 0.50 LSB`** (`0.627 – 0.787 LSB`) do giới hạn vật lý của mạch vòng hở PMOS-CAP trên tiến trình 130 nm *(xem phân tích chi tiết ở mục 5 và [results/reports/pvt_17/signoff_report_17pvt.md](results/reports/pvt_17/signoff_report_17pvt.md))*.

![Kiến trúc 7-bit DCDL 2 tầng cân bằng 4T+3B](docs/schematics/arch_4t3b_2stage.png)

---

## 1. Bảng Nghiệm Thu Tổng Hợp (Spec B — Schematic Sign-off)

| STT | Thông số | Mục tiêu (Spec B) | Kết quả đo (SKY130) | Trạng thái |
| :-: | :--- | :---: | :---: | :-: |
| 1 | Tổng số bit | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | `0.913 ps` (SS 125°C, 1.62 V) | **PASS** |
| 3 | LSB trung bình (TT) | `≤ 1.00 ps` | `0.581 ps` | **PASS** |
| 4 | Max \|DNL\| (17 góc PVT) | `≤ 0.30 LSB` | `0.083 – 0.172 LSB` (`17/17` góc) | **PASS** |
| 5 | Max \|INL\| (mọi PVT) | `≤ 0.50 LSB` | `0.257 – 0.452 LSB` (5 góc chuẩn) / **`0.627 – 0.787 LSB` (5/17 góc chéo `125°C`)** | **CHƯA PASS MỌI PVT** *(5/5 chuẩn, 12/17 full)* |
| 6 | Đơn điệu (17 PVT + MC 3σ) | `100%` | `100%` (`17/17` PVT & `600/600` `tt/ss/ff_mm`, lề `≥ 12.9σ`) | **PASS** |
| 7 | Range ở worst corner | `≥ 45.0 ps` | `55.04 ps` (FF −40°C, 1.98 V) | **PASS** |
| 8 | Range danh định (TT) | `≥ 64.3 ps` | `73.80 ps` | **PASS** |
| 9 | Jitter DCDL (Transient Noise) | `≤ 100 fs rms` | `45.91 fs` (TT) / `57.81 fs` (SS 125°C) @ Code 127 | **PASS** |
| 10 | Năng lượng / chu kỳ (TT) | `TBD (ghi nhận)` | `3.04 – 4.84 pJ/chu kỳ` (`3.04 – 4.84 mW @ 1 GHz`) | **Ghi nhận** |

### Kết quả kiểm chứng chi tiết
- **Đầy đủ 17 góc PVT × 128 mã (`TT` + `{FF, SF, FS, SS} × {-40°C, 125°C} × {1.98V, 1.62V}`):**
  - Đạt **`5/5` góc PVT chuẩn** và **`12/17` góc mở rộng** (`17/17` PASS cho `Range = 55.04 – 103.37 ps`, `Max Step = 0.913 ps`, `Max |DNL| = 0.172 LSB` và `100% Monotonic`; 5 góc biên chéo `125°C` có `|INL| = 0.627 – 0.787 LSB`).
  - **Delay nền `td(0)` tại TT:** Rising `140.66 ps` / Falling `141.33 ps` *(trải `105.01 – 201.64 ps` trên 17 góc)*.
  - **Duty Cycle @ 1 GHz (ngõ vào 50%):** tại TT đạt **`50.07% – 50.56%`** (`DCD = +5.59 ps`); góc méo nhất là `SF -40°C 1.62V` (`DCD = +29.88 ps`, `51.20% – 52.99%`).
  - Xem chi tiết tại [results/reports/pvt_17/signoff_report_17pvt.md](results/reports/pvt_17/signoff_report_17pvt.md), [results/reports/pvt_17/pvt_17corners_summary.txt](results/reports/pvt_17/pvt_17corners_summary.txt) và biểu đồ [results/plots/pvt_17/pvt_17corners_overview.png](results/plots/pvt_17/pvt_17corners_overview.png).
- **PVT + Monte Carlo Mismatch (`tt_mm` 27°C/1.80V, `ss_mm` 125°C/1.62V, `ff_mm` −40°C/1.98V — `N = 200` mẫu/góc, tổng `600` mẫu):**
  - `600/600` (**100.0%**) đơn điệu tuyệt đối tại cả 3 biên chuyển lớn (`7→8`, `63→64`, `119→120`), biên an toàn đơn điệu nhỏ nhất đạt **`12.9σ`** (ở `ff_mm`).
  - `|μ| + 3σ` DNL: `0.207 LSB` (`tt_mm`), `0.188 LSB` (`ss_mm`), `0.284 LSB` (`ff_mm`) — đều giữ dưới `0.30 LSB` → xem [results/reports/monte_carlo_summary.txt](results/reports/monte_carlo_summary.txt) và [results/plots/monte_carlo_histograms.png](results/plots/monte_carlo_histograms.png).
- **Jitter (BSIM4 `.noise` PSD + 500 chu kỳ `TRNOISE` Gaussian) & Energy:** xem [results/reports/jitter_energy_summary.txt](results/reports/jitter_energy_summary.txt) và [results/plots/jitter_noise_psd_and_hist.png](results/plots/jitter_noise_psd_and_hist.png).

---

## 2. Cấu trúc thư mục

| Thư mục | Nội dung |
| :--- | :--- |
| **`run.sh`** | Script rút gọn chạy nhanh PVT, Cross-corner, Jitter, Monte Carlo và Analyze |
| **`xschem/`** | Toàn bộ schematic `.sch`, symbol `.sym` và `xschemrc` tự động nhận PDK SKY130 |
| **`spice/`** | Netlist SPICE xuất từ Xschem và `.spiceinit` chuẩn |
| **`scripts/`** | 4 script Python kiểm chứng tự động (17-PVT, Jitter, Monte Carlo, Analyzer) |
| **`results/raw/`** | Toàn bộ file dạng sóng `.raw` cho GAW (`tt_gaw`, `jitter`, `monte_carlo`, `pmos_cv`) |
| **`results/data/`** | Toàn bộ bảng số liệu `.dat` và `.csv` (Monte Carlo và `pvt_17/` 17 góc PVT) |
| **`results/plots/`** | Toàn bộ biểu đồ PNG độ phân giải cao (C-V/INL, Jitter, Monte Carlo, `pvt_17/`) |
| **`results/reports/`** | Toàn bộ báo cáo tóm tắt `.txt`/`.md` (`jitter`, `monte_carlo`, `pvt_17/signoff_report_17pvt.md`) |
| **`docs/`** | Tài liệu nguyên lý (`DESIGN_FLOW_AND_PRINCIPLE.md`), nhật ký (`PROGRESS.md`) và hình schematic (`docs/schematics/`) |

---

## 3. Hướng dẫn mở Schematic & chạy mô phỏng (chạy được ngay trên Máy ảo VM)

> **Yêu cầu công cụ:** `xschem`, `ngspice`, `gaw`, `python3` (cần `numpy`; có thêm `matplotlib` để tự xuất biểu đồ PNG).
> Nếu máy ảo/Ubuntu chưa cài đủ `gaw` hoặc thư viện Python, cài nhanh bằng 1 lệnh:
> ```bash
> sudo apt update && sudo apt install -y gaw python3 python3-numpy python3-matplotlib
> ```
>
> `xschem/xschemrc` tự động dò `sky130A` theo thứ tự: `$PDK_ROOT` → `/usr/local/share/pdk` (VM VirtualBox) → `/usr/share/pdk` → `/foss/pdks` → `~/.volare` → `~/.ciel`.

### Mở schematic & tự chỉnh testbench trong Xschem
```bash
cd xschem
xschem tb_dcdl_7bit_specB.sch
```
- Bạn có thể mở trực tiếp `tb_dcdl_7bit_specB.sch`, chỉnh sửa khối `SIM_SCRIPT` (đổi góc `tt/ss/ff`, nhiệt độ `.temp`, điện áp `VDD`, hoặc dải code muốn quét) rồi bấm **Netlist → Simulate** như bình thường.
- Để mở xem riêng mạch chính hoặc testbench đo đặc tuyến $C(V_{cap})$ của PMOS MOSCAP:
  ```bash
  xschem dcdl_7bit_specB.sch
  xschem tb_pmos_cv.sch
  ```

### Chạy các bài kiểm chứng tự động (gọn qua `./run.sh`)
```bash
./run.sh pvt         # Chạy đầy đủ 17 góc PVT × 128 mã (kèm td0, Duty Cycle, biểu đồ & report)
./run.sh jitter      # Đo BSIM4 .noise PSD + 500 chu kỳ TRNOISE Gaussian + Energy
./run.sh mc          # Chạy 600 mẫu PVT+MC Mismatch (tt_mm, ss_mm, ff_mm — 200 mẫu/góc)
./run.sh analyze     # Tự căn lề & phân tích lại toàn bộ .dat trong results/data/pvt_17
./run.sh analyze results/data/pvt_17/pvt_TT_27C_1p80V.dat   # Hoặc phân tích 1 file .dat bất kỳ
```
- Mọi file dữ liệu xuất ra (`.dat`) và bảng phân tích (`_metrics.csv`, `_summary.txt`, `comparison_summary.txt/.csv`) đều được **tự động căn lề thẳng cột**.
- `./run.sh` tự chọn Python phù hợp (ưu tiên venv có `matplotlib` nếu cài sẵn, hoặc dùng `python3` hệ thống).

---

## 4. Xem dạng sóng & dữ liệu trực tiếp trên GAW

Mỗi bài đo đều xuất sẵn file `.raw` riêng trong `results/raw/`. Chạy `gaw results/raw/<tên_file>.raw` để mở đúng dạng sóng cần xem:

| File `.raw` | Nội dung hiển thị trong GAW | Lệnh mở nhanh |
| :--- | :--- | :--- |
| **`dcdl_7bit_128codes_tt_gaw.raw`** | Toàn bộ dạng sóng 128 mã ngõ ra `OUT` (TT) gom 1 plot | `gaw results/raw/dcdl_7bit_128codes_tt_gaw.raw` |
| **`invbuf_waveforms_c0_c64_c127.raw`** | Dạng sóng `IN`, `MID0`, `STG1`, `OUT` tại Code `0, 64, 127` | `gaw results/raw/invbuf_waveforms_c0_c64_c127.raw` |
| **`pmos_cv.raw`** | Đặc tuyến $C(V_{cap})$ thật của PMOS vs NMOS MOSCAP | `gaw results/raw/pmos_cv.raw` |
| **`dcdl_inl_vs_code.raw`** | Phân tách độ cong `inl_drv_ps`, `inl_buf_ps`, `inl_out_ps` theo Code | `gaw results/raw/dcdl_inl_vs_code.raw` |
| **`jitter_noise_psd.raw`** | Phổ mật độ nhiễu BSIM4 (`Noise PSD`, `nV/√Hz`) `1 MHz → 50 GHz` | `gaw results/raw/jitter_noise_psd.raw` |
| **`jitter_trnoise_500cycles.raw`** | Chuỗi độ rung Jitter (`Δt`, `fs`) qua 500 chu kỳ `TRNOISE` | `gaw results/raw/jitter_trnoise_500cycles.raw` |
| **`monte_carlo_200runs.raw`** | DNL (`7→8, 63→64, 119→120`) và Range qua 3 góc PVT+MC (`tt/ss/ff_mm`) | `gaw results/raw/monte_carlo_200runs.raw` |

---

## 5. Ghi chú kỹ thuật, Đánh đổi thiết kế & Hạn chế (Schematic Sign-off)

1. **Giới hạn công nghệ 130 nm & Lý do CHƯA PASS ở 5/17 góc biên chéo `125°C` (`|INL| = 0.627 – 0.787 LSB`):**
   - Trên tiến trình **SkyWater 130 nm** (`L_min = 150 nm`, trễ 1 cổng FO4 `~45 ps`), yêu cầu `|INL| ≤ 0.50 LSB` với `LSB = 0.581 ps` tương đương sai số tuyến tính tuyệt đối chỉ **`≤ 0.29 ps`** (~1/150 chu kỳ FO4) trên toàn bộ 17 góc PVT không tương quan (`±10% VDD`, `-40°C ↔ 125°C`, `FF/SS/FS/SF`).
   - Mạch hiện tại **chỉ PASS ở 5 góc PVT chuẩn** (`|INL| = 0.257 – 0.452 LSB`) và **FAIL ở 5 góc biên chéo cực nóng `125°C`** (`FF/SF/FS/SS 125°C @ 1.98V` bị cong âm `-0.672` đến `-0.787 LSB`, `FF 125°C @ 1.62V` bị cong dương `+0.627 LSB`). Nguyên nhân vật lý: đặc tuyến $C(V)$ phi tuyến của tụ PMOS-CAP dịch mạnh theo $V_{thp}(T)$ khi điện áp nguồn biến thiên `1.62 V ↔ 1.98 V` ở `125°C`, làm lệch điểm bù độ cong giữa `Inv_drv` và `Inv_buf` (tổng độ trải INL 17 góc `> 1.00 LSB` nên không thể căn giữa vào `±0.50 LSB` chỉ bằng đổi kích thước transistor).
   - **Hướng khắc phục nếu muốn đạt `17/17` tuyệt đối:** cần vượt khỏi kiến trúc SCI vòng hở dùng PMOS-CAP — ví dụ dùng tụ kim loại MOM tuyến tính tùy biến trong Layout, dùng bảng hiệu chỉnh số (Digital LUT / Background Calibration) hoặc chuyển sang nút công nghệ nhỏ hơn.
2. **Phương pháp đo Jitter trên Ngspice (`BSIM4 .noise + TRNOISE`):**
   - Script đo đầy đủ cả **4 nút nội bộ** (`MID0`, `STG1`, `MID1`, `OUT`) tại điểm xấu nhất **Code 127** (tải tụ nặng nhất, Slew Rate chậm nhất) ở cả `TT` (`45.91 fs`) và `SS 125°C/1.62V` (`57.81 fs`), với xung vào `40 ps` qua 2 tầng inverter định hình (`XIN_SHP0/1`) và tầng inverter tải thực ở ngõ ra.
   - *Giới hạn công cụ:* Vì Ngspice không có bộ giải nhiễu tuần hoàn `PSS/PNoise` như Cadence SpectreRF, phương pháp `.noise` tại $V_{DD}/2$ + `TRNOISE` là **xấp xỉ chuẩn tĩnh (quasi-static)** (bảo thủ với nhiễu nhiệt nhưng bỏ qua hiệu ứng gấp phổ *noise folding* của nhiễu $1/f$).
3. **Đánh đổi Năng lượng – Jitter – Mismatch (`1.33 → 2.59 pJ/cạnh`):**
   - Để đạt Jitter `< 60 fs rms` ($t_j \approx v_{n,\text{rms}} / \text{SR}$) và giữ mismatch `3σ` thấp theo định luật Pelgrom ($\sigma \propto 1/\sqrt{WL}$) trên tiến trình 130 nm, các tầng `Inv_drv (20/50 µm)` và `Inv_buf (18/45 µm)` cần kích thước lớn, dẫn đến năng lượng chuyển mạch cao hơn (Spec B để `TBD — ghi nhận`).
4. **Phạm vi Schematic Sign-off & Layout PEX:**
   - Kết quả hiện tại là **Schematic Sign-off** (chưa gồm ký sinh dây kim loại). Vì `LSB ≈ 0.581 ps` (`0.3 LSB ≈ 0.17 ps`), khi triển khai Layout cần áp dụng *common-centroid / interdigitated matching*, *dummy cells* quanh mảng tụ `cap_bank_8x`, cân bằng dây đối xứng (*matched routing*) cho bus `MID0`/`MID1` và tinh chỉnh lại kích thước tụ sau mô phỏng **Post-Layout PEX**.
