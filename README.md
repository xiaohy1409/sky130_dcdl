# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B

Đồ án thiết kế mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên tiến trình mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**.

Repo gồm sơ đồ nguyên lý (**Xschem**), mô phỏng **Pre-Layout (Ngspice 45.2)**, **Layout Full-Custom (Magic 8.3.684 + Netgen LVS)**, trích xuất ký sinh **PEX (`PEX-C` / `PEX-RC`)**, mô phỏng **Post-Layout** và file **GDSII** đã kiểm tra DRC/LVS mức khối IP. Quy ước ghi nhận số liệu tuân theo [REPORTING_RULES.md](REPORTING_RULES.md).

---

## Hình Ảnh Layout & KLayout 2.5D

![Top-Level Full-Custom Layout](layout/images/dcdl_7bit_specB_toplevel_layout.png)

| KLayout 2.5D — Nhìn từ trên | KLayout 2.5D — Mặt cắt ngang |
| :---: | :---: |
| ![KLayout 2.5D Top](layout/images/GDSII1.png) | ![KLayout 2.5D Side](layout/images/GDSII_2.png) |

---

## Kết Quả Mô Phỏng & Kiểm Chứng (Spec B)

*Quy ước phân loại kết quả trong bảng:* **ĐÃ ĐO** (mô phỏng trực tiếp, có file nguồn), **NỘI SUY / TÍNH TOÁN** (tính từ tập mẫu đo theo công thức nêu rõ), **SUY ĐOÁN** (giả thuyết kỹ thuật chưa mô phỏng kiểm chứng). Tiêu chí tuyến tính chính của Spec B là **INL End-Point (`|INL_EP| ≤ 0.50 LSB`)**; số liệu **Best-Fit (OLS)** chỉ ghi kèm để tham khảo, không dùng thay thế tiêu chí End-Point.

### 1. Mô phỏng Pre-Layout — Schematic (`spec_b_work/`)

| Thông số (Spec B) | Yêu cầu | Kết quả & điều kiện đo | Nguồn & loại | Đánh giá |
| :--- | :---: | :--- | :--- | :--- |
| Độ phân giải | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| Max step (`17 góc PVT`, 128 mã/góc) | `≤ 1.50 ps` | `1.0810 ps` tại `SS 125°C, 1.62 V` (margin `0.419 ps`) | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| Avg LSB (`TT` 27°C, 1.80 V) | `≤ 1.00 ps` (`TT`) | `0.6865 ps` (`TT`, margin `0.314 ps`); cả 17 PVT: `0.4989 – 0.9976 ps` | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| Max `\|DNL\|` (`17 góc PVT`, 128 mã/góc) | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822`, max tại `FF 125°C 1.62 V`) | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| Max `\|INL_EP\|` (`17 góc PVT`, 128 mã/góc) | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB`: `SF 125°C 1.98 V = -0.4689` (margin `0.031 LSB`), `FF 125°C 1.62 V = +0.4674` (margin `0.033 LSB`), `TT = -0.1444` | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS (sát ngưỡng ở `SF/FF 125°C`)** |
| Đơn điệu (PVT + Monte Carlo) | `100%` | `17/17 PVT` (128 mã); `600/600 MC` (`ff/tt/ss_mm`, `N=200`/góc, 3 biên `k=15`, `\|μ\|+3σ ≤ 0.187 LSB`); `40/40 MC` đủ 128 mã (`TT_MM`, `Max\|INL_EP\| ≤ 0.273 LSB`) | **ĐÃ ĐO** ([mc600](spec_b_work/results/monte_carlo_summary.txt), [mc128](spec_b_work/results/monte_carlo_128codes_tt_mm_summary.txt)) | **PASS** *(trong phạm vi số mẫu đã chạy)* |
| Range `TT` / góc nhanh nhất (`FF -40°C, 1.98 V`) | `≥ 64.3 / ≥ 45.0 ps` | `87.19 ps` (`TT`, margin `+22.89 ps`) / `63.36 ps` (`FF -40°C`, margin `+18.36 ps`) | **ĐÃ ĐO** ([pvt17](spec_b_work/results/pvt_17/pvt17_fast_to_slow_summary.txt)) | **PASS** |
| Jitter `TRNOISE` (`N=500`, `NT=5 ps`, Code 127) | `≤ 100 fs rms` | `TT`: `45.02 ± 1.42 fs` (`95% CI [42.4, 48.0]`) · `SS 125°C`: `63.89 ± 2.02 fs` (`95% CI [60.2, 68.1]`) | **ĐÃ ĐO** ([jitter](spec_b_work/results/jitter_energy_summary.txt)) | **PASS (`TRNOISE`, mô hình nhiễu lõi)** |
| Jitter tham chiếu `.noise` tĩnh ($V_n/SR$ tại $V_M$) | *(tham khảo)* | `TT C127`: `64.78 fs` · **`SS 125°C C127`: `125.97 fs`** *(> 100 fs theo xấp xỉ tĩnh tách tầng)* | **ĐÃ ĐO / TÍNH TOÁN** ([jitter](spec_b_work/results/jitter_energy_summary.txt)) | **Vượt `100 fs` ở `SS` (ước lượng tĩnh)** |

