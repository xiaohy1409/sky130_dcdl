# BÁO CÁO NGHIỆM THU PRE-LAYOUT SIGN-OFF (SPEC B — BẢN ĐÓNG BĂNG CUỐI `r7_even_nf`)
## 7-bit Digitally Controlled Delay Line (DCDL) — SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)

- **Phiên bản đóng băng (Final Schematic Freeze):** **`r7_even_nf`** (2-Stage Balanced `4T + 3B` Asymmetric-TG + PMOS MOSCAP DCDL, **100% cùng `nf` chẵn** cho Layout)
- **Mục đích:** Nghiệm thu Pre-Layout toàn diện trình Mentor duyệt trước khi chuyển sang Layout trên Magic/Netgen.
- **Trạng thái tổng thể:** **10/10 CHỈ TIÊU SPEC B ĐẠT — PASS 17/17 GÓC PVT (FULL 128 MÃ, `INL ∈ [-0.469, +0.467] LSB`, `Avg LSB < 1.00 ps` TẠI MỌI GÓC), 600/600 MẪU PVT + MONTE CARLO (`≥ 19.7σ`), 500/500 CHU KỲ `TRNOISE` JITTER `≤ 56.8 fs rms`, 0 LỖI ERC, 100% TRÒN LƯỚI `5 nm` & CÙNG `nf` CHẴN.**

---

## 1. Kiến trúc & Thông số Transistor Đóng Băng (`r7_even_nf`)

Toàn bộ các tầng Inverter đều được chuẩn hóa về **cùng số ngón (`nf`) chẵn giữa PMOS và NMOS** để bề ngang khớp nhau 100% khi vẽ Layout, không dư diện tích, giảm tụ ký sinh biên cực Drain, đồng thời **100% unit-cell đồng nhất** (1 mẫu duy nhất lặp lại 128 lần, không dùng `ΔW` bất đồng nhất):

| Khối mạch | Linh kiện (SKY130 `01v8`, `L = 0.15 µm`) | Kích thước đóng băng (`W / nf`) | `W_finger` (lưới `5 nm`) | Ghi chú Layout |
| :--- | :--- | :---: | :---: | :--- |
| **`Inv_drv0 / Inv_drv1`** | `pfet_01v8` / `nfet_01v8` | **`50.0 µm (nf=20)` / `20.0 µm (nf=20)`** | `2.50 µm` / `1.00 µm` | **Cùng `nf = 20` chẵn**, tỷ lệ `2.5 : 1` |
| **`Inv_buf0 / Inv_buf1`** | `pfet_01v8` / `nfet_01v8` | **`45.0 µm (nf=18)` / `18.0 µm (nf=18)`** | `2.50 µm` / `1.00 µm` | **Cùng `nf = 18` chẵn** (bỏ `nf=45` lẻ) |
| **Unit-Cell TG (`×128`)** | `nfet_01v8` (`MTGN`) / `pfet_01v8` (`MTGP`) | **`W_N = 1.15 µm (nf=1)`**, **`W_P = 2.10 µm (nf=1)`** | `1.15 µm` / `2.10 µm` | **100% lưới `50 nm`**, TG bất đối xứng `1.83 : 1` |
| **Unit-Cell Cap (`×128`)** | `pfet_01v8` MOSCAP (`MCAP`) | **`W = 0.42 µm (nf=1)`** | `0.42 µm` (`W_min`) | Tụ biến dung PMOS bù độ cong INL |
| **Inv nội `cap_bank` (`×36`)** | `pfet_01v8` / `nfet_01v8` | **`4.0 µm (nf=2)` / `2.0 µm (nf=2)`** | `2.00 µm` / `1.00 µm` | **Cùng `nf = 2` chẵn** |
| **`inv_1x` (`×50`)** | `pfet_01v8` / `nfet_01v8` | **`16.0 µm (nf=8)` / `8.0 µm (nf=8)`** | `2.00 µm` / `1.00 µm` | **Cùng `nf = 8` chẵn** (đã LVS PASS Magic `5.5×6.9 µm`) |
| **`nand2` (`×17`) / `nor2` (`×5`)** | 2D Row–Column `decoder_4to15` | `nand2: 8/8u (nf=8)` · `nor2: 2u (nf=2) / 0.5u (nf=1)` | Đạt lưới `5 nm` | 100% đi dây thật, 16/16 mã đúng tuyệt đối |

