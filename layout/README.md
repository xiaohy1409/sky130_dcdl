# Full-Custom Layout, PEX & GDSII — 7-bit DCDL (Spec B, SKY130A)

Thư mục lưu toàn bộ layout full-custom của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên tiến trình **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**, thiết kế bằng **Magic 8.3.684**, kiểm tra **DRC / Netgen LVS / Antenna**, trích xuất **PEX (`PEX-C` & `PEX-RC`)**, mô phỏng **Post-Layout (Ngspice 45.2)** và xuất **GDSII**.

*Quy ước trình bày theo [../REPORTING_RULES.md](../REPORTING_RULES.md): phân biệt rõ số liệu **ĐÃ ĐO**, **NỘI SUY / TÍNH TOÁN** và **SUY ĐOÁN**; tiêu chí INL chính của Spec B là **End-Point (`|INL_EP| ≤ 0.50 LSB`)**, còn **Best-Fit (OLS)** chỉ dùng để tham khảo.*

---

## 1. Minh Họa Top-Level & KLayout 2.5D (`dcdl_7bit_specB`)

![Top-Level Full-Custom Layout](images/dcdl_7bit_specB_toplevel_layout.png)

![Exact-Scale Architectural Floorplan](images/dcdl_7bit_specB_floorplan.png)

| KLayout 2.5D — Nhìn từ trên | KLayout 2.5D — Mặt cắt ngang tầng kim loại |
| :---: | :---: |
| ![KLayout 2.5D Top](images/GDSII1.png) | ![KLayout 2.5D Side](images/GDSII_2.png) |

- **Kích thước thực tế (ĐÃ ĐO từ `.mag` và đối chiếu sau `gds read`, [gds_roundtrip_verify.log](gds/gds_roundtrip_verify.log)):** **`94.350 µm × 80.300 µm = 7,576.30 µm²`** (`0.00758 mm²`, tỉ lệ khung `1.17 : 1`).
- **Tổ chức tầng kim loại (Manhattan routing):**
  - `locali`, `metal1`: kết nối nội bộ subcell, thanh nguồn từng hàng (`VDD`/`VSS`) và cầu nối liên tầng `STG1`.
  - `metal2`: dây ngang nội bộ, chuyển làn hành lang giữa khối Digital/Analog và strap cổng `A` của `inv_drv` / `inv_buf`.
  - `metal3`: trục điều khiển chạy dọc (`T1..T15`, `A2, A1, A0`).
  - `metal4`: vòng nguồn bao quanh toàn khối (vòng ngoài `VDD`, vòng trong `VSS`) và 2 vòng đồng hồ đối xứng `MID0` / `MID1`.
- **Cách ly nhiễu nền:** thanh **`ptap` (`VSS`) Guard Bar** ngăn cách khối số (`decoder_4to15`, `3 × buf_2x`) với lõi trễ tương tự phía dưới.
- **Đường clock gập chữ U (Folded U-turn):** `IN → Inv_drv0 → MID0 (m4) → Inv_buf0 → STG1 (m1) → Inv_drv1 → MID1 (m4) → Inv_buf1 → OUT`.

---

## 2. Kết Quả Kiểm Chứng Layout (`drc(full)` / Netgen LVS / Antenna) — ĐÃ ĐO

