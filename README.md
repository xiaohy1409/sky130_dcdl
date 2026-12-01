# SKY130 7-bit Digitally Controlled Delay Line (DCDL) — Spec B

Thiết kế và kiểm chứng toàn diện **7-bit Segmented (`4T + 3B`) 2-Stage Balanced TG + PMOS MOSCAP DCDL** trên công nghệ mã nguồn mở **SkyWater 130 nm (`sky130A`, `VDD = 1.8 V`)** cho ứng dụng hiệu chỉnh *timing-skew* trong **TI-ADC**.

- **Trạng thái:** **10/10 chỉ tiêu Spec B ĐẠT (Schematic Sign-off)** — 0 lỗi ERC, đã kiểm chứng tương thích trực tiếp trên cả Linux bản địa và máy ảo Debian 12 VirtualBox (`/usr/local/share/pdk/sky130A`).

![Kiến trúc 7-bit DCDL 2 tầng cân bằng 4T+3B](results/slide_schematics/arch_4t3b_2stage.png)

---

## 1. Bảng Nghiệm Thu Tổng Hợp (Spec B — Schematic Sign-off)

| STT | Thông số | Mục tiêu (Spec B) | Kết quả đo (SKY130) | Trạng thái |
| :-: | :--- | :---: | :---: | :-: |
| 1 | Tổng số bit | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | `0.913 ps` (SS 125°C, 1.62 V) | **PASS** |
| 3 | LSB trung bình (TT) | `≤ 1.00 ps` | `0.581 ps` | **PASS** |
| 4 | Max \|DNL\| (5 góc PVT) | `≤ 0.30 LSB` | `0.097 – 0.133 LSB` | **PASS** |
| 5 | Max \|INL\| (5 góc PVT) | `≤ 0.50 LSB` | `0.257 – 0.452 LSB` | **PASS** |
| 6 | Đơn điệu (PVT + MC 3σ) | `100%` | `100%` (9/9 PVT & `200/200` MC) | **PASS** |
| 7 | Range ở worst corner | `≥ 45.0 ps` | `55.04 ps` (FF −40°C, 1.98 V) | **PASS** |
| 8 | Range danh định (TT) | `≥ 64.3 ps` | `73.80 ps` | **PASS** |
| 9 | Jitter DCDL (Transient Noise) | `≤ 100 fs rms` | `45.91 fs` (TT) / `57.81 fs` (SS 125°C) | **PASS** |
| 10 | Năng lượng / lần chuyển (TT) | `TBD (ghi nhận)` | `1328 → 2588 fJ` (`Code 0 → 127`) | **Ghi nhận** |

### Kết quả kiểm chứng chi tiết
- **9 góc PVT (sắp xếp Nhanh nhất `FF` → Danh định `TT` → Chậm nhất `SS`):** `5/5` góc chuẩn PASS, `8/9` góc biên chéo PASS (`Max |DNL| ≤ 0.143 LSB` trên cả 9 góc) → xem [results/pvt_128/comparison_summary.txt](results/pvt_128/comparison_summary.txt).
- **Jitter (BSIM4 `.noise` PSD + 500 chu kỳ `TRNOISE` Gaussian) & Energy:** xem [results/jitter_energy_summary.txt](results/jitter_energy_summary.txt) và hình [results/jitter_noise_psd_and_hist.png](results/jitter_noise_psd_and_hist.png).
- **Monte Carlo Mismatch (`sky130.lib.spice tt_mm`, `N = 200` mẫu):** `200/200` đơn điệu 100%, `3σ` thuần `≤ 0.144 LSB`, `|μ| + 3σ ≤ 0.207 LSB ≤ 0.30 LSB` → xem [results/monte_carlo_summary.txt](results/monte_carlo_summary.txt) và hình [results/monte_carlo_histograms.png](results/monte_carlo_histograms.png).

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
./run.sh mc          # Chạy 200 mẫu Monte Carlo Mismatch (tt_mm)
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
| **`monte_carlo_200runs.raw`** | DNL (`7→8, 63→64, 119→120`) và Range qua 200 mẫu Monte Carlo | `gaw results/monte_carlo_200runs.raw` |