*Chi tiết Pre-Layout xem tại [spec_b_work/docs/PRE_LAYOUT_REPORT.md](spec_b_work/docs/PRE_LAYOUT_REPORT.md) và [spec_b_work/README.md](spec_b_work/README.md).*

### 2. Layout Full-Custom, PEX & GDSII (`layout/`)

| Hạng mục & điều kiện | Kết quả đo (`sky130A`) | Nguồn & loại | Đánh giá |
| :--- | :--- | :--- | :--- |
| **Kích thước / Diện tích (`dcdl_7bit_specB`)** | `94.350 × 80.300 µm = 7,576.30 µm²` (`0.00758 mm²`, kiểm tra khớp giữa `.mag` và `.gds`) | **ĐÃ ĐO** ([gds_verify](layout/gds/gds_roundtrip_verify.log)) | Ghi nhận |
| **Magic `drc(full)` / Netgen LVS / Antenna** | `0` lỗi DRC · `Circuits match uniquely` (`31/31` dev, `35/35` net, `11/11` pin) · `0` lỗi Antenna | **ĐÃ ĐO** ([lvs](layout/lvs/dcdl_7bit_specB/lvs_report.out)) | **PASS** |
| **KLayout DRC & GDSII (`dcdl_7bit_specB.gds`)** | `1013 KB`, 32 cell · Round-trip Magic DRC `0`, LVS PASS · KLayout `sky130A_mr.drc` = `0` lỗi (`feol=true, beol=true, offgrid=true, seal=false, floating_met=false`) | **ĐÃ ĐO** ([klayout_drc](layout/gds/klayout_drc_dcdl_7bit_specB.log), [roundtrip](layout/gds/gds_roundtrip_verify.log)) | **PASS (mức khối IP)** |
| **Post-Layout `TT 27°C, 1.80 V` — `PEX-RC mr0` (128 mã)** | `Range=111.84 ps`, `LSB=0.8806 ps`, `MaxStep=0.9620 ps`, `Max\|DNL\|=0.0924 LSB (9→10)`, `INL_EP=+0.3402 (C70, margin 0.160)`, `INL_BF=-0.2172`, `Mono=128/128` | **ĐÃ ĐO** ([tt_summary](layout/pex/postlayout_tt_summary.txt)) | **PASS** |
| **Post-Layout `TT 27°C, 1.80 V` — `PEX-C` (`R=0`, coupling, 128 mã)** | `Range=83.64 ps`, `LSB=0.6586 ps`, `MaxStep=0.8190 ps`, `Max\|DNL\|=0.2436 LSB (67→68)`, **`INL_EP=-0.5895 LSB (C41)` (`13/128` mã > `0.50`, vượt `0.090 LSB`)** · `INL_BF=+0.4564` | **ĐÃ ĐO** ([tt_summary](layout/pex/postlayout_tt_summary.txt), [pexc_dat](layout/pex/postlayout_pex_c_tt_128codes.dat)) | **CHƯA ĐẠT `INL_EP`** |
| **Post-Layout `SS 125°C, 1.62 V` — `PEX-RC mr1000` (128 mã)** | `Range=160.81 ps`, `Avg LSB=1.2662 ps`, `MaxStep=1.3900 ps (5→6, margin 0.110 ps vs 1.50)`, `Max\|DNL\|=0.0978`, `INL_EP=+0.3515 (C70, margin 0.149)`, `Mono=128/128` | **ĐÃ ĐO** ([ss_128](layout/pex/postlayout_ss_125c_1p62v_128codes_summary.txt)) | **PASS (`MaxStep` còn `0.11 ps`)** |
| **Post-Layout `FF -40°C, 1.98 V` — `PEX-RC mr1000` (128 mã)** | `Range=82.83 ps` (margin `+37.83 vs 45.0`), `MaxStep=0.7070 ps`, `Max\|DNL\|=0.0841`, `INL_EP=+0.2552 (C70, margin 0.245)`, `Mono=128/128` | **ĐÃ ĐO** ([ff_m40_128](layout/pex/postlayout_ff_m40c_1p98v_128codes_summary.txt)) | **PASS** |
| **Post-Layout `FF 125°C, 1.62 V` — `PEX-RC mr1000` (128 mã)** | `Range=110.57 ps`, `MaxStep=0.9730 ps`, `Max\|DNL\|=0.1175`, **`INL_EP=+0.5291 LSB (C70)` (`3/128` mã > `0.50`: `C70/C62/C68`, vượt `+0.029 LSB ≈ 25 fs`)** · `INL_BF=-0.3270` | **ĐÃ ĐO** ([ff_125_128](layout/pex/postlayout_ff_125c_1p62v_128codes_summary.txt)) | **CHƯA ĐẠT `INL_EP`** |
| **Post-Layout `SF 125°C, 1.98 V` — `PEX-RC mr1000` (38 đo + 90 nội suy)** | `Range=109.80 ps` (đo), `MaxStep=0.9231 ps`, `Max\|DNL\|=0.0677`, `INL_EP=-0.2221 (C49)` (kể cả biên an toàn `±0.02` → `≤ 0.242`, margin `0.258 LSB`) | **ĐÃ ĐO + NỘI SUY** ([sf_38](layout/pex/postlayout_sf_125c_1p98v_38codes_summary.txt)) | **PASS (trong biên `±0.02 LSB`)** |
| **Post-Layout `FS 125°C, 1.62 V` — `PEX-RC mr1000` (38 đo + 90 nội suy + 9 mã đỉnh đo thật)** | `Range=137.90 ps` (đo), `MaxStep=1.2066 ps`, `Max\|DNL\|=0.1112`, **`INL_EP=+0.4968 LSB @ C70`** đo trực tiếp (nội suy `+0.4997`; cả 9 mã đỉnh đều `< 0.50`, còn **margin `0.0032 LSB ≈ 3.5 fs`**) | **ĐÃ ĐO (đỉnh) + NỘI SUY** ([fs_38](layout/pex/postlayout_fs_125c_1p62v_38codes_summary.txt)) | **PASS, sát ngưỡng (`0.003 LSB`)** |
| **Post-Layout MC Mismatch (`PEX-RC mr1000`, `FF_MM -40°C`, `N=52`)** | Biên `63→64` (`k=15`): `Range=82.90 ± 0.27 ps`, `DNL=-0.0463 ± 0.0348 LSB` (`95% CI 1σ=[0.0292, 0.0432]`), `Min 3σ=-0.1508`, `Mono=52/52` | **ĐÃ ĐO** ([mc_post](layout/pex/postlayout_mc_ff_mm_summary.txt)) | **PASS (`N=52`, 1 biên)** |
| **Post-Layout Jitter `TRNOISE` (`NT=5 ps`, Code 127)** | `PEX-C` (`N=500`): `TT 42.98 ± 1.36 [40.5, 45.8]`, `SS 64.93 ± 2.06 [61.1, 69.2] fs` · `PEX-RC mr1000` (`N=200`): `TT 60.11 ± 3.01 [54.7, 66.7]`, **`SS 85.75 ± 4.30 fs [78.1, 95.1]`** *(biên trên 95% CI còn margin `4.9 fs`)* | **ĐÃ ĐO** ([pex_jitter](layout/pex/postlayout_jitter_energy_summary.txt), [checks](layout/pex/postlayout_jitter_method_checks.txt)) | **PASS (`TRNOISE`, `PEX-RC SS` sát ngưỡng)** |
| **Post-Layout `.noise` tĩnh tham chiếu ($V_n/SR$ tại $V_M$, C127)** | `PEX-C`: `TT 69.06 / SS 138.16 fs` · `PEX-RC`: `TT 89.99 / SS 169.93 fs` *(mô hình gộp tách tầng, vượt `100 fs` tại `SS`)* | **ĐÃ ĐO / TÍNH TOÁN** ([pex_jitter](layout/pex/postlayout_jitter_energy_summary.txt)) | **Vượt `100 fs` ở `SS` (ước lượng tĩnh)** |