| STT | Cell (`layout/mag/`) | Kích thước (`W × H`, µm) | Diện tích (µm²) | Full DRC | Netgen LVS | Ghi chú & nguồn |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `inv_1x` | `5.050 × 7.600` | `38.38` | `0` lỗi | **PASS** | `P 16 µm / N 8 µm (nf=8)` — [report](lvs/inv_1x/lvs_report.out) |
| 2 | `nor2` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** | `P 2.0 µm / N 0.5 µm` — [report](lvs/nor2/lvs_report.out) |
| 3 | `nand2` | `5.150 × 7.600` | `39.14` | `0` lỗi | **PASS** | `P 8.0 µm / N 8.0 µm` — [report](lvs/nand2/lvs_report.out) |
| 4 | `buf_2x` | `9.615 × 7.600` | `73.07` | `0` lỗi | **PASS** *(qua top)* | Ghép `2 × inv_1x` |
| 5 | **`decoder_4to15`** | `67.300 × 38.430` | `2,586.34` | `0` lỗi | **PASS** | 66 cổng, 21 port (`B3..B0, T1..T15`) — [report](lvs/decoder_4to15/lvs_report.out) |
| 6 | `tg_cap_unit` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** *(qua bank)* | `XMCAP (P 0.42)` + `TG (P 2.10 / N 1.15)` |
| 7 | `inv_4_2` | `2.000 × 7.600` | `15.20` | `0` lỗi | **PASS** *(qua bank)* | `P 4.0 µm (nf=2) / N 2.0 µm (nf=2)` |
| 8 | **`cap_bank_8x`** | `17.155 × 7.600` | `130.38` | `0` lỗi | **PASS** | 28 linh kiện, 15 nút — [report](lvs/cap_bank_8x/lvs_report.out) |
| 9 | **`cap_bank_8x_lsb`** | `19.625 × 7.600` | `149.15` | `0` lỗi | **PASS** | 32 linh kiện, 19 nút — [report](lvs/cap_bank_8x_lsb/lvs_report.out) |
| 10 | **`inv_drv`** | `10.310 × 8.000` | `82.48` | `0` lỗi | **PASS** *(qua top)* | `P 50 / N 20 µm (nf=20)`, strap `m2` + via đôi |
| 11 | **`inv_buf`** | `9.610 × 8.000` | `76.88` | `0` lỗi | **PASS** *(qua top)* | `P 45 / N 18 µm (nf=18)`, strap `m2` + via đôi |
| 12 | **`dcdl_7bit_specB`** *(Top)* | **`94.350 × 80.300`** | **`7,576.30`** | **`0` lỗi** | **PASS** | `31/31` device, `35/35` net, `11/11` pin, **Antenna `0` lỗi** — [report](lvs/dcdl_7bit_specB/lvs_report.out) |

---

## 3. Trích Xuất Ký Sinh PEX & Mô Phỏng Post-Layout (`layout/pex/`)

### 3.1. Các netlist đã trích xuất ([extract_pex.tcl](pex/extract_pex.tcl), [magic_pex.log](pex/magic_pex.log))
| File | MOS | C | R | Tùy chọn trích xuất (Magic 8.3.684) |
| :--- | :-: | :-: | :-: | :--- |
| [dcdl_7bit_specB_pex_c.spice](pex/dcdl_7bit_specB_pex_c.spice) | 1,760 | 1,831 | 0 | `extract do coupling`, `cthresh 0.01`, `extresist off` |
| [dcdl_7bit_specB_pex_rc.spice](pex/dcdl_7bit_specB_pex_rc.spice) | 1,760 | 228 | 14,196 | `extract no coupling`, `cthresh 0.01`, `minresist 0` (mốc tham chiếu RC) |
| [dcdl_7bit_specB_pex_rc_mr1000.spice](pex/dcdl_7bit_specB_pex_rc_mr1000.spice) | 1,760 | 219 | 11,521 | `extract no coupling`, `cthresh 0.01`, `minresist 1000` (`1 Ω`), nhanh hơn `1.76×` (lệch Range tại TT `+0.16 ps` so với `mr0`) |

### 3.2. Kiểm toán lỗi tụ ghép của Magic 8.3.684 & phân rã chênh lệch trễ `PEX-C → PEX-RC` (ĐÃ ĐO)
*Nguồn chi tiết: [postlayout_diagnostics_pex_and_delay.txt](pex/postlayout_diagnostics_pex_and_delay.txt).*

- **Kiểm toán Magic 8.3.684 Issue #550 (cùng `cthresh = 0.01 fF`, cộng đủ các nút `.n*/.t*`):** Khi bật đồng thời `extresist` và `coupling`, lỗi xảy ra không đồng đều giữa các dây:
  - Tổng tụ toàn chip tăng `1.724×` (`1359.97 → 2345.19 fF`), tụ xuống đất tăng `3.499×` (`342.85 → 1199.62 fF`).
  - Đường clock bị đếm đôi tụ ghép vào tụ đất: `IN` (`1.50×`), `MID0` (`96.8 → 168.3 fF`, `1.74×`), `STG1` (`1.59×`), `MID1` (`93.8 → 164.2 fF`, `1.75×`), `OUT` (`1.75×`).
  - Một số đường điều khiển lại bị mất phần tụ ghép: `T1` (`18.1 → 7.5 fF`, `0.41×`), `T8` (`17.9 → 7.8 fF`, `0.44×`); phân bố trên 265 net (`≥ 1 fF`) dao động `0.00× – 1.94×` (trung vị `1.85×`).
  - **Hệ quả xử lý:** Không chia đôi tụ để dùng ép, mà báo cáo tách biệt hai mô hình `PEX-C` (có coupling, `R = 0`) và `PEX-RC` (`extract no coupling`, có `R`).
