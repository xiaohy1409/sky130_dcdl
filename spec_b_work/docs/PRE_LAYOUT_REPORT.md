# Báo Cáo Kết Quả Mô Phỏng Pre-Layout — 7-bit DCDL (Spec B)

Mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên tiến trình **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`, thư viện `combined/sky130.lib.spice`)**.

Tài liệu này tổng hợp kết quả mô phỏng **Pre-Layout (Schematic, chưa có ký sinh R/C layout)** gồm **17 góc PVT (128 mã/góc)**, **Monte Carlo Mismatch** (`600` mẫu tại 3 biên `k=15` + `40` mẫu đủ 128 mã tại `TT_MM`) và **Jitter (`BSIM4 .noise @ V_M` + `500` chu kỳ `TRNOISE`) / Năng lượng**. Quy ước báo cáo tuân theo [../../REPORTING_RULES.md](../../REPORTING_RULES.md).

---

## 1. Kiến trúc & Thông số Transistor

Các tầng inverter dùng cùng số ngón (`nf`) chẵn giữa PMOS và NMOS để bề ngang khớp nhau khi vẽ layout, các unit-cell giống nhau và tròn lưới `5 nm`:

| Khối mạch | Linh kiện (SKY130 `01v8`, `L = 0.15 µm`) | Kích thước (`W / nf`) | `W_finger` | Ghi chú |
| :--- | :--- | :---: | :---: | :--- |
| **`Inv_drv0 / Inv_drv1`** | `pfet_01v8` / `nfet_01v8` | `50.0 µm (nf=20)` / `20.0 µm (nf=20)` | `2.50 µm` / `1.00 µm` | Tỷ lệ `2.5 : 1` |
| **`Inv_buf0 / Inv_buf1`** | `pfet_01v8` / `nfet_01v8` | `45.0 µm (nf=18)` / `18.0 µm (nf=18)` | `2.50 µm` / `1.00 µm` | Cùng `nf = 18` |
| **Unit-Cell TG (`×128`)** | `nfet_01v8` (`MTGN`) / `pfet_01v8` (`MTGP`) | `W_N = 1.15 µm (nf=1)`, `W_P = 2.10 µm (nf=1)` | `1.15 µm` / `2.10 µm` | TG bất đối xứng `1.83 : 1` |
| **Unit-Cell Cap (`×128`)** | `pfet_01v8` MOSCAP (`MCAP`) | `W = 0.42 µm (nf=1)` | `0.42 µm` (`W_min`) | Tụ biến dung PMOS bù INL |
| **Inv nội `cap_bank` (`×36`)** | `pfet_01v8` / `nfet_01v8` | `4.0 µm (nf=2)` / `2.0 µm (nf=2)` | `2.00 µm` / `1.00 µm` | Cùng `nf = 2` |
| **`inv_1x` (`×50`)** | `pfet_01v8` / `nfet_01v8` | `16.0 µm (nf=8)` / `8.0 µm (nf=8)` | `2.00 µm` / `1.00 µm` | Layout `5.05 × 7.60 µm` |
| **`nand2` (`×17`) / `nor2` (`×5`)** | 2D `decoder_4to15` | `nand2: 8/8u (nf=8)` · `nor2: 2u (nf=2) / 0.5u (nf=1)` | Tròn lưới `5 nm` | Giải mã đủ 16/16 mã |

- **File schematic Xschem:** [dcdl_7bit_specB.sch](../xschem/dcdl_7bit_specB.sch) · [decoder_4to15.sch](../xschem/decoder_4to15.sch)

---

## 2. Bảng Tổng Hợp Theo Spec B (Pre-Layout, Schematic)

| STT | Thông số Spec B | Yêu cầu | Kết quả & điều kiện đo | Nguồn & loại | Đánh giá |
| :-: | :--- | :---: | :--- | :--- | :--- |
| 1 | **Độ phân giải** | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 2 | **Max step (`17 góc PVT`, 128 mã/góc)** | `≤ 1.50 ps` | `1.0810 ps` (`SS 125°C, 1.62 V`, margin `0.419 ps`) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 3 | **Avg LSB (`TT` / cả 17 PVT)** | `≤ 1.00 ps` (`TT`) | `0.6865 ps` (`TT`, margin `0.314 ps`) · cả 17 PVT: `0.4989 – 0.9976 ps` | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 4 | **Max \|DNL\| (`17 góc PVT`, 128 mã/góc)** | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822`, max tại `FF 125°C, 1.62 V`) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 5 | **Max \|INL_EP\| (`17 góc PVT`, 128 mã/góc)** | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB`: `SF 125°C 1.98 V = -0.4689` (margin `0.031`), `FF 125°C 1.62 V = +0.4674` (margin `0.033`) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS (sát ngưỡng ở `SF/FF 125°C`)** |
| 6 | **Đơn điệu (17 PVT + MC)** | `100%` | `17/17 PVT` (128 mã); `600/600 MC` (3 biên `k=15`, `N=200`/góc); `40/40 MC` đủ 128 mã (`TT_MM`) | **ĐÃ ĐO** ([mc600](../results/monte_carlo_summary.txt), [mc128](../results/monte_carlo_128codes_tt_mm_summary.txt)) | **PASS** *(trong tập mẫu đã chạy)* |
| 7 | **Range góc nhanh nhất (`FF -40°C, 1.98 V`)** | `≥ 45.0 ps` | `63.36 ps` (margin `+18.36 ps`) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 8 | **Range danh định (`TT 27°C, 1.80 V`)** | `≥ 64.3 ps` | `87.19 ps` (margin `+22.89 ps`) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| 9a | **Jitter `TRNOISE` (`N=500`, `NT=5 ps`, C127)** | `≤ 100 fs rms` | `TT`: `45.02 ± 1.42 fs` (`[42.4, 48.0]`) · `SS 125°C`: `63.89 ± 2.02 fs` (`[60.2, 68.1]`) | **ĐÃ ĐO** ([jitter](../results/jitter_energy_summary.txt)) | **PASS (`TRNOISE`, mô hình nhiễu lõi)** |
| 9b | **Jitter `.noise` tĩnh tham chiếu ($V_n/SR$ tại $V_M$, C127)** | *(tham khảo)* | `TT`: `64.78 fs` · **`SS 125°C`: `125.97 fs`** *(vượt `100 fs` theo xấp xỉ tĩnh)* | **ĐÃ ĐO / TÍNH TOÁN** ([jitter](../results/jitter_energy_summary.txt)) | **Vượt `100 fs` ở `SS` (ước lượng tĩnh)** |
| 10 | **Năng lượng & Công suất (`TT @ 1 GHz`)** | Ghi nhận | `E_rise = 1.48–2.66 pJ`, `E_cyc = 3.15–5.08 pJ` (`3.15–5.08 mW`) | **ĐÃ ĐO** ([jitter](../results/jitter_energy_summary.txt)) | Ghi nhận |
| *Phụ* | **Intrinsic Delay `td(0)` (`TT` / 17 PVT)** | Theo dõi | `145.60 ps` (`TT`), `106.32 – 210.36 ps` (17 PVT) | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | Ghi nhận |
| *Phụ* | **Duty-Cycle Distortion (`DCD @ 1 GHz`)** | Theo dõi | `−13.25 ps` (`48.7%` TT), 17 PVT: `47.1% – 51.4%` | **ĐÃ ĐO** ([pvt17](../results/pvt_17/pvt17_fast_to_slow_summary.txt)) | Ghi nhận |

---

## 3. Phân Tích 17 Góc PVT (Nhanh Nhất → Danh Định → Chậm Nhất) — ĐÃ ĐO

Tổng hợp **17 góc PVT × 128 mã = 2.176 mô phỏng transient** chạy từ netlist schematic ([pvt17_fast_to_slow_summary.txt](../results/pvt_17/pvt17_fast_to_slow_summary.txt)):

| Thứ tự | Góc PVT | Process | Temp | `VDD` | `td(0)` (ps) | `td(127)` (ps) | Range (ps) | Avg LSB (ps) | Max Step (ps) | Max \|DNL\| (LSB) | Peak `INL_EP` (LSB) | `@Code` | Max DCD (ps) | Kết quả (`INL_EP`) |
| :-: | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| 1 | **`FF_m40C_1p98V`** *(Nhanh nhất)* | FF | −40°C | 1.98 V | **106.32** | 169.68 | **63.36** | 0.4989 | 0.5480 | 0.0984 | −0.3535 | 33 | −4.52 | **PASS** |
| 2 | `FF_125C_1p98V` | FF | 125°C | 1.98 V | 118.48 | 193.27 | 74.79 | 0.5889 | 0.6350 | 0.1034 | −0.4293 | 25 | −3.53 | **PASS** |
| 3 | `FS_m40C_1p98V` | FS | −40°C | 1.98 V | 119.90 | 193.36 | 73.46 | 0.5784 | 0.6180 | 0.0855 | −0.3584 | 33 | −13.32 | **PASS** |
| 4 | `SF_m40C_1p98V` | SF | −40°C | 1.98 V | 121.69 | 193.29 | 71.60 | 0.5637 | 0.6000 | 0.0740 | −0.2065 | 33 | −6.05 | **PASS** |
| 5 | `SF_125C_1p98V` *(Đáy −INL)* | SF | 125°C | 1.98 V | 134.67 | 222.51 | 87.84 | 0.6917 | 0.7280 | 0.0762 | **−0.4689** | 33 | −19.57 | **PASS (sát ngưỡng, margin `0.031`)** |
| 6 | `FS_125C_1p98V` | FS | 125°C | 1.98 V | 136.11 | 223.28 | 87.17 | 0.6864 | 0.7410 | 0.0923 | −0.3141 | 27 | −16.18 | **PASS** |
| 7 | `SS_m40C_1p98V` | SS | −40°C | 1.98 V | 138.62 | 221.46 | 82.85 | 0.6523 | 0.6950 | 0.0680 | −0.3115 | 33 | −12.96 | **PASS** |
| **8** | **`TT_27C_1p80V`** *(Danh định)* | **TT** | **27°C** | **1.80 V** | **145.60** | **232.79** | **87.19** | **0.6865** | **0.7430** | **0.0822** | **−0.1444** | **17** | **−13.25** | **PASS** |
| 9 | `FF_m40C_1p62V` | FF | −40°C | 1.62 V | 145.96 | 223.63 | 77.67 | 0.6116 | 0.6750 | 0.1036 | −0.2015 | 33 | +6.82 | **PASS** |
| 10 | `FF_125C_1p62V` *(Đỉnh +INL)* | FF | 125°C | 1.62 V | 153.12 | 242.61 | 89.49 | 0.7047 | 0.7860 | **0.1154** | **+0.4674** | 76 | +1.00 | **PASS (sát ngưỡng, margin `0.033`)** |
| 11 | `SS_125C_1p98V` | SS | 125°C | 1.98 V | 156.54 | 258.71 | 102.17 | 0.8045 | 0.8490 | 0.0765 | −0.4512 | 41 | −29.00 | **PASS (margin `0.049`)** |
| 12 | `FS_m40C_1p62V` | FS | −40°C | 1.62 V | 169.74 | 262.84 | 93.10 | 0.7331 | 0.7810 | 0.0654 | −0.1691 | 25 | −5.28 | **PASS** |
| 13 | `SF_m40C_1p62V` | SF | −40°C | 1.62 V | 174.58 | 265.08 | 90.51 | 0.7126 | 0.7750 | 0.0875 | −0.1409 | 27 | +14.02 | **PASS** |
| 14 | `SF_125C_1p62V` | SF | 125°C | 1.62 V | 177.16 | 283.49 | 106.33 | 0.8373 | 0.9070 | 0.0833 | +0.3002 | 78 | −15.60 | **PASS** |
| 15 | `FS_125C_1p62V` | FS | 125°C | 1.62 V | 180.66 | 288.98 | 108.32 | 0.8529 | 0.9420 | 0.1044 | +0.4052 | 76 | −15.50 | **PASS** |
| 16 | `SS_m40C_1p62V` | SS | −40°C | 1.62 V | 202.62 | 310.67 | 108.04 | 0.8507 | 0.9070 | 0.0661 | −0.2700 | 33 | +11.77 | **PASS** |
| 17 | **`SS_125C_1p62V`** *(Chậm nhất)* | SS | 125°C | 1.62 V | **210.36** | 337.06 | **126.70** | **0.9976** | **1.0810** | 0.0836 | +0.2659 | 78 | −28.67 | **PASS** |

### Nhận xét xu hướng PVT
1. **Trễ & dải điều chỉnh:** Nhóm áp cao `1.98 V` nằm ở nửa nhanh (`td0 = 106.3 – 138.6 ps`), `TT 27°C 1.80 V` đứng giữa (`145.6 ps`), nhóm áp thấp `1.62 V` nằm ở nửa chậm (`146.0 – 210.4 ps`). Tỷ lệ `Slow / Fast` của `td(0)` khoảng `1.98×`.
2. **Ảnh hưởng của `VDD` và nhiệt độ lên dấu `INL_EP`:** Ở `1.98 V`, `INL_EP` mang dấu âm (`−0.207` đến `−0.469 LSB`), còn ở `1.62 V / 125°C` chuyển sang dương (`+0.266` đến `+0.467 LSB`). Biên độ đỉnh–đỉnh `0.9363 LSB` nằm trong `[-0.5, +0.5] LSB` ở Pre-Layout, nhưng chỉ còn margin `0.031 – 0.033 LSB` tại `SF 125°C 1.98 V` và `FF 125°C 1.62 V` (đây cũng là lý do khi cộng ký sinh RC ở Post-Layout, `FF 125°C 1.62 V` tăng vượt lên `+0.5291 LSB`).
3. **Độ phẳng `DNL`:** `Max |DNL|` giữ trong khoảng `0.0654 – 0.1154 LSB` trên 17 góc nhờ cấu trúc phân đoạn `4T + 3B` và các unit-cell giống nhau.

- **Biểu đồ PVT:** [pvt17_fast_to_slow_trends.png](../results/pvt_17/pvt17_fast_to_slow_trends.png) | [pvt17_curves_delay_dnl_inl.png](../results/pvt_17/pvt17_curves_delay_dnl_inl.png)

---

## 4. Mô Phỏng PVT + Monte Carlo Mismatch — ĐÃ ĐO

### 4.1. Quét 3 biên chuyển lớn `k = 15` (`7→8, 63→64, 119→120`), `N = 200` mẫu/góc ([monte_carlo_summary.txt](../results/monte_carlo_summary.txt))
| Góc PVT + MC (Fast → Slow) | `N` mẫu | Range `μ ± 3σ` (ps) | Avg LSB `μ` (ps) | Worst `3σ` DNL thuần | Worst `\|μ\| + 3σ` DNL | Min `3σ` DNL | Đơn điệu (3 biên) | Trạng thái |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **`FF_MM` (−40°C, 1.98 V)** | 200 | `63.50 ± 0.42` | `0.5000` | `0.1465 LSB` | `0.1865 LSB` | `−0.1865 LSB` | `200/200` | **PASS** |
| **`TT_MM` (27°C, 1.80 V)** | 200 | `87.16 ± 0.77` | `0.6863` | `0.1165 LSB` | `0.1582 LSB` | `−0.1582 LSB` | `200/200` | **PASS** |
| **`SS_MM` (125°C, 1.62 V)** | 200 | `126.71 ± 1.20` | `0.9977` | `0.1408 LSB` | `0.1574 LSB` | `−0.1242 LSB` | `200/200` | **PASS** |
| **Tổng cộng** | **600** | — | `≤ 0.998 ps` | `≤ 0.147 LSB` | `≤ 0.187 LSB` | `≥ −0.187 LSB` | `600/600` | **PASS** |

*Sai số ước lượng độ lệch chuẩn ở `N = 200`: `1σ SE(σ) ≈ σ / √(2(N-1)) ≈ 5.0%` (`95% CI` của `σ` khoảng `[0.91σ, 1.11σ]`).*

### 4.2. Kiểm chứng bổ sung đủ 128 mã tại `TT_MM (27°C, 1.80 V)`, `N = 40` mẫu ([monte_carlo_128codes_tt_mm_summary.txt](../results/monte_carlo_128codes_tt_mm_summary.txt))
- Tổng `40 × 128 = 5.120` mô phỏng transient: **`40/40 (100%)`** đơn điệu trên cả 127 bước; `Range = 87.127 ± 0.230 ps`; per-chip `Max |DNL|`: mean `0.0939`, max `0.1263 LSB` (`Worst min = -0.1229`); per-chip `Max |INL_EP|`: mean `0.2085`, max `0.2727 LSB` (`40/40 ≤ 0.50`); per-chip `Max |INL_BF|`: mean `0.1585`, max `0.2276 LSB`.
- Kiểm chứng thực nghiệm quy luật $\sigma_{\text{DNL}} \propto \sqrt{k}$ (số tụ chuyển mạch đồng thời): `k=1` (`0.0120 LSB`) → `k=3` (`0.0199`) → `k=7` (`0.0321`) → `k=15` (`0.0410 LSB`, tỉ lệ `3.41×` so với lý thuyết $\sqrt{15} = 3.87\times$; biên có $\sigma$ lớn nhất là `95→96 = 0.0474 LSB`).
- **Biểu đồ Histogram (`N=600`):** [monte_carlo_histograms.png](../results/monte_carlo_histograms.png)

---

## 5. Mô Phỏng Jitter (`BSIM4 .noise @ V_M` + `500` Chu Kỳ `TRNOISE`) & Năng Lượng — ĐÃ ĐO

*Nguồn: [jitter_energy_summary.txt](../results/jitter_energy_summary.txt), [jitter_energy_summary.json](../results/jitter_energy_summary.json), [postlayout_jitter_method_checks.txt](../../layout/pex/postlayout_jitter_method_checks.txt). Dùng thư viện `combined/sky130.lib.spice`, `method=gear`, `reltol=1e-4`, `rshunt=1e12`, `NT=5 ps`, `.noise` phân cực tại $V_M$ ($V_{out} = V_{in}$).*

| Chế độ đo (`N = 500` chu kỳ) | Delay TB (ps) | `.noise` tĩnh (`AC_Jit`, fs) | **`TRNOISE` (`RMS ± 1σ SE`, fs)** | `95% CI` (fs) | `P2P` (fs) | `E_rise` (fJ) | `E_cyc` / `P @ 1 GHz` | Đánh giá (`TR ≤ 100 fs`) |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| **`TT` (27°C, 1.80 V) — Code 0** | `145.54` | `40.87` | `28.39 ± 0.90` | `[26.7, 30.3]` | `190.4` | `1482.1` | `3.15 pJ` (`3.15 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 64** | `189.50` | `52.71` | `36.07 ± 1.14` | `[34.0, 38.5]` | `201.7` | `2072.8` | `4.12 pJ` (`4.12 mW`) | **PASS** |
| **`TT` (27°C, 1.80 V) — Code 127** | `232.72` | `64.78` | `45.02 ± 1.42` | `[42.4, 48.0]` | `307.4` | `2656.7` | `5.08 pJ` (`5.08 mW`) | **PASS** |
| **`SS` (125°C, 1.62 V) — Code 127** | `336.99` | **`125.97`** *(>100)* | `63.89 ± 2.02` | `[60.2, 68.1]` | `422.0` | `2247.7` | `4.36 pJ` (`4.36 mW`) | **PASS (`TRNOISE`)** |

