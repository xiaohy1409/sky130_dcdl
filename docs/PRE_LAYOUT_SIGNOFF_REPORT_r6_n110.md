# BÁO CÁO NGHIỆM THU PRE-LAYOUT SIGN-OFF (SPEC B)
## 7-bit Digitally Controlled Delay Line (DCDL) — SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)

- **Phiên bản đóng băng (Schematic Freeze):** `r6_n110` (2-Stage Balanced `4T + 3B` Shunt-Capacitor Inverter DCDL)
- **Mục đích:** Nghiệm thu Pre-Layout trình Mentor duyệt trước khi bước sang thiết kế Layout trên Magic/Netgen.
- **Trạng thái tổng thể:** **10/10 CHỈ TIÊU SPEC B ĐẠT — PASS 17/17 GÓC PVT (FULL 128 MÃ), 600/600 MẪU PVT + MONTE CARLO (`≥ 17.5σ`), JITTER `≤ 53.8 fs rms`, 0 LỖI ERC, 100% ĐẠT LƯỚI SẢN XUẤT `5 nm` SKY130.**

---

## 1. Kiến trúc & Thông số Transistor Đóng Băng (`r6_n110`)

Mạch giữ kiến trúc **2 tầng cân bằng (`Stage 0` + `Stage 1`)**, giải mã phân đoạn **`4T + 3B`** (4 bit MSB qua bộ giải mã ma trận 2D Row–Column `decoder_4to15`, 3 bit LSB nhị phân có buffer cân bằng), **100% unit-cell đồng nhất** (chỉ 1 mẫu unit-cell lặp lại 128 lần, **không** dùng `ΔW` bất đồng nhất và **không** làm lệch tỷ lệ Inverter):

| Khối mạch | Linh kiện (SKY130 `01v8`, `L = 0.15 µm`) | Kích thước đóng băng | Bội lưới `5 nm` | Ghi chú Layout |
| :--- | :--- | :---: | :---: | :--- |
| **`Inv_drv0 / Inv_drv1`** | `pfet_01v8` / `nfet_01v8` | `W = 50.0 µm (nf=50)` / `20.0 µm (nf=20)` | Đạt (`1.00 µm/ngón`) | Tỷ lệ `2.5 : 1` cân bằng Duty Cycle |
| **`Inv_buf0 / Inv_buf1`** | `pfet_01v8` / `nfet_01v8` | `W = 45.0 µm (nf=45)` / `18.0 µm (nf=18)` | Đạt (`1.00 µm/ngón`) | Tỷ lệ `2.5 : 1` cân bằng Duty Cycle |
| **Unit-Cell TG (`×128`)** | `nfet_01v8` (`MTGN`) / `pfet_01v8` (`MTGP`) | **`W_N = 1.10 µm`**, **`W_P = 2.25 µm`** (`nf=1`) | **Đạt (`50 nm` grid)** | TG bất đối xứng `2.05 : 1`, cùng `nf=1` thẳng chân |
| **Unit-Cell Cap (`×128`)** | `pfet_01v8` MOSCAP (`MCAP`) | **`W = 0.42 µm`** (`nf=1`) | **Đạt (`W_min` SKY130)** | Tụ biến dung tích lũy $C(V)$ bù độ cong INL |
| **`decoder_4to15`** | 2D Row–Column (`INV`, `NAND2`, `NOR2`) | 100% cổng 2 ngõ vào, đi dây thật 100% | Đạt | 16/16 mã kiểm chứng đúng tuyệt đối (`0 V / 1.8 V`) |

- **Schematic đã hoàn thiện đi dây thật 100% tín hiệu (0 lỗi ERC, portable trên cả máy thật & VM):**
  - Top-level: ``xschem/dcdl_7bit_specB.sch`` ([ảnh](schematics/dcdl_7bit_specB.png))
  - Decoder 4-to-15: ``xschem/decoder_4to15.sch`` ([ảnh](schematics/decoder_4to15.png))

---

## 2. Bảng Nghiệm Thu Tổng Hợp Theo Yêu Cầu Spec B