- **Tách 3 thành phần chênh lệch trễ tại `TT 27°C, 1.80 V` (`PEX-C → PEX-RC mr0`, tổng `+47.69 ps` ở `C0`, `+75.70 ps` ở `C127`, Range `+28.02 ps`):**
  1. Khác biệt mô hình tụ (`coupling → ground`, `R = 0`): `-1.69 ps` (`C0`), **`+11.88 ps` (`15.7%` tại `C127`)**, làm `Range` tăng `+13.57 ps`.
  2. Điện trở đường tín hiệu, contact, `li1`, TG (`7,607` điện trở, nguồn `VDD/VSS` lý tưởng): `+25.86 ps` (`C0`), **`+26.74 ps` (`35.3%` tại `C127`)**, làm `Range` chỉ đổi `+0.88 ps` (trễ RC nội tuyến đo giữa chân gate–drain của 5 nút clock là `29.50 ps`).
  3. Điện trở đường nguồn `VDD/VSS` (`6,589` điện trở; sụt áp / bật đất đỉnh đo tại cực source 4 inverter lớn ở `C127`: `inv_drv_0 VSS +95.6 mV`, `inv_drv_1 VSS +81.6 mV`, `inv_buf_0 VDD -49.2 mV`, `inv_buf_1 VDD -45.1 mV`): `+23.52 ps` (`C0`), **`+37.08 ps` (`49.0%` tại `C127`)**, làm `Range` tăng `+13.57 ps`.
- **Hướng cải thiện dự kiến (SUY ĐOÁN — chưa sửa layout và chưa mô phỏng kiểm chứng):** tăng mảng via `M1–M4` cho nhánh nguồn 4 inverter chính và bổ sung tụ Decap gần driver có khả năng giảm phần trễ do IR drop.

### 3.3. So sánh Post-Layout tại góc danh định `TT (27°C, 1.80 V)`, đủ 128 mã — ĐÃ ĐO
*Nguồn: [postlayout_tt_summary.txt](pex/postlayout_tt_summary.txt), [postlayout_pex_c_tt_128codes.dat](pex/postlayout_pex_c_tt_128codes.dat), [postlayout_pex_rc_tt_128codes.dat](pex/postlayout_pex_rc_tt_128codes.dat).*

| Thông số (TT 27°C, 1.80 V, 128 mã) | Spec B | Pre-Layout | Post `PEX-C` (`R=0`, coupling) | Post `PEX-RC` (`mr0`, no coupling) |
| :--- | :---: | :---: | :---: | :---: |
| `td(0)` / `td(127)` (ps) | Ghi nhận | `145.60 / 232.79` | `174.67 / 258.31` | `223.85 / 335.69` |
| **Range (ps)** | `≥ 64.30` | `87.19` (**PASS**) | `83.64` (**PASS**) | `111.84` (**PASS**) |
| **Avg LSB (ps)** | `≤ 1.000` | `0.6865` (**PASS**) | `0.6586` (**PASS**) | `0.8806` (**PASS**) |
| **Max Step (ps)** | `≤ 1.500` | `0.7430` (**PASS**) | `0.8190` (**PASS**) | `0.9620` (**PASS**) |
| **Max \|DNL\| (LSB)** | `≤ 0.300` | `0.0822` (**PASS**) | `0.2436 (67→68)` (**PASS**, margin `0.056`) | `0.0924 (9→10)` (**PASS**) |
| **Peak INL End-Point (LSB)** | `\|.\| ≤ 0.500` | `-0.1444 (C17)` (**PASS**) | **`-0.5895 (C41)` — CHƯA ĐẠT** *(13/128 mã > `0.50`, vượt `0.090 LSB`)* | `+0.3402 (C70)` (**PASS**, margin `0.160`) |
| *Peak INL Best-Fit OLS (tham khảo)* | *(không thay EP)* | `+0.1234 (C2)` | `+0.4564 (C4)` | `-0.2172 (C121)` |
| Worst DCD (`tf - tr`, ps) | Ghi nhận | `-13.25 (C127)` | `-14.11 (C127)` | `-11.48 (C127)` |
| Đơn điệu | `100%` | `128/128` (**PASS**) | `128/128` (**PASS**) | `128/128` (**PASS**) |