- **Schematic đi dây thật 100% tín hiệu (0 lỗi ERC, portable trên máy thật & VM):**
  - Top-level: `spec_b_work/xschem/dcdl_7bit_specB.sch` ([ảnh](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/slide_schematics/dcdl_7bit_top_wired.png))
  - Decoder 4-to-15: `spec_b_work/xschem/decoder_4to15.sch` ([ảnh](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/slide_schematics/decoder_4to15_wired.png))

---

## 2. Bảng Nghiệm Thu Tổng Hợp Theo Yêu Cầu Spec B (`r7_even_nf`)

| STT | Thông số Spec B | Mục tiêu | Kết quả đo thực tế (`r7_even_nf`) | Biên an toàn (Margin) | Đánh giá |
| :-: | :--- | :---: | :---: | :---: | :-: |
| 1 | **Độ phân giải** | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | Đúng chuẩn | **PASS** |
| 2 | **Bước trễ lớn nhất (`Max step`, mọi PVT)** | `≤ 1.50 ps` | **`1.0810 ps`** *(SS 125°C, 1.62 V)* | Dư `0.42 ps` (`-27.9%`) | **PASS** |
| 3 | **Độ phân giải trung bình (`LSB`, TT / mọi PVT)** | `≤ 1.00 ps` (TT) | **`0.6865 ps` (TT)** · **`0.4989 – 0.9976 ps` (cả 17 PVT!)** | **Đạt `< 1.00 ps` mọi PVT!** | **PASS** |
| 4 | **Max \|DNL\| (toàn bộ 17 góc PVT)** | `≤ 0.30 LSB` | **`0.0654 – 0.1154 LSB`** *(TT: `0.0822 LSB`)* | **Tốt hơn ~2.6×** | **PASS** |
| 5 | **Max \|INL\| (toàn bộ 17 góc PVT)** | `≤ 0.50 LSB` | **`0.1409 – 0.4689 LSB`** *(cân tâm `[-0.469, +0.467]`)* | **17/17 PASS, dư `0.031 LSB` 2 đầu** | **PASS** |
| 6 | **Tính đơn điệu (17 PVT + MC 3σ)** | `100%` | **`17/17 PVT` & `600/600` MC (`ff/tt/ss_mm`)** | **Lề tối thiểu `19.7σ`** | **PASS** |
| 7 | **Dải điều chỉnh ở góc nhanh nhất (`Range_min`)** | `≥ 45.0 ps` | **`63.36 ps`** *(FF −40°C, 1.98 V)* | Dư `+18.36 ps` (`+40.8%`) | **PASS** |
| 8 | **Dải điều chỉnh danh định (`Range_TT`)** | `≥ 64.3 ps` | **`87.19 ps`** *(TT 27°C, 1.80 V)* | Dư `+22.89 ps` (`+35.6%`) | **PASS** |
| 9 | **Jitter RMS (BSIM4 `.noise` & 500-cyc `TRNOISE`)** | `≤ 100 fs rms` | **`46.38 fs` (TT) / `56.82 fs` (SS 125°C)** *(AC: `68.2 / 59.0 fs`)* | Dư `~43%` dưới trần `100 fs` | **PASS** |
| 10 | **Năng lượng & Công suất (TT @ 1 GHz)** | `TBD (ghi nhận)` | **`E_rise = 1.48–2.66 pJ`**, **`E_cyc = 3.15–5.07 pJ`** (`3.15–5.07 mW`) | Ghi nhận *(SS c127: `4.29 mW`)* | **Đạt** |
| *Phụ* | **Intrinsic Delay `td(0)` (TT / 17 PVT)** | *Theo dõi* | **`145.60 ps`** (TT), `106.32 – 210.36 ps` (17 PVT) | Nhanh, tỉ lệ biến thiên `1.98×` | **Tốt** |
| *Phụ* | **Duty-Cycle Distortion (`DCD @ 1 GHz`)** | *Theo dõi* | **`-13.25 ps` (`48.7%` TT)**, toàn 17 PVT: `47.1% – 51.4%` | Sạch, không méo xung clock | **Tốt** |