*Chi tiết phân tích ký sinh, tách 3 thành phần trễ (`+75.70 ps`) và kiểm tra phương pháp xem tại [layout/README.md](layout/README.md).*

---

## Cấu Trúc Thư Mục

```text
sky130_dcdl/
├── REPORTING_RULES.md      # 8 nguyên tắc ghi nhận số liệu & viết báo cáo
├── scripts/                # Bộ Bash script chạy nhanh (GUI, DRC/LVS, PEX, GDSII, GitHub)
│   └── README.md           # Hướng dẫn chi tiết từng script & lưu ý RAM
├── layout/                 # Full-Custom Layout, PEX & GDSII (Magic + Netgen + KLayout)
│   ├── mag/                # 41 file .mag (top-level dcdl_7bit_specB & toàn bộ subcell)
│   ├── lvs/                # Báo cáo Netgen LVS (lvs_report.out)
│   ├── pex/                # Netlist PEX-C / PEX-RC, script Python & kết quả Post-Layout
│   ├── gds/                # dcdl_7bit_specB.gds + log export & kiểm tra DRC/LVS
│   ├── images/             # Ảnh top-level, floorplan & KLayout 2.5D
│   ├── scripts/            # Script gốc (run_drc_lvs.sh, view_gds_klayout.sh, run_klayout_drc.sh, render_toplevel.py)
│   └── README.md           # Chi tiết Layout / PEX / GDSII
├── spec_b_work/            # Schematic & kết quả mô phỏng Pre-Layout
│   ├── xschem/             # Schematic (.sch), symbol (.sym) và xschemrc
│   ├── spice/              # Netlist SPICE & testbench
│   ├── scripts/            # Script Python mô phỏng PVT, Monte Carlo, Jitter
│   ├── results/            # Dữ liệu đo (.dat, .json, .txt) và biểu đồ PNG
│   ├── docs/               # Tài liệu thiết kế & báo cáo Pre-Layout
│   └── run.sh              # Script chạy mô phỏng Pre-Layout
├── DCDL_spec_2_nhom.pdf    # Đề bài & chỉ tiêu kỹ thuật Spec B
├── DCDL_spec_2_nhom.xlsx
├── xschemrc                # Cấu hình Xschem ở thư mục gốc
└── README.md
```