### 3.4. Quét 5 góc PVT chính trên `PEX-RC (minresist 1000)`
*Phương pháp nội suy 38 mã dùng cho `SF` và `FS`: đo đủ nhóm `k = 0` (`C0..C7`) + hai mã đầu/cuối của 15 nhóm còn lại (`38` mã thật, đủ 15/15 biên `k=15`), nội suy 90 mã trong nhóm theo `ti_le(b) = (td(b) - td(0)) / (td(7) - td(0))`. Kiểm chứng chéo trên 8 bộ dữ liệu 128 mã thật ([postlayout_diagnostics_pex_and_delay.txt](pex/postlayout_diagnostics_pex_and_delay.txt)) cho sai số đỉnh `INL_EP` `0.003 – 0.020 LSB`, nên đặt biên an toàn `±0.02 LSB`; góc rơi vào vùng biên (`FS`) được đo trực tiếp toàn bộ 9 mã vùng đỉnh.*

| Góc PVT (`PEX-RC mr1000`) | Cách đo & nguồn | `td(0)` / `td(127)` (ps) | Range (ps) | Max Step (ps) | Max \|DNL\| (LSB) | **INL End-Point** (LSB) | *INL Best-Fit* (tham khảo) | Đánh giá theo Spec B (`INL_EP ≤ 0.50`) | Đơn điệu |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :-: |
| **`SS_125C_1p62V`** | **ĐÃ ĐO** đủ 128 mã ([file](pex/postlayout_ss_125c_1p62v_128codes_summary.txt)) | `310.94 / 471.75` | `160.81` | `1.3900 (5→6)` *(margin `0.110`)* | `0.0978 (5→6)` | `+0.3515 (C70)` *(margin `0.149`)* | `-0.2248 (C127)` | **PASS** *(Avg LSB = `1.266 ps`, chỉ áp `≤1.00` ở TT)* | `128/128` |
| **`FF_m40C_1p98V`** | **ĐÃ ĐO** đủ 128 mã ([file](pex/postlayout_ff_m40c_1p98v_128codes_summary.txt)) | `170.12 / 252.95` | `82.83` *(margin `+37.8`)* | `0.7070 (9→10)` | `0.0841 (9→10)` | `+0.2552 (C70)` *(margin `0.245`)* | `-0.1801 (C121)` | **PASS** | `128/128` |
| **`FF_125C_1p62V`** | **ĐÃ ĐO** đủ 128 mã ([file](pex/postlayout_ff_125c_1p62v_128codes_summary.txt)) | `227.47 / 338.04` | `110.57` | `0.9730 (13→14)` | `0.1175 (13→14)` | **`+0.5291 (C70)`** *(3 mã > `0.50`: `C70, C62, C68`)* | `-0.3270 (C1)` | **CHƯA ĐẠT `INL_EP`** *(vượt `+0.029 LSB ≈ 25 fs`)* | `128/128` |
| `SF_125C_1p98V` | **ĐÃ ĐO 38 + NỘI SUY 90** ([file](pex/postlayout_sf_125c_1p98v_38codes_summary.txt)) | `203.31 / 313.11` | `109.80` | `0.9231 (65→66)` | `0.0677 (65→66)` | `-0.2221 (C49)` *(kèm `±0.02`: `≤0.242`)* | `+0.1572 (C2)` | **PASS** *(margin `≥ 0.258 LSB`; đối chiếu `C41/C70` lệch `-0.005/+0.020`)* | `128/128` |
| `FS_125C_1p62V` | **ĐÃ ĐO 38 + NỘI SUY 90 + 9 mã đỉnh đo thật** ([file](pex/postlayout_fs_125c_1p62v_38codes_summary.txt)) | `272.88 / 410.79` | `137.90` | `1.2066 (11→12)` | `0.1112 (11→12)` | **`+0.4968 (C70)`** *(đo thật; nội suy `+0.4997`)* | `-0.3140 (C127)` | **PASS, sát ngưỡng** *(margin `0.0032 LSB ≈ 3.5 fs`; 8 mã đỉnh khác `≤ 0.480`)* | `128/128` |

