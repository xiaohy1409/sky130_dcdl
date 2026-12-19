# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B (Final Release)

Repository hoàn chỉnh **bản Final** của mạch **7-bit Segmented (`4T + 3B`) 2-Stage Balanced Asymmetric-TG + PMOS MOSCAP DCDL** trên công nghệ mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)**, bao gồm đầy đủ **Schematic (`r7_even_nf`)**, **Pre-Layout Sign-Off (17 PVT + 600 MC + Jitter)**, **Full-Custom Layout (`DRC=0`, `LVS PASS`, `Antenna=0`)**, **PEX Post-Layout (`PEX-C` & `PEX-RC`)** và **GDSII đã kiểm tra ngược (round-trip)**.

---

## Tổng Quan Hình Ảnh Bản Final

![Top-Level Full-Custom Layout](layout/images/dcdl_7bit_specB_toplevel_layout.png)

| KLayout 2.5D — Nhìn từ trên | KLayout 2.5D — Mặt cắt ngang tầng kim loại |
| :---: | :---: |
| ![KLayout 2.5D Top](layout/images/GDSII1.png) | ![KLayout 2.5D Side](layout/images/GDSII_2.png) |

---

## Tóm Tắt Nghiệm Thu (Spec B — Team B)

### 1. Pre-Layout Schematic (`spec_b_work/`, bản đóng băng `r7_even_nf`)
| Thông số (Spec B) | Mục tiêu | Kết quả đo (`r7_even_nf`) | Đánh giá |
| :--- | :---: | :---: | :-: |
| Độ phân giải | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| Max step (17 góc PVT) | `≤ 1.50 ps` | `1.0810 ps` (`SS 125°C, 1.62 V`) | **PASS** |
| LSB trung bình (`TT`) | `≤ 1.00 ps` | `0.6865 ps` (`0.4989 – 0.9976 ps` cả 17 PVT) | **PASS** |
| Max `\|DNL\|` (17 góc PVT) | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822 LSB`) | **PASS** |
| Max `\|INL\|` (17 góc PVT) | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB` (`[-0.469, +0.467]`) | **PASS** |
| Đơn điệu (17 PVT + MC `3σ`) | `100%` | `17/17 PVT` & `600/600 MC` (lề `≥ 19.7σ`) | **PASS** |
| Range danh định (`TT`) / Worst (`FF -40°C`) | `≥ 64.3 / ≥ 45.0 ps` | `87.19 ps` / `63.36 ps` | **PASS** |
| Jitter (`TRNOISE` 500 chu kỳ @ C127) | `≤ 100 fs rms` | `46.38 fs` (`TT`) / `56.82 fs` (`SS 125°C`) | **PASS** |

*Chi tiết báo cáo Pre-Layout: [spec_b_work/docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md](spec_b_work/docs/PRE_LAYOUT_SIGNOFF_REPORT_r7_even_nf.md) | Báo cáo tuần 11: [spec_b_work/docs/report_tuan11.pdf](spec_b_work/docs/report_tuan11.pdf).*

### 2. Full-Custom Layout, Post-Layout PEX & GDSII (`layout/`)
| Hạng mục | Kết quả đo thực tế (`sky130A`) | Trạng thái |
| :--- | :--- | :-: |
| **Kích thước / Diện tích (`dcdl_7bit_specB`)** | **`94.350 × 80.300 µm = 7,576.30 µm²`** (`0.00758 mm²`) | — |
| **Magic `drc(full)` / Netgen LVS / Antenna** | **`0` lỗi DRC** · **`Circuits match uniquely`** (`31/31` dev, `35/35` net, `11/11` pin) · **`0` lỗi Antenna** | **PASS** |
| **Post-Layout TT 128 mã (`PEX-RC`, `minresist 0`)** | `td0=223.85`, `td127=335.69`, `Range=111.84 ps`, `LSB=0.8806 ps`, `MaxStep=0.9620 ps`, `Max\|DNL\|=0.0924 LSB`, `PeakINL=+0.3402 LSB`, `Mono=128/128` | **PASS** |
| **Post-Layout 4 góc PVT (`PEX-RC mr1000`, 10 mã biên)** | `SS`: `Range=160.81`, `MaxBndStp=1.2930 ps`; `FF -40°C`: `82.83 ps`; `FF 125°C 1.62V`: `INL_est=+0.5291` (\*); `SF 125°C 1.98V`: `INL_est=-0.2081`; `Mono=YES` | **\*1 góc chéo** |
| **Post-Layout Jitter (`TRNOISE` @ Code 127)** | `PEX-RC`: **`57.19 fs` (`TT`) / `82.74 fs` (`SS`)** · `PEX-C`: `42.34 fs` (`TT`) / `64.42 fs` (`SS`) | **PASS (`≤ 100 fs`)** |
| **GDSII (`layout/gds/dcdl_7bit_specB.gds`)** | `1013 KB`, 32 cell · **Round-trip `drc(full) = 0`, KLayout DRC (`sky130A_mr.drc`) = `0`, Netgen LVS PASS** | **PASS** |