---

## Cách Chạy Nhanh

```bash
git clone https://github.com/xiaohy1409/sky130_dcdl.git
cd sky130_dcdl

# 1. Mở giao diện thiết kế & xem GDSII
./scripts/schematic.sh                   # Mở Xschem (top-level dcdl_7bit_specB.sch)
./scripts/layout.sh                      # Mở Magic (-d XR)
./scripts/gdsii.sh                       # Mở GDSII bằng KLayout (nạp sẵn sky130A.lyp)

# 2. Kiểm tra DRC / LVS & xuất GDSII
./scripts/drc_lvs.sh                     # Magic drc(full) + Netgen LVS
./scripts/klayout_drc.sh                 # KLayout DRC (sky130A_mr.drc, mức khối IP)
./scripts/export_gds.sh                  # Xuất GDSII & kiểm tra ngược (round-trip)

# 3. Chạy mô phỏng Pre-Layout & Post-Layout PEX
./scripts/simulate.sh pvt                # Pre-Layout 17 góc PVT (128 mã/góc)
./scripts/simulate_pex.sh pvt10          # Post-Layout 5 góc PVT x 10 mã (minresist 1000)
./scripts/simulate_pex.sh corner128 --corner SS_125C_1p62V

# 4. Kiểm tra trước khi đẩy lên GitHub
./scripts/push_github.sh --check
```

