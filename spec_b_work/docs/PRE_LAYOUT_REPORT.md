# Báo Cáo Kết Quả Mô Phỏng Pre-Layout — 7-bit DCDL (Spec B)

Mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên tiến trình **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**.

Tài liệu này tổng hợp toàn bộ kết quả mô phỏng **Pre-Layout (Schematic)** gồm **17 góc PVT (đủ 128 mã/góc)**, **600 mẫu PVT + Monte Carlo Mismatch** và **Jitter (`BSIM4 .noise` + `500` chu kỳ `TRNOISE`) / Năng lượng**.

---

## 1. Kiến trúc & Thông số Transistor

Toàn bộ các tầng inverter dùng **cùng số ngón (`nf`) chẵn giữa PMOS và NMOS** để bề ngang khớp nhau khi vẽ layout, đồng thời dùng **100% unit-cell đồng nhất** tròn lưới `5 nm`:

| Khối mạch | Linh kiện (SKY130 `01v8`, `L = 0.15 µm`) | Kích thước (`W / nf`) | `W_finger` | Ghi chú |
| :--- | :--- | :---: | :---: | :--- |
| **`Inv_drv0 / Inv_drv1`** | `pfet_01v8` / `nfet_01v8` | `50.0 µm (nf=20)` / `20.0 µm (nf=20)` | `2.50 µm` / `1.00 µm` | Tỷ lệ `2.5 : 1` |
| **`Inv_buf0 / Inv_buf1`** | `pfet_01v8` / `nfet_01v8` | `45.0 µm (nf=18)` / `18.0 µm (nf=18)` | `2.50 µm` / `1.00 µm` | Cùng `nf = 18` |
| **Unit-Cell TG (`×128`)** | `nfet_01v8` (`MTGN`) / `pfet_01v8` (`MTGP`) | `W_N = 1.15 µm (nf=1)`, `W_P = 2.10 µm (nf=1)` | `1.15 µm` / `2.10 µm` | TG bất đối xứng `1.83 : 1` |
| **Unit-Cell Cap (`×128`)** | `pfet_01v8` MOSCAP (`MCAP`) | `W = 0.42 µm (nf=1)` | `0.42 µm` (`W_min`) | Tụ biến dung PMOS bù INL |
| **Inv nội `cap_bank` (`×36`)** | `pfet_01v8` / `nfet_01v8` | `4.0 µm (nf=2)` / `2.0 µm (nf=2)` | `2.00 µm` / `1.00 µm` | Cùng `nf = 2` |
| **`inv_1x` (`×50`)** | `pfet_01v8` / `nfet_01v8` | `16.0 µm (nf=8)` / `8.0 µm (nf=8)` | `2.00 µm` / `1.00 µm` | Layout `5.05 × 7.60 µm` |
| **`nand2` (`×17`) / `nor2` (`×5`)** | 2D `decoder_4to15` | `nand2: 8/8u (nf=8)` · `nor2: 2u (nf=2) / 0.5u (nf=1)` | Đạt lưới `5 nm` | Giải mã đủ 16/16 mã |

- **File schematic Xschem:**
  - Top-level: [dcdl_7bit_specB.sch](../xschem/dcdl_7bit_specB.sch)
  - Decoder 4-to-15: [decoder_4to15.sch](../xschem/decoder_4to15.sch)

---

## 2. Bảng Tổng Hợp Theo Spec B

