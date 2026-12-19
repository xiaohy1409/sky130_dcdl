# Full-Custom Layout, PEX & GDSII — 7-bit DCDL (Spec B, SKY130A)

Thư mục lưu toàn bộ layout full-custom **bản Final** của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên tiến trình **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**, thiết kế bằng **Magic 8.3**, kiểm chứng **DRC / Netgen LVS / Antenna**, trích xuất **PEX (`PEX-C` & `PEX-RC`)**, mô phỏng **Post-Layout** và xuất **GDSII**.

---

## 1. Minh Họa Top-Level & KLayout 2.5D (`dcdl_7bit_specB`)

![Top-Level Full-Custom Layout](images/dcdl_7bit_specB_toplevel_layout.png)

![Exact-Scale Architectural Floorplan](images/dcdl_7bit_specB_floorplan.png)

| KLayout 2.5D — Nhìn từ trên | KLayout 2.5D — Mặt cắt ngang tầng kim loại |
| :---: | :---: |
| ![KLayout 2.5D Top](images/GDSII1.png) | ![KLayout 2.5D Side](images/GDSII_2.png) |

- **Kích thước thực tế (đo từ `.mag` và kiểm tra lại sau `gds read`):** **`94.350 µm × 80.300 µm = 7,576.30 µm²`** (`0.00758 mm²`, tỉ lệ khung `1.17 : 1`).
- **Tổ chức tầng kim loại (Manhattan routing):**
  - `locali`, `metal1`: kết nối nội bộ subcell, thanh nguồn từng hàng (`VDD`/`VSS`) và cầu nối liên tầng `STG1`.
  - `metal2`: dây ngang nội bộ, chuyển làn hành lang giữa khối Digital/Analog và strap cổng `A` của `inv_drv` / `inv_buf`.
  - `metal3`: trục điều khiển chạy dọc (`T1..T15`, `A2, A1, A0`).
  - `metal4`: vòng nguồn bản to khép kín bao quanh toàn chip (vòng ngoài `VDD`, vòng trong `VSS`) và 2 vòng đồng hồ đối xứng `MID0` / `MID1`.
- **Cách ly nhiễu nền:** thanh **`ptap` (`VSS`) Guard Bar** liên tục ngăn cách khối số (`decoder_4to15`, `3 × buf_2x`) với lõi trễ tương tự phía dưới.
- **Đường clock gập chữ U (Folded U-turn):** `IN → Inv_drv0 → MID0 (m4) → Inv_buf0 → STG1 (m1) → Inv_drv1 → MID1 (m4) → Inv_buf1 → OUT`.

---

## 2. Kết Quả Kiểm Chứng Layout (`drc(full)` / Netgen LVS / Antenna)

| STT | Cell (`layout/mag/`) | Kích thước (`W × H`, µm) | Diện tích (µm²) | Full DRC | Netgen LVS | Ghi chú |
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

### Netlist đã trích xuất (`extract_pex.tcl`)
| File | MOS | C | R | Ghi chú |
| :--- | :-: | :-: | :-: | :--- |
| `dcdl_7bit_specB_pex_c.spice` | 1,760 | 1,831 | 0 | `extract do coupling`, `cthresh 0.01`, `extresist off` |
| `dcdl_7bit_specB_pex_rc.spice` | 1,760 | 228 | 14,196 | **Golden Ref** (`extract no coupling`, `minresist 0`) |
| `dcdl_7bit_specB_pex_rc_mr1000.spice` | 1,760 | 219 | 11,521 | `minresist 1000` (`1 Ω`), nhanh hơn `1.76×` (lệch Range `+0.16 ps`) |

### Tóm tắt Post-Layout TT 128 mã (`postlayout_tt_summary.txt`)
| Thông số | Spec B | Pre-Layout | Post `PEX-C` | Post `PEX-RC` (`minresist 0`) |
| :--- | :---: | :---: | :---: | :---: |
| `td(0)` / `td(127)` (ps) | Ghi nhận | `145.60 / 232.79` | `174.67 / 258.31` | **`223.85 / 335.69`** |
| **Range (ps)** | `≥ 64.30` | `87.19` | `83.64` | **`111.84`** |
| **Avg LSB (ps)** | `≤ 1.000` | `0.6865` | `0.6586` | **`0.8806`** |
| **Max Step (ps)** | `≤ 1.500` | `0.7430` | `0.8190` | **`0.9620`** |
| **Max \|DNL\| (LSB)** | `≤ 0.300` | `0.0822` | `0.2436 (67→68)` | **`0.0924 (9→10)`** |
| **Peak INL (LSB)** | `\|.\| ≤ 0.500` | `-0.1444 (C17)` | `-0.5895 (C41)` | **`+0.3402 (C70)`** |
| Worst DCD (ps) | Ghi nhận | `-13.25 (C127)` | `-14.11 (C127)` | `-11.48 (C127)` |
| Đơn điệu | `100%` | `YES` | `YES` | **`YES (128/128)`** |