| STT | Thông số Spec B | Mục tiêu | Kết quả đo thực tế (`r6_n110`) | Biên an toàn (Margin) | Đánh giá |
| :-: | :--- | :---: | :---: | :---: | :-: |
| 1 | **Độ phân giải** | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | Đúng chuẩn | **PASS** |
| 2 | **Bước trễ lớn nhất (`Max step`, mọi PVT)** | `≤ 1.50 ps` | **`1.1010 ps`** *(SS 125°C, 1.62 V)* | Dư `0.40 ps` (`-26.6%`) | **PASS** |
| 3 | **Độ phân giải trung bình (`LSB`, TT)** | `≤ 1.00 ps` | **`0.7031 ps`** *(TT 27°C, 1.80 V)* | Dư `0.30 ps` (`-29.7%`) | **PASS** |
| 4 | **Max \|DNL\| (toàn bộ 17 góc PVT)** | `≤ 0.30 LSB` | **`0.0606 – 0.1116 LSB`** *(TT: `0.0766 LSB`)* | **Tốt hơn ~2.7×** | **PASS** |
| 5 | **Max \|INL\| (toàn bộ 17 góc PVT)** | `≤ 0.50 LSB` | **`0.1492 – 0.4921 LSB`** *(TT: `-0.1578 LSB`)* | **17/17 góc PASS** | **PASS** |
| 6 | **Tính đơn điệu (17 PVT + MC 3σ)** | `100%` | **`17/17 PVT` & `600/600` MC (`tt/ss/ff_mm`)** | **Lề tối thiểu `17.5σ`** | **PASS** |
| 7 | **Dải điều chỉnh ở góc nhanh nhất (`Range_min`)** | `≥ 45.0 ps` | **`65.57 ps`** *(FF −40°C, 1.98 V)* | Dư `+20.57 ps` (`+45.7%`) | **PASS** |
| 8 | **Dải điều chỉnh danh định (`Range_TT`)** | `≥ 64.3 ps` | **`89.30 ps`** *(TT 27°C, 1.80 V)* | Dư `+25.00 ps` (`+38.9%`) | **PASS** |
| 9 | **Jitter RMS (BSIM4 `.noise` & 500-cyc `TRNOISE`)** | `≤ 100 fs rms` | **`47.97 fs` (TT) / `53.79 fs` (SS 125°C)** *(AC: `67.8 / 62.6 fs`)* | Dư `~46%` dưới trần `100 fs` | **PASS** |
| 10 | **Năng lượng & Công suất (TT @ 1 GHz)** | `TBD (ghi nhận)` | **`E_rise = 1.53–2.72 pJ`**, **`E_cyc = 3.20–5.17 pJ`** (`3.20–5.17 mW`) | Ghi nhận *(SS c127: `4.37 mW`)* | **Đạt** |
| *Phụ* | **Intrinsic Delay `td(0)` (TT / 17 PVT)** | *Theo dõi* | **`149.21 ps`** (TT), `111.07 – 214.81 ps` (17 PVT) | Gọn, tỉ lệ biến thiên `1.93×` | **Tốt** |
| *Phụ* | **Duty-Cycle Distortion (`DCD @ 1 GHz`)** | *Theo dõi* | **`-12.95 ps` (`48.7%` TT)**, toàn 17 PVT: `47.1% – 51.6%` | Sạch, không méo xung clock | **Tốt** |

---

## 3. Phân tích 17 Góc PVT — Sắp Xếp Chặt Chẽ Từ Nhanh Nhất → Danh Định → Chậm Nhất

Bảng dưới tổng hợp đủ **17 góc PVT × 128 mã = 2.176 mô phỏng transient**, sắp xếp đơn điệu theo **tốc độ mạch tăng dần về độ trễ nội tại `td(0)`** (từ **Nhanh nhất `FF -40°C 1.98V`** → **Danh định `TT 27°C 1.80V`** → **Chậm nhất `SS 125°C 1.62V`**):

