# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B

Thiết kế và kiểm chứng toàn diện **7-bit Segmented (`4T + 3B`) 2-Stage Balanced TG + PMOS MOSCAP DCDL** trên công nghệ mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)** cho ứng dụng hiệu chỉnh *timing-skew* trong **TI-ADC**.

- **Trạng thái:** **10/10 chỉ tiêu Spec B ĐẠT trên 5/5 góc PVT chuẩn & 3 góc PVT+MC (`tt_mm`, `ss_mm`, `ff_mm` — 600 mẫu)** (Schematic Sign-off, 0 lỗi ERC, đã kiểm chứng trên cả Linux bản địa và máy ảo Debian 12 VirtualBox `/usr/local/share/pdk/sky130A`).
  *(Ghi chú minh bạch: khi stress-test mở rộng thêm 4 góc biên chéo, đạt `8/9` góc — riêng góc `FF 125°C, 1.98V` có `|INL| = 0.732 LSB`, xem mục 5).*

![Kiến trúc 7-bit DCDL 2 tầng cân bằng 4T+3B](results/slide_schematics/arch_4t3b_2stage.png)

---

## 1. Bảng Nghiệm Thu Tổng Hợp (Spec B — Schematic Sign-off)

| STT | Thông số | Mục tiêu (Spec B) | Kết quả đo (SKY130) | Trạng thái |
| :-: | :--- | :---: | :---: | :-: |
| 1 | Tổng số bit | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | `0.913 ps` (SS 125°C, 1.62 V) | **PASS** |
| 3 | LSB trung bình (TT) | `≤ 1.00 ps` | `0.581 ps` | **PASS** |
| 4 | Max \|DNL\| (5 góc PVT) | `≤ 0.30 LSB` | `0.097 – 0.133 LSB` | **PASS** |
| 5 | Max \|INL\| (5 góc PVT chuẩn) | `≤ 0.50 LSB` | `0.257 – 0.452 LSB` *(xem lưu ý góc chéo mục 5)* | **PASS** |
| 6 | Đơn điệu (PVT + MC 3σ) | `100%` | `100%` (9/9 PVT & `600/600` `tt/ss/ff_mm`, lề `≥ 12.9σ`) | **PASS** |
| 7 | Range ở worst corner | `≥ 45.0 ps` | `55.04 ps` (FF −40°C, 1.98 V) | **PASS** |
| 8 | Range danh định (TT) | `≥ 64.3 ps` | `73.80 ps` | **PASS** |
| 9 | Jitter DCDL (Transient Noise) | `≤ 100 fs rms` | `45.91 fs` (TT) / `57.81 fs` (SS 125°C) @ Code 127 | **PASS** |
| 10 | Năng lượng / lần chuyển (TT) | `TBD (ghi nhận)` | `1328 → 2588 fJ` (`Code 0 → 127`) | **Ghi nhận** |

### Kết quả kiểm chứng chi tiết
- **9 góc PVT (sắp xếp Nhanh nhất `FF` → Danh định `TT` → Chậm nhất `SS`):** `5/5` góc chuẩn PASS, `8/9` góc mở rộng PASS (`Max |DNL| ≤ 0.143 LSB` và `100%` đơn điệu trên cả 9 góc; riêng góc stress-test `FF 125°C, 1.98V` có `|INL| = 0.732 LSB`) → xem [results/pvt_128/comparison_summary.txt](results/pvt_128/comparison_summary.txt).
- **PVT + Monte Carlo Mismatch (`tt_mm` 27°C/1.80V, `ss_mm` 125°C/1.62V, `ff_mm` −40°C/1.98V — `N = 200` mẫu/góc, tổng `600` mẫu):**
  - `600/600` (**100.0%**) đơn điệu tuyệt đối tại cả 3 biên chuyển lớn (`7→8`, `63→64`, `119→120`), biên an toàn đơn điệu nhỏ nhất đạt **`12.9σ`** (ở `ff_mm`).
  - `|μ| + 3σ` DNL: `0.207 LSB` (`tt_mm`), `0.188 LSB` (`ss_mm`), `0.284 LSB` (`ff_mm`) — đều giữ dưới `0.30 LSB` → xem [results/monte_carlo_summary.txt](results/monte_carlo_summary.txt) và [results/monte_carlo_histograms.png](results/monte_carlo_histograms.png).
- **Jitter (BSIM4 `.noise` PSD + 500 chu kỳ `TRNOISE` Gaussian) & Energy:** xem [results/jitter_energy_summary.txt](results/jitter_energy_summary.txt) và [results/jitter_noise_psd_and_hist.png](results/jitter_noise_psd_and_hist.png).

---

## 2. Cấu trúc thư mục