| STT | Thông số Spec B | Yêu cầu | Kết quả đo | Đánh giá |
| :-: | :--- | :---: | :---: | :-: |
| 1 | **Độ phân giải** | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | **Bước trễ lớn nhất (`Max step`, mọi PVT)** | `≤ 1.50 ps` | `1.0810 ps` *(SS 125°C, 1.62 V)* | **PASS** |
| 3 | **LSB trung bình (`TT` / 17 PVT)** | `≤ 1.00 ps` (TT) | `0.6865 ps` (TT) · `0.4989 – 0.9976 ps` (cả 17 PVT) | **PASS** |
| 4 | **Max \|DNL\| (17 góc PVT)** | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` *(TT: `0.0822 LSB`)* | **PASS** |
| 5 | **Max \|INL\| (17 góc PVT)** | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB` *(`[-0.469, +0.467]`)* | **PASS** |
| 6 | **Tính đơn điệu (17 PVT + MC `3σ`)** | `100%` | `17/17 PVT` & `600/600 MC` (`ff/tt/ss_mm`) | **PASS** |
| 7 | **Dải điều chỉnh góc nhanh nhất (`Range_min`)** | `≥ 45.0 ps` | `63.36 ps` *(FF −40°C, 1.98 V)* | **PASS** |
| 8 | **Dải điều chỉnh danh định (`Range_TT`)** | `≥ 64.3 ps` | `87.19 ps` *(TT 27°C, 1.80 V)* | **PASS** |
| 9 | **Jitter RMS (BSIM4 `.noise` & 500 chu kỳ `TRNOISE`)** | `≤ 100 fs rms` | `46.38 fs` (TT) / `56.82 fs` (SS 125°C) *(AC: `68.2 / 59.0 fs`)* | **PASS** |
| 10 | **Năng lượng & Công suất (TT @ 1 GHz)** | `TBD (ghi nhận)` | `E_rise = 1.48–2.66 pJ`, `E_cyc = 3.15–5.07 pJ` (`3.15–5.07 mW`) | **Ghi nhận** |
| *Phụ* | **Intrinsic Delay `td(0)` (TT / 17 PVT)** | *Theo dõi* | `145.60 ps` (TT), `106.32 – 210.36 ps` (17 PVT) | **Tốt** |
| *Phụ* | **Duty-Cycle Distortion (`DCD @ 1 GHz`)** | *Theo dõi* | `−13.25 ps` (`48.7%` TT), toàn 17 PVT: `47.1% – 51.4%` | **Tốt** |

---

## 3. Phân Tích 17 Góc PVT (Nhanh Nhất → Danh Định → Chậm Nhất)

Tổng hợp **17 góc PVT × 128 mã = 2.176 mô phỏng transient** chạy từ netlist Xschem:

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

### Nhận xét xu hướng PVT
1. **Trễ & dải điều chỉnh:** Nhóm áp cao `1.98 V` nằm ở nửa nhanh (`td0 = 106.3 – 138.6 ps`), `TT 27°C 1.80 V` đứng giữa (`145.6 ps`), nhóm áp thấp `1.62 V` nằm ở nửa chậm (`146.0 – 210.4 ps`). Tỷ lệ `Slow / Fast` khoảng `1.98×`.
2. **Ảnh hưởng của `VDD` lên dấu INL:** `1.98 V` cho INL âm (`−0.207` đến `−0.469 LSB`), còn `1.62 V / 125°C` đảo sang dương (`+0.266` đến `+0.467 LSB`). Biên độ đỉnh–đỉnh `P2P = 0.9363 LSB`, nằm gọn trong `[-0.5, +0.5] LSB`.
3. **Ảnh hưởng của nhiệt độ (`−40°C → 125°C`):** Nhiệt độ tăng làm `Range` mở rộng khoảng `18%`, nhưng ngay tại góc chậm nhất `SS 125°C 1.62 V` thì `Avg LSB` vẫn đạt `0.9976 ps < 1.00 ps`.
4. **Độ phẳng `DNL`:** `Max |DNL|` ổn định trong khoảng `0.0654 – 0.1154 LSB` trên cả 17 góc nhờ cấu trúc `4T + 3B` và các unit-cell giống hệt nhau.

- **Biểu đồ PVT:** [pvt17_fast_to_slow_trends.png](../results/pvt_17/pvt17_fast_to_slow_trends.png) | [pvt17_curves_delay_dnl_inl.png](../results/pvt_17/pvt17_curves_delay_dnl_inl.png)

---

## 4. Mô Phỏng PVT + Monte Carlo Mismatch (`N = 600` mẫu)