*(Các script và file `.magicrc` / `xschemrc` tự động dò `sky130A` tại `$PDK_ROOT`, `/usr/local/share/pdk`, `/usr/share/pdk`, `/foss/pdks`, `~/.volare` và `~/.ciel`.)*

---

## Chưa Kiểm Chứng / Hạn Chế

1. **Tụ ghép kết hợp điện trở (`PEX-RC + coupling`) trên Magic 8.3.684:** Kiểm toán tụ ([postlayout_diagnostics_pex_and_delay.txt](layout/pex/postlayout_diagnostics_pex_and_delay.txt)) xác nhận lỗi đếm đôi tụ ghép trên dây clock (`1.50× – 1.75×`) đồng thời mất tụ ghép trên một số dây điều khiển (`T1/T8: 0.41× – 0.44×`, Magic Issue #550). Hiện mới đánh giá tách rời trên `PEX-C` (có coupling, `R = 0`) và `PEX-RC` (`extract no coupling`, có `R`), chưa có netlist hội tụ đồng thời cả `R` lẫn coupling đúng vật lý.
2. **Hai trường hợp Post-Layout chưa đạt `INL_EP ≤ 0.50 LSB` và một góc sát ngưỡng:** `PEX-C TT` (`-0.5895 LSB`) và `PEX-RC FF 125°C, 1.62 V` (`+0.5291 LSB`) chưa đạt tiêu chí End-Point; `PEX-RC FS 125°C, 1.62 V` đạt nhưng sát ngưỡng (`+0.4968 LSB`, margin `0.0032 LSB`). Layout hiện chưa sửa lại để khắc phục các góc này.
3. **Độ phủ góc PVT & Monte Carlo ở Post-Layout:** Mới chạy đủ 128 mã ở 4 góc (`TT`, `SS 125°C`, `FF -40°C`, `FF 125°C`), chạy 38 mã đo + 90 mã nội suy ở `SF 125°C` và `FS 125°C` (+9 mã đỉnh đo trực tiếp cho `FS`); 11 góc còn lại trong bảng 17 PVT chưa chạy Post-Layout. Monte Carlo Post-Layout mới kiểm tra 1 biên chuyển `63→64` ở `FF_MM` (`N = 52`), chưa chạy đủ 128 mã hay `SS_MM`/`TT_MM`.
4. **Giới hạn mô hình Jitter và độ hội tụ bước `2 ps`:** `TRNOISE` mới bơm nhiễu trắng dừng (hiệu chuẩn tại `100 MHz`, phân cực $V_M$) vào 4 nút tín hiệu lõi (`MID0, STG1, MID1, OUT`) với nguồn `VDD` lý tưởng — chưa bao gồm nhiễu nguồn `VDD`, nhiễu $1/f$, nhiễu từ bộ giải mã `decoder_4to15` và tầng đệm ngoài. Trên `PEX-RC SS`, phép kiểm tra bước `NT = 2 ps` (`101.02 ± 13.26 fs`, `N = 30`) so với `NT = 5 ps` (`85.75 ± 4.30 fs`, `N = 200`) tuy chưa có khác biệt có ý nghĩa thống kê (`~1.1σ`) nhưng sai số mẫu `N = 30` còn lớn nên chưa đủ cơ sở khẳng định đã hội tụ theo bước thời gian.
5. **Kiểm tra DRC mức khối IP & điện di chuyển:** KLayout DRC chạy với `seal=false, floating_met=false` (chưa kiểm tra seal-ring, metal fill / mật độ kim loại toàn chip) và chưa chạy phân tích electromigration (EM) hay mô phỏng trong hệ thống TI-ADC thực tế.