---

## 3. Phân tích 17 Góc PVT — Sắp Xếp Chặt Chẽ Từ Nhanh Nhất → Danh Định → Chậm Nhất

Bảng dưới tổng hợp **17 góc PVT × 128 mã = 2.176 mô phỏng transient** chạy trực tiếp trên netlist `r7_even_nf` vừa xuất từ Xschem, sắp xếp nghiêm ngặt từ **Nhanh nhất (`FF -40°C 1.98V`) → Danh định (`TT 27°C 1.80V`) → Chậm nhất (`SS 125°C 1.62V`)**:

| Thứ tự | Góc PVT | Process | Temp | `VDD` | `td(0)` (ps) | `td(127)` (ps) | Range (ps) | Avg LSB (ps) | Max Step (ps) | Max \|DNL\| (LSB) | Peak INL (LSB) | `@Code` | Max DCD (ps) | Kết quả |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | **`FF_m40C_1p98V`** *(Nhanh nhất)* | FF | −40°C | 1.98 V | **106.32** | 169.68 | **63.36** | 0.4989 | 0.5480 | 0.0984 | −0.3535 | 33 | −4.52 | **PASS** |
| 2 | `FF_125C_1p98V` | FF | 125°C | 1.98 V | 118.48 | 193.27 | 74.79 | 0.5889 | 0.6350 | 0.1034 | −0.4293 | 25 | −3.53 | **PASS** |
| 3 | `FS_m40C_1p98V` | FS | −40°C | 1.98 V | 119.90 | 193.36 | 73.46 | 0.5784 | 0.6180 | 0.0855 | −0.3584 | 33 | −13.32 | **PASS** |
| 4 | `SF_m40C_1p98V` | SF | −40°C | 1.98 V | 121.69 | 193.29 | 71.60 | 0.5637 | 0.6000 | 0.0740 | −0.2065 | 33 | −6.05 | **PASS** |
| 5 | `SF_125C_1p98V` *(Đáy −INL)* | SF | 125°C | 1.98 V | 134.67 | 222.51 | 87.84 | 0.6917 | 0.7280 | 0.0762 | **−0.4689** | 33 | −19.57 | **PASS** |
| 6 | `FS_125C_1p98V` | FS | 125°C | 1.98 V | 136.11 | 223.28 | 87.17 | 0.6864 | 0.7410 | 0.0923 | −0.3141 | 27 | −16.18 | **PASS** |
| 7 | `SS_m40C_1p98V` | SS | −40°C | 1.98 V | 138.62 | 221.46 | 82.85 | 0.6523 | 0.6950 | 0.0680 | −0.3115 | 33 | −12.96 | **PASS** |
| **8** | **`TT_27C_1p80V`** *(Danh định)* | **TT** | **27°C** | **1.80 V** | **145.60** | **232.79** | **87.19** | **0.6865** | **0.7430** | **0.0822** | **−0.1444** | **17** | **−13.25** | **PASS** |
| 9 | `FF_m40C_1p62V` | FF | −40°C | 1.62 V | 145.96 | 223.63 | 77.67 | 0.6116 | 0.6750 | 0.1036 | −0.2015 | 33 | +6.82 | **PASS** |
| 10 | `FF_125C_1p62V` *(Đỉnh +INL)* | FF | 125°C | 1.62 V | 153.12 | 242.61 | 89.49 | 0.7047 | 0.7860 | **0.1154** | **+0.4674** | 76 | +1.00 | **PASS** |
| 11 | `SS_125C_1p98V` | SS | 125°C | 1.98 V | 156.54 | 258.71 | 102.17 | 0.8045 | 0.8490 | 0.0765 | −0.4512 | 41 | −29.00 | **PASS** |
| 12 | `FS_m40C_1p62V` | FS | −40°C | 1.62 V | 169.74 | 262.84 | 93.10 | 0.7331 | 0.7810 | 0.0654 | −0.1691 | 25 | −5.28 | **PASS** |
| 13 | `SF_m40C_1p62V` | SF | −40°C | 1.62 V | 174.58 | 265.08 | 90.51 | 0.7126 | 0.7750 | 0.0875 | −0.1409 | 27 | +14.02 | **PASS** |
| 14 | `SF_125C_1p62V` | SF | 125°C | 1.62 V | 177.16 | 283.49 | 106.33 | 0.8373 | 0.9070 | 0.0833 | +0.3002 | 78 | −15.60 | **PASS** |
| 15 | `FS_125C_1p62V` | FS | 125°C | 1.62 V | 180.66 | 288.98 | 108.32 | 0.8529 | 0.9420 | 0.1044 | +0.4052 | 76 | −15.50 | **PASS** |
| 16 | `SS_m40C_1p62V` | SS | −40°C | 1.62 V | 202.62 | 310.67 | 108.04 | 0.8507 | 0.9070 | 0.0661 | −0.2700 | 33 | +11.77 | **PASS** |
| 17 | **`SS_125C_1p62V`** *(Chậm nhất)* | SS | 125°C | 1.62 V | **210.36** | 337.06 | **126.70** | **0.9976** | **1.0810** | 0.0836 | +0.2659 | 78 | −28.67 | **PASS** |