| Thứ tự | Góc PVT | Process | Temp | `VDD` | `td(0)` (ps) | `td(127)` (ps) | Range (ps) | Avg LSB (ps) | Max Step (ps) | Max \|DNL\| (LSB) | Peak INL (LSB) | `@Code` | Max DCD (ps) | Kết quả |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | **`FF_m40C_1p98V`** *(Nhanh nhất)* | FF | −40°C | 1.98 V | **111.07** | 176.65 | **65.57** | 0.5163 | 0.5510 | 0.0762 | −0.3317 | 25 | +2.66 | **PASS** |
| 2 | `FF_125C_1p98V` | FF | 125°C | 1.98 V | 119.29 | 196.70 | 77.41 | 0.6095 | 0.6660 | 0.1026 | −0.4539 | 27 | −8.86 | **PASS** |
| 3 | `FS_m40C_1p98V` | FS | −40°C | 1.98 V | 123.86 | 199.50 | 75.64 | 0.5956 | 0.6470 | 0.0862 | −0.3237 | 41 | −10.89 | **PASS** |
| 4 | `SF_m40C_1p98V` | SF | −40°C | 1.98 V | 126.02 | 199.25 | 73.23 | 0.5766 | 0.6200 | 0.0948 | −0.1840 | 19 | −3.64 | **PASS** |
| 5 | `SF_125C_1p98V` *(Đáy INL)* | SF | 125°C | 1.98 V | 136.79 | 227.25 | 90.45 | 0.7122 | 0.7520 | 0.0733 | **−0.4921** | 43 | −22.70 | **PASS** |
| 6 | `FS_125C_1p98V` | FS | 125°C | 1.98 V | 138.35 | 228.72 | 90.37 | 0.7116 | 0.7740 | 0.0949 | −0.2950 | 27 | −18.42 | **PASS** |
| 7 | `SS_m40C_1p98V` | SS | −40°C | 1.98 V | 143.29 | 227.83 | 84.54 | 0.6657 | 0.7110 | 0.0927 | −0.2971 | 41 | −9.43 | **PASS** |
| **8** | **`TT_27C_1p80V`** *(Danh định)* | **TT** | **27°C** | **1.80 V** | **149.21** | **238.51** | **89.30** | **0.7031** | **0.7570** | **0.0766** | **−0.1578** | **25** | **−12.95** | **PASS** |
| 9 | `FF_m40C_1p62V` | FF | −40°C | 1.62 V | 151.55 | 230.96 | 79.41 | 0.6253 | 0.6850 | 0.0956 | −0.1492 | 33 | +10.84 | **PASS** |
| 10 | `FF_125C_1p62V` *(Đỉnh +INL)* | FF | 125°C | 1.62 V | 154.53 | 246.96 | 92.43 | 0.7278 | 0.8090 | **0.1116** | **+0.4660** | 76 | −4.51 | **PASS** |
| 11 | `SS_125C_1p98V` | SS | 125°C | 1.98 V | 160.22 | 265.45 | 105.23 | 0.8286 | 0.8780 | 0.0864 | −0.4525 | 33 | −29.36 | **PASS** |
| 12 | `FS_m40C_1p62V` | FS | −40°C | 1.62 V | 174.53 | 269.07 | 94.54 | 0.7444 | 0.8020 | 0.0774 | +0.1763 | 94 | +4.84 | **PASS** |
| 13 | `SF_m40C_1p62V` | SF | −40°C | 1.62 V | 179.25 | 270.37 | 91.12 | 0.7175 | 0.7790 | 0.0857 | −0.1576 | 24 | +16.00 | **PASS** |
| 14 | `SF_125C_1p62V` | SF | 125°C | 1.62 V | 179.79 | 288.31 | 108.52 | 0.8545 | 0.9290 | 0.0872 | +0.2782 | 86 | −19.13 | **PASS** |
| 15 | `FS_125C_1p62V` | FS | 125°C | 1.62 V | 183.74 | 295.42 | 111.68 | 0.8794 | 0.9730 | 0.1065 | +0.4092 | 76 | −16.78 | **PASS** |
| 16 | `SS_m40C_1p62V` | SS | −40°C | 1.62 V | 207.95 | 316.20 | 108.25 | 0.8524 | 0.9040 | 0.0606 | −0.2314 | 33 | +14.12 | **PASS** |
| 17 | **`SS_125C_1p62V`** *(Chậm nhất)* | SS | 125°C | 1.62 V | **214.81** | 343.85 | **129.04** | 1.0161 | **1.1010** | 0.0836 | +0.2900 | 78 | −27.82 | **PASS** |

### Quy luật vật lý rõ ràng theo PVT (dùng giải thích trực tiếp với Mentor):
1. **Quy luật Thời gian trễ & Dải điều chỉnh (`Fast → Slow`):**
   - Toàn bộ các góc áp cao `1.98 V` nằm nhóm nhanh (hạng 1–7, `td(0) = 111.1 – 143.3 ps`, `Range = 65.6 – 90.5 ps`), góc danh định `TT 27°C 1.80 V` nằm đúng tâm (hạng 8, `td(0) = 149.2 ps`, `Range = 89.3 ps`), và toàn bộ nhóm áp thấp `1.62 V` nằm nhóm chậm (hạng 9–17, `td(0) = 151.6 – 214.8 ps`, `Range = 79.4 – 129.0 ps`).
   - Biến thiên `Slow / Fast` rất đồng nhất: `td(0)` tăng `1.93×` (`111.1 → 214.8 ps`), `Range` tăng `1.97×` (`65.6 → 129.0 ps`), và `Max Step` tăng đúng `2.00×` (`0.551 → 1.101 ps`, vẫn thấp xa mức `1.50 ps`).