- **Kiểm tra phương pháp (ĐÃ ĐO):** Sàn nhiễu số (`NA = 0`, `NT = 5 ps`) là `2.90 fs` (`TT`, `N=30`) và `4.22 fs` (`SS`, `N=40`; giảm còn `0.66 fs` tại `NT = 2 ps`). Phép thử bước `NT = 2 ps` ở `SS C127` (`N = 120`) cho `61.71 ± 4.00 fs`, khớp với `NT = 5 ps` (`65.01 ± 4.21 fs` ở `N = 120`; `63.89 ± 2.02 fs` ở `N = 500`) trong biên `1σ`.
- **Biểu đồ PSD + Histogram:** [jitter_noise_psd_and_hist.png](../results/jitter_noise_psd_and_hist.png)

---

## 6. Kết Luận & Chưa Kiểm Chứng / Hạn Chế

### Tóm tắt Pre-Layout
- Trên schematic (chưa có ký sinh layout), mạch đạt các chỉ tiêu Spec B trên **17/17 góc PVT** (`|INL_EP| ≤ 0.4689 LSB`, `|DNL| ≤ 0.1154 LSB`, `Max Step = 1.0810 ps`, `Avg LSB = 0.6865 ps` ở TT), đơn điệu `600/600` ở 3 biên `k=15` và `40/40` trên đủ 128 mã (`TT_MM`), và `TRNOISE` (`500` chu kỳ @ C127) đạt `45.02 ± 1.42 fs` (`TT`) / `63.89 ± 2.02 fs` (`SS 125°C`).
- Các kết quả sau khi vẽ layout, trích xuất `PEX-C` / `PEX-RC` và xuất GDSII (bao gồm các mục chưa đạt ở `PEX-C TT` và `PEX-RC FF 125°C`) được trình bày đầy đủ tại **[layout/README.md](../../layout/README.md)**.