*Lưu ý về vị trí đỉnh DNL:* Trong mô phỏng PVT danh định (không mismatch), `Max |DNL|` nằm ở các bước `Lẻ → Chẵn` (`5→6, 9→10, 13→14`) do bit `A0` chỉ đặt ở tầng 2 nên chuyển `Lẻ → Chẵn` cộng thêm tải vào tầng 1. Khi có mismatch (Monte Carlo), phương sai ngẫu nhiên tập trung ở các biên `k = 15` (`7→8, 63→64, 95→96, 119→120`).

### 3.5. Kiểm chứng Post-Layout Monte Carlo Mismatch — ĐÃ ĐO
*Nguồn: [postlayout_mc_ff_mm_summary.txt](pex/postlayout_mc_ff_mm_summary.txt), [postlayout_mc_pex_rc_ff_mm_63_64.dat](pex/postlayout_mc_pex_rc_ff_mm_63_64.dat).*

- **Điều kiện:** Netlist `PEX-RC (mr1000)`, góc `FF_MM (−40°C, 1.98 V)`, đo 4 mã (`C0, C63, C64, C127`) cho biên `63→64` (`k = 15`), số mẫu `N = 52`.
- **Kết quả:**
  - `Range`: `Mean = 82.901 ps`, `1σ = 0.269 ps` (`[82.260, 83.498] ps`); `Avg LSB = 0.6528 ± 0.0021 ps`.
  - `DNL (63→64)`: `Mean = -0.0463 LSB`, **`1σ = 0.0348 LSB`** (`95% CI cho 1σ = [0.0292, 0.0432] LSB`), `3σ = 0.1045 LSB`, `Min 3σ = -0.1508 LSB`, đơn điệu **`52/52 (100%)`** — **PASS** trên biên `63→64` trong `52` mẫu. *(Giá trị Pre-Layout `FF_MM 63→64`, `N = 200`, là `1σ = 0.0392 LSB`, nằm trong khoảng tin cậy 95% của mẫu Post-Layout.)*

### 3.6. Jitter (`TRNOISE` & `.noise @ V_M`) và Năng lượng @ Code 127 — ĐÃ ĐO
*Nguồn: [postlayout_jitter_energy_summary.txt](pex/postlayout_jitter_energy_summary.txt) và [postlayout_jitter_method_checks.txt](pex/postlayout_jitter_method_checks.txt). Thống nhất thư viện `combined/sky130.lib.spice`, `.spiceinit`, `method=gear`, `reltol=1e-4`, `rshunt=1e12`, `NT=5 ps`, và phân cực `.noise` tại đúng điểm chuyển mạch $V_M$ ($V_{out} = V_{in}$).*