### Quy luật vật lý rõ ràng theo PVT (Fast → Typical → Slow):
1. **Quy luật Trễ & Dải điều chỉnh:** Nhóm áp cao `1.98 V` nằm trọn ở nửa nhanh (hạng 1–7, `td0 = 106.3 – 138.6 ps`), `TT 27°C 1.80 V` đứng đúng chính giữa (hạng 8, `td0 = 145.6 ps`), nhóm áp thấp `1.62 V` nằm ở nửa chậm (hạng 9–17, `td0 = 146.0 – 210.4 ps`). Tỷ lệ `Slow / Fast` cực kỳ đồng đều (`~1.98×` cho cả `td0`, `Range` và `Max Step`).
2. **Quy luật Điện áp (`VDD`) quyết định dấu INL:** `1.98 V` cho INL âm (`−0.207` tới `−0.469 LSB`, đỉnh sớm vùng code `25–41`); `1.62 V / 125°C` đảo dấu sang dương (`+0.266` tới `+0.467 LSB`, đỉnh muộn vùng code `76–78`). Với `TG 1.15 / 2.10 µm` + `nf` chẵn, tổng biên độ đỉnh–đỉnh `P2P` co lại chỉ còn **`0.9363 LSB`** và căn tâm gần như tuyệt đối (`+0.4674` vs `−0.4689`, lệch tâm chỉ `0.0008 LSB`!).
3. **Quy luật Nhiệt độ (`−40°C → 125°C`):** Nhiệt độ tăng làm giảm độ linh động hạt tải ($\mu \propto T^{-1.5}$) khiến `Range` mở rộng `~18%` nhưng `Avg LSB` ngay tại góc chậm nhất `SS 125°C 1.62 V` vẫn đạt **`0.9976 ps < 1.00 ps`**!
4. **Độ phẳng `DNL` bất biến theo PVT:** `Max |DNL|` giữ chặt trong **`0.0654 – 0.1154 LSB`** trên cả 17 góc nhờ cấu trúc `4T + 3B` và 100% unit-cell giống hệt nhau.

- **Biểu đồ PVT:** [pvt17_fast_to_slow_trends.png](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/pvt_17/pvt17_fast_to_slow_trends.png) | [pvt17_curves_delay_dnl_inl.png](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/pvt_17/pvt17_curves_delay_dnl_inl.png)

---

## 4. Kiểm chứng PVT + Monte Carlo Mismatch (`N = 600 mẫu`, 3 Góc Fast → Typical → Slow)