| Thư mục | Nội dung |
| :--- | :--- |
| **`run.sh`** | Script rút gọn chạy nhanh PVT, Cross-corner, Jitter, Monte Carlo và Analyze |
| **`xschem/`** | Toàn bộ schematic `.sch`, symbol `.sym` và `xschemrc` tự động nhận PDK SKY130 |
| **`spice/`** | Netlist SPICE xuất từ Xschem, `.spiceinit` chuẩn và netlist `pvt_128/` |
| **`scripts/`** | 5 script Python kiểm chứng tự động (PVT, Cross-corners, Jitter, Monte Carlo, Analyzer) |
| **`results/`** | Bảng số liệu căn lề (`.txt`, `.csv`, `.dat`), biểu đồ PNG và các file `.raw` cho GAW |
| **`docs/`** | Tài liệu quy trình thiết kế, nguyên lý hoạt động và nhật ký kết quả |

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
./run.sh pvt         # Chạy 5 góc PVT chuẩn (TT, SS, FF, FS, SF — 128 mã/góc)
./run.sh cross       # Chạy thêm 4 góc biên chéo (đủ bảng 9 góc PVT)
./run.sh jitter      # Đo BSIM4 .noise PSD + 500 chu kỳ TRNOISE Gaussian + Energy
./run.sh mc          # Chạy 600 mẫu PVT+MC Mismatch (tt_mm, ss_mm, ff_mm — 200 mẫu/góc)
./run.sh analyze     # Tự căn lề & phân tích lại toàn bộ .dat trong results/pvt_128
./run.sh analyze results/dcdl_7bit_128codes_tt.dat   # Hoặc phân tích 1 file .dat bất kỳ
```
- Mọi file dữ liệu xuất ra (`.dat`) và bảng phân tích (`_metrics.csv`, `_summary.txt`, `comparison_summary.txt/.csv`) đều được **tự động căn lề thẳng cột**.
- `./run.sh` tự chọn Python phù hợp (ưu tiên venv có `matplotlib` nếu cài sẵn, hoặc dùng `python3` hệ thống).

---

## 4. Xem dạng sóng & dữ liệu trực tiếp trên GAW

Mỗi bài đo đều xuất sẵn file `.raw` riêng trong `results/`. Chạy `gaw results/<tên_file>.raw` để mở đúng dạng sóng cần xem:

| File `.raw` | Nội dung hiển thị trong GAW | Lệnh mở nhanh |
| :--- | :--- | :--- |
| **`dcdl_7bit_128codes_tt_gaw.raw`** | Toàn bộ dạng sóng 128 mã ngõ ra `OUT` (TT) gom 1 plot | `gaw results/dcdl_7bit_128codes_tt_gaw.raw` |
| **`invbuf_waveforms_c0_c64_c127.raw`** | Dạng sóng `IN`, `MID0`, `STG1`, `OUT` tại Code `0, 64, 127` | `gaw results/invbuf_waveforms_c0_c64_c127.raw` |
| **`pmos_cv.raw`** | Đặc tuyến $C(V_{cap})$ thật của PMOS vs NMOS MOSCAP | `gaw results/pmos_cv.raw` |
| **`dcdl_inl_vs_code.raw`** | Phân tách độ cong `inl_drv_ps`, `inl_buf_ps`, `inl_out_ps` theo Code | `gaw results/dcdl_inl_vs_code.raw` |
| **`jitter_noise_psd.raw`** | Phổ mật độ nhiễu BSIM4 (`Noise PSD`, `nV/√Hz`) `1 MHz → 50 GHz` | `gaw results/jitter_noise_psd.raw` |
| **`jitter_trnoise_500cycles.raw`** | Chuỗi độ rung Jitter (`Δt`, `fs`) qua 500 chu kỳ `TRNOISE` | `gaw results/jitter_trnoise_500cycles.raw` |
| **`monte_carlo_200runs.raw`** | DNL (`7→8, 63→64, 119→120`) và Range qua 3 góc PVT+MC (`tt/ss/ff_mm`) | `gaw results/monte_carlo_200runs.raw` |

---

## 5. Ghi chú kỹ thuật, Đánh đổi thiết kế & Hạn chế (Schematic Sign-off)

1. **Góc stress-test biên chéo `FF 125°C, 1.98V` (`|INL| = 0.732 LSB`):**
   - Trong 5 góc PVT chuẩn (`TT`, `SS 125°C/1.62V`, `FF −40°C/1.98V`, `FS`, `SF`), toàn bộ chỉ tiêu đều PASS (`|INL| ≤ 0.452 LSB`).
   - Khi mở rộng stress-test sang góc cực nóng + áp cao `FF 125°C, 1.98V`, $V_{th}$ của PMOS giảm mạnh làm dịch vùng chuyển tiếp $C(V)$ của PMOS MOSCAP, khiến cơ chế bù độ cong INL giữa `Inv_drv` và `Inv_buf` bị lệch nhẹ (`|INL| = 0.732 LSB > 0.50 LSB`); tuy nhiên `|DNL| = 0.143 LSB`, `Range = 62.86 ps` và `Monotonic = YES` vẫn đạt.
2. **Phương pháp đo Jitter trên Ngspice (`BSIM4 .noise + TRNOISE`):**
   - Script đo đầy đủ cả **4 nút nội bộ** (`MID0`, `STG1`, `MID1`, `OUT`) tại điểm xấu nhất **Code 127** (tải tụ nặng nhất, Slew Rate chậm nhất) ở cả `TT` (`45.91 fs`) và `SS 125°C/1.62V` (`57.81 fs`), với xung vào `40 ps` qua 2 tầng inverter định hình (`XIN_SHP0/1`) và tầng inverter tải thực ở ngõ ra.
   - *Giới hạn công cụ:* Vì Ngspice không có bộ giải nhiễu tuần hoàn `PSS/PNoise` như Cadence SpectreRF, phương pháp `.noise` tại $V_{DD}/2$ + `TRNOISE` là **xấp xỉ chuẩn tĩnh (quasi-static)** (bảo thủ với nhiễu nhiệt nhưng bỏ qua hiệu ứng gấp phổ *noise folding* của nhiễu $1/f$).
3. **Đánh đổi Năng lượng – Jitter – Mismatch (`1.33 → 2.59 pJ/cạnh`):**
   - Để đạt Jitter `< 60 fs rms` ($t_j \approx v_{n,\text{rms}} / \text{SR}$) và giữ mismatch `3σ` thấp theo định luật Pelgrom ($\sigma \propto 1/\sqrt{WL}$) trên tiến trình 130 nm, các tầng `Inv_drv (20/50 µm)` và `Inv_buf (18/45 µm)` cần kích thước lớn, dẫn đến năng lượng chuyển mạch cao hơn (Spec B để `TBD — ghi nhận`).
4. **Phạm vi Schematic Sign-off & Layout PEX:**
   - Các bảng ở mục 1 là kết quả **Schematic Sign-off** (chưa gồm ký sinh dây kim loại). Giai đoạn Layout full-custom đang được triển khai ở thư mục [`../layout/`](../layout/README.md); sau khi hoàn tất nối dây top-level và đạt **DRC = 0 / LVS PASS**, mạch sẽ được trích xuất **PEX (R+C)** để mô phỏng lại toàn bộ 128 mã và các góc PVT.

---

## 6. Tiến Độ Full-Custom Layout (`sky130A` — Magic & Netgen LVS)

Toàn bộ **11/11 khối con (24 subcell instances)** của mạch 7-bit DCDL đã hoàn thành thiết kế full-custom bằng **Magic 8.3**, đạt **`Full DRC = 0` lỗi** và **Netgen LVS `Circuits match uniquely`** so với netlist schematic trong `spice/`. Khối top-level **`dcdl_7bit_specB.mag`** hiện đạt diện tích **`93.925 × 76.805 µm = 7,213.9 µm²` (`0.0072 mm²`)**, đã hoàn tất bố trí 24 subcell, vòng nguồn `metal4` (`VDD`/`VSS`), hành lang `ptap` Guard Bar, 2 vòng clock đối xứng `MID0`/`MID1` (`metal4`), dây `STG1` và 3 đường LSB (`A2, A1, A0`), còn hoàn thiện nốt nhóm đường `T3..T15` và 11 port top-level trước khi chạy LVS/PEX toàn mạch.

![Minh họa Top-Level Full-Custom Layout](../layout/images/dcdl_7bit_specB_toplevel_layout.png)

![Floorplan tỷ lệ thực 7-bit DCDL](../layout/images/dcdl_7bit_specB_floorplan.png)

| Khối Layout (`../layout/mag/`) | Kích thước (`µm`) | Diện tích (`µm²`) | Full DRC | Netgen LVS |
| :--- | :---: | :---: | :---: | :---: |
| `inv_1x`, `nor2`, `nand2`, `buf_2x` | cao chuẩn `7.600` | `14.4 – 73.1` | `0` lỗi | **PASS** |
| **`decoder_4to15`** (66 cổng, 21 port) | `67.300 × 38.430` | `2,586.34` | `0` lỗi | **PASS** |
| `tg_cap_unit`, `inv_4_2` | cao chuẩn `7.600` | `14.44 / 15.20` | `0` lỗi | **PASS** |
| **`cap_bank_8x`** (28 linh kiện) | `17.155 × 7.600` | `130.38` | `0` lỗi | **PASS** |
| **`cap_bank_8x_lsb`** (32 linh kiện) | `19.625 × 7.600` | `149.15` | `0` lỗi | **PASS** |
| **`inv_drv`** (`P 50/N 20 µm, nf=20`) | `10.310 × 8.000` | `82.48` | `0` lỗi | **PASS** |
| **`inv_buf`** (`P 45/N 18 µm, nf=18`) | `9.610 × 8.000` | `76.88` | `0` lỗi | **PASS** |
| **`dcdl_7bit_specB`** *(Top-Level)* | `93.925 × 76.805` | `7,213.91` | *WIP* | *WIP (đang nối T3..T15)* |

Chi tiết từng cell, báo cáo LVS và lệnh mở Magic/chạy `./scripts/run_drc_lvs.sh` xem tại **[`../layout/README.md`](../layout/README.md)**.