*Chi tiết xem tại [layout/README.md](layout/README.md).*

---

## Cấu Trúc Thư Mục Bản Final

```text
sky130_dcdl/
├── scripts/                # Bộ Bash script gọn nhẹ (mở GUI, DRC/LVS, PEX, GDSII, GitHub)
│   └── README.md           # Bảng hướng dẫn nhanh từng script
├── layout/                 # Full-Custom Layout, PEX, GDSII (Magic + Netgen + KLayout)
│   ├── mag/                # 41 file .mag (top-level dcdl_7bit_specB & toàn bộ subcell)
│   ├── lvs/                # Báo cáo chính thức Netgen LVS (lvs_report.out)
│   ├── pex/                # Netlist PEX-C / PEX-RC, script Python portable & kết quả Post-Layout
│   ├── gds/                # dcdl_7bit_specB.gds + log export & kiểm tra ngược (round-trip)
│   ├── images/             # Ảnh top-level, floorplan & KLayout 2.5D
│   ├── scripts/            # Script gốc (run_drc_lvs.sh, view_gds_klayout.sh, run_klayout_drc.sh, render_toplevel.py)
│   └── README.md           # Báo cáo chi tiết Layout / PEX / GDSII
├── spec_b_work/            # Schematic Sign-Off & tài liệu Pre-Layout (r7_even_nf)
│   ├── xschem/             # Schematic (.sch), symbol (.sym) và xschemrc tự dò PDK
│   ├── spice/              # Netlist SPICE & testbench đóng băng
│   ├── scripts/            # Script Python mô phỏng PVT, Monte Carlo, Jitter
│   ├── results/            # Dữ liệu đo (.dat, .csv, .txt) và biểu đồ PNG
│   ├── docs/               # Báo cáo nghiệm thu .md & report_tuan11.pdf
│   └── run.sh              # Runner nhanh Pre-Layout
├── DCDL_spec_2_nhom.pdf    # Đề bài & chỉ tiêu kỹ thuật Spec B
├── DCDL_spec_2_nhom.xlsx
├── xschemrc                # File cấu hình Xschem portable ở gốc repo
└── README.md
```

---

## Hướng Dẫn Sử Dụng Nhanh (1 Lệnh)

```bash
git clone https://github.com/xiaohy1409/sky130_dcdl.git
cd sky130_dcdl

# 1. Mở giao diện thiết kế & xem GDSII
./scripts/schematic.sh                   # Mở Xschem (top-level dcdl_7bit_specB.sch)
./scripts/layout.sh                      # Mở Magic (-d XR)
./scripts/gdsii.sh                       # Mở GDSII bằng KLayout (nạp sẵn sky130A.lyp)

# 2. Kiểm tra DRC / LVS & xuất GDSII
./scripts/drc_lvs.sh                     # Magic drc(full) + Netgen LVS
./scripts/klayout_drc.sh                 # KLayout DRC (sky130A_mr.drc)
./scripts/export_gds.sh                  # Xuất GDSII & kiểm tra ngược (round-trip)

# 3. Chạy mô phỏng Pre-Layout & Post-Layout PEX
./scripts/simulate.sh pvt                # 5 góc PVT chuẩn (128 mã/góc)
./scripts/simulate_pex.sh pvt4           # Post-Layout 4 góc PVT (minresist 1000)

# 4. Kiểm tra & đẩy lên GitHub
./scripts/push_github.sh --check
```

*(Toàn bộ script và file `.magicrc` / `xschemrc` đều tự động dò `sky130A` tại `$PDK_ROOT`, `/usr/local/share/pdk`, `/usr/share/pdk`, `/foss/pdks`, `~/.volare` và `~/.ciel`.)*