| Góc PVT + MC (Fast → Slow) | Số mẫu | Range `μ ± 3σ` (ps) | Avg LSB `μ` (ps) | Worst `3σ` DNL thuần | Worst `\|μ\| + 3σ` DNL | Min `3σ` DNL | Biên đơn điệu | Yield | Trạng thái |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`FF_MM` (−40°C, 1.98 V)** *(Nhanh)* | 200 | `63.50 ± 0.42` | `0.5000` | `0.1465 LSB` | `0.1865 LSB` | `−0.1865 LSB` | **`19.7σ`** | **`200/200`** | **PASS** |
| **`TT_MM` (27°C, 1.80 V)** *(Danh định)* | 200 | `87.16 ± 0.77` | `0.6863` | `0.1165 LSB` | `0.1582 LSB` | `−0.1582 LSB` | **`24.7σ`** | **`200/200`** | **PASS** |
| **`SS_MM` (125°C, 1.62 V)** *(Chậm)* | 200 | `126.71 ± 1.20` | `0.9977` | `0.1408 LSB` | `0.1574 LSB` | `−0.1242 LSB` | **`21.7σ`** | **`200/200`** | **PASS** |
| **Tổng cộng** | **600** | — | **`≤ 0.998 ps`** | **`≤ 0.147 LSB`** | **`≤ 0.187 LSB`** | **`≥ −0.187 LSB`** | **`≥ 19.7σ`** | **`600/600 (100%)`** | **PASS** |

- **Biểu đồ Histogram 3×3:** [monte_carlo_histograms.png](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/monte_carlo_histograms.png) | **Bảng chi tiết:** [monte_carlo_summary.txt](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/monte_carlo_summary.txt)

---

## 5. Kiểm chứng Jitter (BSIM4 `.noise` + Đủ 500/500 Chu Kỳ `TRNOISE`) & Năng Lượng

| Chế độ đo (Low-Load → Full-Load / Slow) | Delay trung bình (ps) | `AC Jitter` BSIM4 (fs) | `TRNOISE Jitter` (500/500 cyc, fs) | Peak-to-Peak (fs) | `E_rise` (fJ) | `E_cycle` / `P @ 1GHz` | Spec `≤ 100 fs` |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`TT` (27°C, 1.80 V) — Code 0** | `145.54` | `43.73` | **`31.17`** | `191.5` | `1482.0` | `3.15 pJ` (`3.15 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 64** | `189.49` | `55.82` | **`35.54`** | `215.4` | `2072.8` | `4.12 pJ` (`4.12 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 127** | `232.66` | `68.16` | **`46.38`** | `273.3` | `2656.3` | `5.07 pJ` (`5.07 mW`) | **PASS** |
| **`SS` (125°C, 1.62 V) — Code 127** | `336.75` | `58.97` | **`56.82`** | `366.9` | `2173.8` | `4.29 pJ` (`4.29 mW`) | **PASS** |

- **Biểu đồ PSD + Histogram:** [jitter_noise_psd_and_hist.png](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/jitter_noise_psd_and_hist.png) | **Bảng chi tiết:** [jitter_energy_summary.txt](file:///home/xiaohi/Projects/sky130_dcdl/spec_b_work/results/jitter_energy_summary.txt)

---

## 6. Kết Luận Đóng Băng Schematic (`r7_even_nf`) & Ước Tính Diện Tích Layout

- [x] **10/10 chỉ tiêu Spec B ĐẠT — 17/17 PVT PASS** (`Worst |INL| = 0.4689 LSB`, `Max |DNL| = 0.1154 LSB`, `Max Step = 1.0810 ps`, `Avg LSB < 1.00 ps` trên cả 17 góc).
- [x] **600/600 mẫu PVT + MC PASS** (`100%` đơn điệu, lề an toàn `≥ 19.7σ`, `|μ|+3σ DNL ≤ 0.1865 LSB`).
- [x] **500/500 chu kỳ `TRNOISE` Jitter PASS** trên cả 4 chế độ (`46.38 fs` TT / `56.82 fs` SS 125°C `≤ 100 fs`).
- [x] **Tối ưu 100% cho Layout SKY130A:** 100% cùng `nf` chẵn (`20/20`, `18/18`, `8/8`, `2/2`), 100% unit-cell đồng nhất tròn lưới `5 nm`, ước tính tổng diện tích macro hoàn chỉnh **`~7,500 – 9,000 µm²` (`~120 × 70 µm ≈ 0.008 mm²`)**, sẵn sàng đóng băng trình Mentor thứ 5 để chuyển sang Magic Layout + LVS + PEX.