| Góc PVT + MC (Fast → Slow) | Số mẫu | Range `μ ± 3σ` (ps) | Avg LSB `μ` (ps) | Worst `3σ` DNL thuần | Worst `\|μ\| + 3σ` DNL | Min `3σ` DNL | Yield | Trạng thái |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`FF_MM` (−40°C, 1.98 V)** *(Nhanh)* | 200 | `63.50 ± 0.42` | `0.5000` | `0.1465 LSB` | `0.1865 LSB` | `−0.1865 LSB` | `200/200` | **PASS** |
| **`TT_MM` (27°C, 1.80 V)** *(Danh định)* | 200 | `87.16 ± 0.77` | `0.6863` | `0.1165 LSB` | `0.1582 LSB` | `−0.1582 LSB` | `200/200` | **PASS** |
| **`SS_MM` (125°C, 1.62 V)** *(Chậm)* | 200 | `126.71 ± 1.20` | `0.9977` | `0.1408 LSB` | `0.1574 LSB` | `−0.1242 LSB` | `200/200` | **PASS** |
| **Tổng cộng** | **600** | — | **`≤ 0.998 ps`** | **`≤ 0.147 LSB`** | **`≤ 0.187 LSB`** | **`≥ −0.187 LSB`** | **`600/600 (100%)`** | **PASS** |

- **Biểu đồ Histogram:** [monte_carlo_histograms.png](../results/monte_carlo_histograms.png) | **Bảng chi tiết:** [monte_carlo_summary.txt](../results/monte_carlo_summary.txt)

---

## 5. Mô Phỏng Jitter (`BSIM4 .noise` + `500` Chu Kỳ `TRNOISE`) & Năng Lượng

| Chế độ đo | Delay trung bình (ps) | `AC Jitter` BSIM4 (fs) | `TRNOISE Jitter` (`500` cyc, fs) | Peak-to-Peak (fs) | `E_rise` (fJ) | `E_cycle` / `P @ 1GHz` | Spec `≤ 100 fs` |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`TT` (27°C, 1.80 V) — Code 0** | `145.54` | `43.73` | **`31.17`** | `191.5` | `1482.0` | `3.15 pJ` (`3.15 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 64** | `189.49` | `55.82` | **`35.54`** | `215.4` | `2072.8` | `4.12 pJ` (`4.12 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 127** | `232.66` | `68.16` | **`46.38`** | `273.3` | `2656.3` | `5.07 pJ` (`5.07 mW`) | **PASS** |
| **`SS` (125°C, 1.62 V) — Code 127** | `336.75` | `58.97` | **`56.82`** | `366.9` | `2173.8` | `4.29 pJ` (`4.29 mW`) | **PASS** |

- **Biểu đồ PSD + Histogram:** [jitter_noise_psd_and_hist.png](../results/jitter_noise_psd_and_hist.png) | **Bảng chi tiết:** [jitter_energy_summary.txt](../results/jitter_energy_summary.txt)

---

## 6. Kết Luận

- Đạt **10/10 chỉ tiêu Spec B** ở bước mô phỏng Pre-Layout trên cả **17/17 góc PVT** (`|INL| ≤ 0.4689 LSB`, `|DNL| ≤ 0.1154 LSB`, `Max Step = 1.0810 ps`, `Avg LSB < 1.00 ps` ở mọi góc).
- **600/600 mẫu PVT + Monte Carlo** đều đơn điệu 100%, `|μ| + 3σ DNL ≤ 0.1865 LSB`.
- **Jitter (`TRNOISE` 500 chu kỳ)** đạt `46.38 fs` (`TT`) và `56.82 fs` (`SS 125°C`), đều thấp hơn ngưỡng `100 fs`.
- Mạch đã hoàn thành **Layout full-custom** với diện tích thực tế **`94.350 × 80.300 µm = 7,576.30 µm²`**, kiểm tra DRC/LVS/Antenna sạch, trích xuất PEX và xuất GDSII — xem chi tiết tại **[layout/README.md](../../layout/README.md)**.