| Trường hợp (Code 127) | Delay (ps) | `.noise` tĩnh (`AC_Jit`, fs) | **`TRNOISE` (`RMS ± 1σ SE`, fs)** | `95% CI` (fs) | `P2P` (fs) | `N_cyc` | `E_cyc` (fJ) | Đánh giá (`TR ≤ 100 fs`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :-: | :---: | :--- |
| `Pre tt_c127` *(đối chiếu)* | `232.72` | `64.78` | `45.02 ± 1.42` | `[42.4, 48.0]` | `307.4` | 500 | `5,078.4` | **PASS** |
| `PEX-C tt_c127` | `259.92` | `69.06` | `42.98 ± 1.36` | `[40.5, 45.8]` | `247.3` | 500 | `5,945.9` | **PASS** |
| `PEX-RC tt_c127` (`mr1000`) | `336.04` | `89.99` | `60.11 ± 3.01` | `[54.7, 66.7]` | `314.1` | 200 | `6,272.1` | **PASS** |
| `Pre ss_c127` *(đối chiếu)* | `336.99` | **`125.97`** *(>100)* | `63.89 ± 2.02` | `[60.2, 68.1]` | `422.0` | 500 | `4,361.0` | **PASS (`TRNOISE`)** |
| `PEX-C ss_c127` | `386.62` | **`138.16`** *(>100)* | `64.93 ± 2.06` | `[61.1, 69.2]` | `348.1` | 500 | `5,060.8` | **PASS (`TRNOISE`)** |
| `PEX-RC ss_c127` (`mr1000`) | `471.73` | **`169.93`** *(>100)* | **`85.75 ± 4.30`** | **`[78.1, 95.1]`** | `515.0` | 200 | `5,312.2` | **PASS (`TRNOISE`), sát ngưỡng** *(biên trên 95% CI còn margin `4.9 fs`)* |

**Kiểm tra phương pháp Jitter & Năng lượng (ĐÃ ĐO — [postlayout_jitter_method_checks.txt](pex/postlayout_jitter_method_checks.txt), [postlayout_diagnostics_pex_and_delay.txt](pex/postlayout_diagnostics_pex_and_delay.txt)):**
- **Sàn nhiễu số (`NA = 0`):** tại `NT = 5 ps` là `2.90 fs` (`Pre TT`, `N=30`), `2.53 fs` (`PEX-C TT`, `N=30`), `4.22 fs` (`Pre SS`, `N=40`), `2.93 fs` (`PEX-RC SS`, `N=12`); tại `NT = 2 ps` giảm xuống `0.66 fs` (`Pre SS`, `N=40`) và `0.54 fs` (`PEX-RC SS`, `N=8`).
- **Độ nhạy bước thời gian `NT = 2 ps` vs `5 ps` tại `SS 125°C, C127`:**
  - `Pre SS`: `61.71 ± 4.00 fs` (`2 ps, N=120`) vs `65.01 ± 4.21 fs` (`5 ps, N=120`) — khớp trong `1σ`.
  - `PEX-C SS`: `69.14 ± 6.36 fs` (`2 ps, N=60`) vs `64.93 ± 2.06 fs` (`5 ps, N=500`) — khớp trong `1σ`.
  - `PEX-RC SS`: `101.02 ± 13.26 fs` (`2 ps, N=30`: 12 mẫu đầu `126.87 ± 27.05 fs` có 2 điểm đuôi `-231/+275 fs`, 18 mẫu sau `82.80 ± 14.20 fs`) vs `85.75 ± 4.30 fs` (`5 ps, N=200`). Chênh lệch `~1.1σ` chưa có ý nghĩa thống kê, **nhưng `N = 30` có sai số `±13.3 fs` nên chưa đủ chứng minh `PEX-RC SS` đã hội tụ theo bước thời gian**.
- **Tính nhất quán chia đôi ở `N = 200` (`NT = 5 ps`):** `PEX-RC TT` (`64` chu kỳ đầu `63.83 fs` vs `136` chu kỳ sau `58.48 fs`); `PEX-RC SS` (`64` chu kỳ đầu `85.20 fs` vs `136` chu kỳ sau `86.32 fs`).
- **Phạm vi mô hình:** `AC_Jit` (`.noise`) dùng mô hình gộp từng tầng (`R_pwr = 2.5 Ω`, tụ trích từ PEX) phân cực tĩnh tại $V_M$ kết hợp slew rate từ full PEX (không phải `.noise` toàn mạch PEX). `TRNOISE` bơm 4 nguồn dòng nhiễu trắng dừng hiệu chuẩn tại `100 MHz` vào 4 nút lõi (`MID0, STG1, MID1, OUT`) với nguồn `VDD` lý tưởng (chưa gồm nhiễu nguồn `VDD`, `decoder_4to15`, đệm ngoài và nhiễu $1/f$).
- **Năng lượng (`E_cyc`):** Dùng năng lượng cả chu kỳ `E_cyc` để so sánh giữa `PEX-C` và `PEX-RC`. Kiểm tra cửa sổ tích phân `E_rise` ở `PEX-RC SS` (`TO = 1.00 ns`: `2317.7 fJ` vs `TO = 1.04 ns` ngay trước cạnh xuống: `2331.2 fJ`) chỉ chênh `13.5 fJ` (`0.58%`); việc `E_rise` ở `PEX-RC` thấp hơn `PEX-C` chủ yếu do mô hình `no coupling` nối tụ `MID0/MID1` về `VSS`, chuyển năng lượng nạp tụ từ cạnh lên sang cạnh xuống.

---

## 4. Xuất GDSII & Kiểm Tra Ngược (`layout/gds/`) — ĐÃ ĐO
- **File GDSII:** [gds/dcdl_7bit_specB.gds](gds/dcdl_7bit_specB.gds) (`1013 KB`, 32 cell)
- **Kiểm tra ngược đọc lại độc lập từ `.gds`:**
  - Bounding Box: `(-10.350, -37.850)` → `(84.000, 42.450) µm` → **`94.350 × 80.300 µm`** (`7,576.304 µm²`)
  - **Magic `drc(full)`:** **`0` lỗi** ([gds_roundtrip_verify.log](gds/gds_roundtrip_verify.log))
  - **KLayout DRC (`sky130A_mr.drc`):** **`0` lỗi** với cấu hình mức khối IP `feol=true, beol=true, offgrid=true, seal=false, floating_met=false` ([klayout_drc_dcdl_7bit_specB.log](gds/klayout_drc_dcdl_7bit_specB.log))
  - **11 pin top-level:** `OUT A0 A1 A2 A6 A5 A4 A3 VDD VSS IN`
  - **Netgen LVS:** **`Final result: Circuits match uniquely.`** (`31/31` device, `35/35` net) ([gds_export.log](gds/gds_export.log))

---

## 5. Chạy Nhanh Bằng Script (`../scripts/`)
```bash
./scripts/layout.sh                                       # Mở layout trong Magic (-d XR)
./scripts/gdsii.sh                                        # Mở GDSII trong KLayout (sky130A.lyp)
./scripts/drc_lvs.sh                                      # Magic Full DRC + Netgen LVS
./scripts/klayout_drc.sh                                  # KLayout DRC (sky130A_mr.drc, mức IP)
./scripts/export_gds.sh                                   # Xuất lại GDSII & round-trip DRC/LVS
./scripts/simulate_pex.sh corner128 --corner SS_125C_1p62V # Quét đủ 128 mã PEX-RC (4 luồng)
./scripts/simulate_pex.sh interp38                        # Quét 38 mã đo + 90 nội suy (SF/FS)
./scripts/simulate_pex.sh mc                              # Post-Layout MC PEX-RC (FF_MM, 63->64)
./scripts/simulate_pex.sh jitter                          # Jitter (.noise @ V_M + TRNOISE) & Energy
python3 layout/scripts/render_toplevel.py                 # Xuất lại ảnh minh họa từ layout/mag/
```

---

## 6. Chưa Kiểm Chứng / Hạn Chế
1. **Không có netlist `PEX-RC + coupling` đúng vật lý trên Magic 8.3.684** (Issue #550: đếm đôi tụ clock `1.50× – 1.75×`, mất tụ `T1/T8` `0.41× – 0.44×`); các đánh giá hiện dựa trên hai biên tách rời `PEX-C` và `PEX-RC (no coupling)`.
2. **Chưa đạt `INL_EP ≤ 0.50 LSB`** trên `PEX-C TT` (`-0.5895 LSB`) và `PEX-RC FF 125°C, 1.62 V` (`+0.5291 LSB`); góc `PEX-RC FS 125°C, 1.62 V` sát ngưỡng (`+0.4968 LSB`, margin `0.0032 LSB`). Các đề xuất giảm IR drop (tăng mảng via nguồn, thêm decap) mới là hướng cải thiện dự kiến, chưa sửa layout và chưa mô phỏng lại.
3. **Chưa chạy đủ 17 góc PVT ở Post-Layout:** mới chạy đủ 128 mã trên 4 góc (`TT`, `SS 125°C`, `FF -40°C`, `FF 125°C`) và 38 mã đo + 90 mã nội suy trên `SF 125°C`, `FS 125°C` (+9 mã đỉnh đo thật ở `FS`); `SF/FS` vẫn còn 90/81 mã chưa mô phỏng trực tiếp.
4. **Post-Layout Monte Carlo mới kiểm tra 1 biên chuyển (`63→64`) ở `FF_MM` với `N = 52`:** chưa chạy đủ 128 mã hay các góc `TT_MM`/`SS_MM` trên netlist PEX.
5. **Jitter Post-Layout còn hai giới hạn:** (a) chưa đưa vào nhiễu nguồn `VDD`, nhiễu $1/f$, decoder và đệm ngoài; (b) bước thời gian `NT = 2 ps` trên `PEX-RC SS` mới có `N = 30` (`101.02 ± 13.26 fs`), chưa đủ mẫu để kết luận đã hội tụ so với `NT = 5 ps` (`85.75 ± 4.30 fs`, `N = 200`).
6. **Kiểm tra vật lý mức chip:** KLayout DRC chưa bật `seal=true` và `floating_met=true` (mật độ kim loại / metal fill); chưa kiểm tra electromigration (EM) trên đường nguồn `inv_drv`/`inv_buf`.