2. **Quy luật Điện áp nguồn (`VDD`) quyết định dấu INL:**
   - Ở **`VDD = 1.98 V`**, mọi góc đều có `Peak INL` **âm** (`−0.184` tới `−0.492 LSB`, đạt đỉnh sớm ở vùng code `19–43`) do độ dốc dòng xả của `Inv_drv` tăng mạnh hơn tốc độ giảm điện trở $R_{\text{on}}$ của TG.
   - Ở **`VDD = 1.62 V`**, độ cong đảo chiều sang **dương** ở nhiệt độ cao (`+0.278` tới `+0.466 LSB`, đạt đỉnh ở code `76–86`). Nhờ chọn TG bất đối xứng `1.10 / 2.25 µm`, tâm đường cong INL được căn chính giữa `0`, khóa chặt toàn bộ biên độ đỉnh–đỉnh `0.958 LSB` vào trong cửa sổ `±0.50 LSB` (`[-0.492, +0.466] LSB`).
3. **Quy luật Nhiệt độ (`−40°C → 125°C`):**
   - Khi tăng nhiệt độ từ `−40°C` lên `125°C`, độ linh động hạt tải giảm ($\mu \propto T^{-1.5}$) làm trễ tăng `~7–10%` và `Range` mở rộng `~18–20%`, đồng thời `DCD` dịch nhẹ về phía âm (do độ suy giảm $\mu_p$ của PMOS nhạy nhiệt hơn NMOS nhẹ). Dù vậy ở góc xấu nhất `SS 125°C 1.98V`, `DCD` chỉ `−29.36 ps` (`47.1%` tại `1 GHz`).
4. **Tính miễn nhiễm của `DNL` theo PVT:**
   - Nhờ kiến trúc phân đoạn `4T + 3B` và **100% unit-cell giống hệt nhau**, `Max |DNL|` gần như **phẳng và bất biến qua cả 17 góc PVT** (`0.0606 – 0.1116 LSB`, biên an toàn gần **3×** so với `0.30 LSB`).

- **Biểu đồ PVT (xem kèm):**
  - Xu hướng 17 góc Fast → Slow: [pvt17_fast_to_slow_trends.png](../results/plots/pvt_17/pvt17_fast_to_slow_trends.png)
  - Đường cong Delay / DNL / INL theo 128 mã: [pvt17_curves_delay_dnl_inl.png](../results/plots/pvt_17/pvt17_curves_delay_dnl_inl.png)

---

## 4. Kiểm chứng PVT + Monte Carlo Mismatch (`N = 600 mẫu`, 3 Góc Fast → Typical → Slow)

Sử dụng thư viện mismatch chính thức SKY130 (`ff_mm`, `tt_mm`, `ss_mm`, mỗi góc `N = 200` mẫu độc lập) kiểm tra tại 3 biên chuyển lớn dễ mất đơn điệu nhất của cấu trúc `4T + 3B` (`7→8`, `63→64`, `119→120`):

| Góc PVT + MC (Fast → Slow) | Số mẫu | Range `μ ± 3σ` (ps) | Avg LSB `μ` (ps) | Worst `3σ` DNL thuần | Worst `\|μ\| + 3σ` DNL | Min `3σ` DNL | Biên đơn điệu | Yield | Trạng thái |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`FF_MM` (−40°C, 1.98 V)** *(Nhanh)* | 200 | `65.70 ± 0.46` | `0.5173` | `0.1599 LSB` | `0.2249 LSB` | `−0.2249 LSB` | **`17.5σ`** | **`200/200`** | **PASS** |
| **`TT_MM` (27°C, 1.80 V)** *(Danh định)* | 200 | `89.29 ± 0.77` | `0.7031` | `0.1257 LSB` | `0.1598 LSB` | `−0.1598 LSB` | **`23.0σ`** | **`200/200`** | **PASS** |
| **`SS_MM` (125°C, 1.62 V)** *(Chậm)* | 200 | `129.06 ± 1.31` | `1.0162` | `0.1314 LSB` | `0.1519 LSB` | `−0.1128 LSB` | **`23.3σ`** | **`200/200`** | **PASS** |
| **Tổng cộng** | **600** | — | — | **`≤ 0.160 LSB`** | **`≤ 0.225 LSB`** | **`≥ −0.225 LSB`** | **`≥ 17.5σ`** | **`600/600 (100%)`** | **PASS** |