### Chưa kiểm chứng / Hạn chế (Pre-Layout)
1. **Không gồm ký sinh layout:** Kết quả Pre-Layout bỏ qua điện trở/điện dung dây dẫn, contact và IR drop đường nguồn; vì biên độ `INL_EP` ở `SF/FF 125°C` chỉ còn margin `0.031 – 0.033 LSB`, ký sinh layout có thể làm vượt ngưỡng `0.50 LSB` (đã xác nhận xảy ra ở `PEX-RC FF 125°C` và `PEX-C TT`).
2. **Monte Carlo chưa phủ đủ 128 mã ở `FF_MM` / `SS_MM`:** Bộ `N = 600` chỉ kiểm tra 3 biên `k=15`; bộ đủ 128 mã mới chạy `N = 40` mẫu ở `TT_MM` (sai số ước lượng `σ` cỡ `±11%`, chưa đủ dự đoán yield `> 3σ`).
3. **Phạm vi mô hình Jitter:** `TRNOISE` mới mô hình hóa nhiễu nhiệt trắng dừng tại 4 nút lõi với `VDD` lý tưởng (chưa gồm nhiễu nguồn `VDD`, nhiễu $1/f$, bộ giải mã `decoder_4to15` và tầng đệm ngoài); xấp xỉ tĩnh `.noise` ($V_n/SR$ tại $V_M$) tại `SS 125°C` là `125.97 fs` (> `100 fs`).
