# Full-Custom Layout — 7-bit DCDL (Spec B, SKY130A)

Thư mục lưu toàn bộ layout full-custom của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced TG + PMOS MOSCAP DCDL** trên tiến trình **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**, thiết kế bằng **Magic 8.3** và kiểm tra tương đương mạch bằng **Netgen LVS**.

## 1. Minh họa Top-Level (`dcdl_7bit_specB.mag`)

![Top-Level Full-Custom Layout](images/dcdl_7bit_specB_toplevel_layout.png)

![Exact-Scale Architectural Floorplan](images/dcdl_7bit_specB_floorplan.png)

- **Kích thước thực tế (từ `dcdl_7bit_specB.mag`):** `93.925 µm × 76.805 µm = 7,213.9 µm²` (`0.0072 mm²`, tỉ lệ khung `1.22 : 1`).
- **Tổ chức tầng kim loại (Manhattan routing):**
  - `locali`, `metal1`: kết nối nội bộ subcell và thanh nguồn từng hàng (`VDD`/`VSS`).
  - `metal2`: dây ngang nội bộ và chuyển làn ở hành lang giữa khối Digital/Analog.
  - `metal3`: trục điều khiển chạy dọc (`T1..T15`, `A2, A1, A0`).
  - `metal4`: vòng nguồn bản to bao quanh toàn chip (vòng ngoài `VDD`, vòng trong `VSS`) và 2 vòng đồng hồ đối xứng `MID0` / `MID1` nhằm giảm điện trở và điện dung ký sinh.
- **Cách ly nhiễu nền:** hành lang rộng `~4 µm` có thanh **`ptap` (`VSS`) Guard Bar** liên tục ngăn cách khối số (`decoder_4to15`, `3 × buf_2x`) với lõi trễ tương tự phía dưới.
- **Đường clock gập chữ U (Folded U-turn):** `IN → Inv_drv0 → MID0 (m4) → Inv_buf0 → STG1 (m1 ngắn ở mép phải) → Inv_drv1 → MID1 (m4) → Inv_buf1 → OUT`, giúp Stage 1 và Stage 2 đối xứng hoàn toàn và rút ngắn tối đa dây nối liên tầng `STG1`.

---

## 2. Bảng Trạng Thái Kiểm Chứng Các Khối Layout

Mọi kích thước dưới đây được đo trực tiếp từ file `.mag` (`grid = 0.05 µm`), kiểm tra bằng chế độ **`drc(full)`** và **Netgen LVS** so với netlist schematic đã đóng băng trong `../spice/`.

| STT | Cell (`layout/mag/`) | Kích thước (`W × H`, µm) | Diện tích (µm²) | Full DRC | Netgen LVS | Ghi chú |
| :-: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `inv_1x` | `5.050 × 7.600` | `38.38` | `0` lỗi | **PASS** | `P 16 µm / N 8 µm (nf=8)` — [report](lvs/inv_1x/lvs_report.out) |
| 2 | `nor2` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** | `P 2.0 µm / N 0.5 µm` — [report](lvs/nor2/lvs_report.out) |
| 3 | `nand2` | `5.150 × 7.600` | `39.14` | `0` lỗi | **PASS** | `P 8.0 µm / N 8.0 µm` — [report](lvs/nand2/lvs_report.out) |
| 4 | `buf_2x` | `9.615 × 7.600` | `73.07` | `0` lỗi | **PASS** *(qua decoder)* | Ghép `2 × inv_1x` |
| 5 | **`decoder_4to15`** | `67.300 × 38.430` | `2,586.34` | `0` lỗi | **PASS** | 66 cổng, 21 port (`B3..B0, T1..T15`) — [report](lvs/decoder_4to15/lvs_report.out) |
| 6 | `tg_cap_unit` | `1.900 × 7.600` | `14.44` | `0` lỗi | **PASS** *(qua bank)* | `XMCAP (P 0.42)` + `TG (P 2.10 / N 1.15)` |
| 7 | `inv_4_2` | `2.000 × 7.600` | `15.20` | `0` lỗi | **PASS** *(qua bank)* | `P 4.0 µm (2.0×2) / N 2.0 µm (1.0×2)` |
| 8 | **`cap_bank_8x`** | `17.155 × 7.600` | `130.38` | `0` lỗi | **PASS** | 28 linh kiện, 15 nút, thuần `m1` nội bộ — [report](lvs/cap_bank_8x/lvs_report.out) |
| 9 | **`cap_bank_8x_lsb`** | `19.625 × 7.600` | `149.15` | `0` lỗi | **PASS** | 32 linh kiện, 19 nút (`EN_T, A2, A1, A0`) — [report](lvs/cap_bank_8x_lsb/lvs_report.out) |
| 10 | **`inv_drv`** | `10.310 × 8.000` | `82.48` | `0` lỗi | **PASS** | `P 50 µm / N 20 µm (nf=20)`, 5 `polycont` + `li1` |
| 11 | **`inv_buf`** | `9.610 × 8.000` | `76.88` | `0` lỗi | **PASS** | `P 45 µm / N 18 µm (nf=18)`, 5 `polycont` + `li1` |
| 12 | **`dcdl_7bit_specB`** *(Top)* | `93.925 × 76.805` | `7,213.91` | *WIP* | *WIP* | Đã đặt đủ 24 subcell, vòng `m4` nguồn + `MID0/MID1` + `ptap` + `A2..A0`, đang nối nốt `T3..T15` & 11 port top-level |

---

## 3. Hướng Dẫn Mở Xem & Chạy Kiểm Tra Nhanh

> `.magicrc` và `scripts/run_drc_lvs.sh` tự động dò PDK `sky130A` tại `$PDK_ROOT`, `/usr/local/share/pdk/sky130A` (VM), `/usr/share/pdk/sky130A`, `/foss/pdks/sky130A`, `~/.volare` và `~/.ciel`.

### Mở layout trong Magic
```bash
cd layout/mag
magic -d XR dcdl_7bit_specB.mag        # Khuyến nghị dùng -d XR (Cairo) để hiển thị rõ màu & chữ port
# Hoặc mở riêng từng subcell:
magic -d XR decoder_4to15.mag
magic -d XR cap_bank_8x_lsb.mag
```

### Chạy lại Full DRC + Netgen LVS cho bất kỳ subcell nào
```bash
cd layout
./scripts/run_drc_lvs.sh decoder_4to15
./scripts/run_drc_lvs.sh cap_bank_8x
./scripts/run_drc_lvs.sh cap_bank_8x_lsb
```

### Tự xuất lại hình minh họa Top-Level sau khi chỉnh sửa `.mag`
```bash
python3 layout/scripts/render_toplevel.py
```
*(Yêu cầu `python3-cairo`; xuất trực tiếp ra `layout/images/` từ hình học thật trong `layout/mag/`.)*