- **Quy luật mismatch theo PVT:** Ở góc nhanh `FF_MM` (`1.98 V`, `LSB = 0.517 ps`), độ lệch tương đối `σ_DNL / LSB` lớn nhất (`|μ|+3σ = 0.225 LSB`, vẫn thấp xa ngưỡng `0.30 LSB` và cách điểm mất đơn điệu `-1.0 LSB` tới **`17.5σ`**). Khi chuyển sang `TT_MM` và `SS_MM`, `LSB` lớn hơn nên biên an toàn đơn điệu tăng lên **`23.0σ – 23.3σ`**.
- **Biểu đồ Histogram 3×3:** [monte_carlo_histograms.png](../results/plots/monte_carlo_histograms.png) | **Bảng chi tiết:** [monte_carlo_summary.txt](../results/reports/monte_carlo_summary.txt)

---

## 5. Kiểm chứng Jitter (BSIM4 `.noise` + 500-Cycle `TRNOISE`) & Năng Lượng

Đo đồng thời bằng 2 phương pháp độc lập: (1) tích phân phổ nhiễu BSIM4 `.noise` (`1 MHz → 50 GHz`) trên cả 4 nút nội bộ (`MID0`, `STG1`, `MID1`, `OUT`), và (2) mô phỏng nhiễu quá độ miền thời gian Gaussian `TRNOISE` (500 chu kỳ clock):

| Chế độ đo (Fast/Low-Load → Slow/Full-Load) | Delay trung bình (ps) | `AC Jitter` BSIM4 (fs) | `TRNOISE Jitter` RMS (fs) | Peak-to-Peak (fs) | `E_rise` (fJ) | `E_cycle` / `P @ 1GHz` | Spec `≤ 100 fs` |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`TT` (27°C, 1.80 V) — Code 0** *(401 chu kỳ)* | `149.15` | `43.02` | **`32.08`** | `190.2` | `1529.2` | `3.20 pJ` (`3.20 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 64** *(500 chu kỳ)* | `194.18` | `55.28` | **`40.48`** | `234.7` | `2128.1` | `4.19 pJ` (`4.19 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 127** *(500 chu kỳ)* | `238.31` | `67.77` | **`47.97`** | `285.4` | `2719.4` | `5.17 pJ` (`5.17 mW`) | **PASS** |
| **`SS` (125°C, 1.62 V) — Code 127** *(500 chu kỳ)* | `343.34` | `62.57` | **`53.79`** | `355.6` | `2218.0` | `4.37 pJ` (`4.37 mW`) | **PASS** |

- **Xu hướng vật lý:** Khi tăng mã từ `Code 0 → 127`, tải tụ nút `MID` tăng làm Slew Rate giảm (`32.34 → 16.31 V/ns` ở TT) nên Jitter tăng dần (`32.1 → 48.0 fs` ở TT, và `53.8 fs` ở góc xấu nhất `SS 125°C`). Mọi chế độ đều **đạt dư ~46% margin dưới trần `100 fs rms`**.
- **Biểu đồ PSD + Histogram:** [jitter_noise_psd_and_hist.png](../results/plots/jitter_noise_psd_and_hist.png) | **Bảng chi tiết:** [jitter_energy_summary.txt](../results/reports/jitter_energy_summary.txt)

---

## 6. Kết Luận Đóng Băng Schematic (Checklist Trình Mentor Thứ 5)

- [x] **10/10 chỉ tiêu Spec B ĐẠT** trên bản schematic Xschem đã xuất netlist trực tiếp (`tb_dcdl_7bit_specB.spice`).
- [x] **17/17 góc PVT × 128 mã PASS toàn diện** (`Max Step ≤ 1.101 ps`, `Max |DNL| ≤ 0.112 LSB`, `Worst |INL| = 0.492 LSB`, `Range = 65.6–129.0 ps`, `100%` đơn điệu).
- [x] **600/600 mẫu PVT + MC Mismatch PASS** (`100%` đơn điệu, biên an toàn `≥ 17.5σ`, `|μ|+3σ DNL ≤ 0.225 LSB`).
- [x] **Jitter & Energy PASS với margin lớn** (`TRNOISE = 48.0 fs` TT / `53.8 fs` SS `≤ 100 fs`; `P = 3.20–5.17 mW @ 1 GHz`).
- [x] **Sẵn sàng cho Layout trên SKY130:** 100% kích thước tròn lưới `5 nm`, 100% unit-cell đồng nhất, Duty Cycle sạch (`48.7%` TT), schematic đi dây thật 100% tín hiệu (`0` lỗi ERC), và file cấu hình `xschemrc` chạy portable trên mọi máy ảo.

> **Đề xuất:** **Đóng băng schematic `r6_n110`** để trình Mentor duyệt vào Thứ 5. Sau khi Mentor thông qua, chuyển thẳng sang vẽ Layout trên Magic + LVS Netgen + mô phỏng hậu trích xuất ký sinh (Post-Layout PEX).