### Quét 4 góc PVT chính — `PEX-RC minresist 1000`, 10 mã biên (`postlayout_pvt4_mr1000_summary.txt`)
| Góc PVT | `td(0)` (ps) | `td(127)` (ps) | Range (ps) | Max Bnd Step (ps) | Max \|DNL\| biên | Peak INL ước lượng | Worst DCD (ps) | Đơn điệu |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :-: |
| `SS_125C_1p62V` | `310.94` | `471.75` | **`160.81`** | `1.2930` | `0.0212 (7→8)` | `+0.3515 (C70)` | `-30.41` | **YES** |
| `FF_m40C_1p98V` | `170.12` | `252.95` | **`82.83`** | `0.6200` | `0.0708 (119→120)` | `+0.2552 (C70)` | `-2.37` | **YES** |
| `FF_125C_1p62V` | `227.47` | `338.04` | **`110.57`** | `0.8940` | `0.0268 (7→8)` | **`+0.5291 (C70)`** *(\*)* | `+10.54` | **YES** |
| `SF_125C_1p98V` | `203.31` | `313.11` | **`109.80`** | `0.8520` | `0.0400 (119→120)` | `-0.2081 (C41)` | `-16.66` | **YES** |

*\*Góc chéo `FF_125C_1p62V` nhỉnh `+0.029 LSB` trên ngưỡng `0.50 LSB` (ước lượng qua 10 mã biên).*

### Jitter (`TRNOISE` & `.noise`) và Năng lượng @ Code 127 (`postlayout_jitter_energy_summary.txt`)
| Trường hợp | Delay (ps) | `AC_Jit` (fs) | **`TR_Jit` (fs rms)** | `P2P` (fs) | `N_cyc` | `E_rise` (fJ) | `E_cyc` (fJ) | `≤ 100 fs` |
| :--- | :---: | :---: | :---: | :---: | :-: | :---: | :---: | :-: |
| `PEX-C tt_c127` | `259.92` | `70.22` | **`42.34`** | `261.8` | 500 | `3,150.9` | `5,945.9` | **PASS** |
| `PEX-RC tt_c127` | `336.04` | `91.51` | **`57.19`** | `263.8` | 48 | `2,775.4` | `6,272.1` | **PASS** |
| `PEX-C ss_c127` | `386.62` | `135.13` | **`64.42`** | `372.3` | 500 | `2,645.8` | `5,060.8` | **PASS** |
| `PEX-RC ss_c127` | `471.73` | `166.32` | **`82.74`** | `358.8` | 48 | `2,317.7` | `5,312.2` | **PASS** |

---

## 4. Xuất GDSII & Kiểm Tra Ngược (`layout/gds/`)
- **File GDSII:** [gds/dcdl_7bit_specB.gds](gds/dcdl_7bit_specB.gds) (`1013 KB`, 32 cell)
- **Kiểm tra ngược (Round-trip) đọc lại độc lập từ `.gds`:**
  - Bounding Box: `(-10.350, -37.850)` → `(84.000, 42.450) µm` → **`94.350 × 80.300 µm`** (`7,576.304 µm²`)
  - **Full DRC (`drc(full)`):** **`0 lỗi`**
  - **KLayout DRC (`sky130A_mr.drc`, FEOL + BEOL + offgrid):** **`0 lỗi`**
  - **11 pin top-level:** `OUT A0 A1 A2 A6 A5 A4 A3 VDD VSS IN`
  - **Netgen LVS:** **`Final result: Circuits match uniquely.`** (`31/31` device, `35/35` net)
  - Log: [gds/gds_export.log](gds/gds_export.log) | [gds/gds_roundtrip_verify.log](gds/gds_roundtrip_verify.log) | [gds/klayout_drc_dcdl_7bit_specB.log](gds/klayout_drc_dcdl_7bit_specB.log)

---

## 5. Chạy Nhanh Bằng Script (`../scripts/`)
```bash
./scripts/layout.sh                     # Mở layout trong Magic (-d XR)
./scripts/gdsii.sh                      # Mở GDSII trong KLayout (sky130A.lyp)
./scripts/drc_lvs.sh                    # Chạy Magic Full DRC + Netgen LVS
./scripts/klayout_drc.sh                # Chạy KLayout DRC (sky130A_mr.drc)
./scripts/export_gds.sh                 # Xuất lại GDSII & round-trip DRC/LVS
./scripts/simulate_pex.sh pvt4          # Chạy mô phỏng Post-Layout (extract | tt | pvt4 | jitter)
python3 layout/scripts/render_toplevel.py  # Xuất lại ảnh minh họa từ layout/mag/
```
