# Quy trình Thiết kế, Tối ưu & Nguyên lý Hoạt động DCDL 7-bit (Spec B — SKY130)

Tài liệu này tóm tắt trọn vẹn **lộ trình từ mạch nền `SCI_TG_5bit.sch` đến mạch hoàn chỉnh `dcdl_7bit_specB`** (Pre-Layout 17 góc PVT, Monte Carlo, Jitter, Full-Custom Layout, trích xuất PEX Post-Layout và xuất GDSII), kèm phần giải thích nguyên lý để tiện đọc lại khi viết báo cáo và thuyết trình.

---

## Phần 1 — Phân tích đầu bài (Spec B) & Các nút thắt kỹ thuật

| STT | Thông số Spec B | Mục tiêu | Điều kiện đo | Đánh giá kỹ thuật trên SKY130 (130 nm) |
|---:|---|---|---|---|
| 1 | Tổng số bit | ≤ 7 bit | Cứng | Bắt buộc dùng **đúng 7 bit** (128 mã, 127 bước). Nếu dùng 6 bit (63 bước) thì $\text{LSB} \ge 64.3/63 = 1.02\text{ ps} > 1.0\text{ ps}$ (vi phạm mục 3). |
| 2 | Max step (gồm DNL) | ≤ 1.5 ps | Cạnh lên, mọi PVT | Góc nguy hiểm nhất là **SS, 125°C, 1.62 V** (bước trễ giãn mạnh so với TT). |
| 3 | LSB trung bình | ≤ 1.0 ps | Cạnh lên, TT | Bước `~0.6–0.9 ps` nhỏ hơn nhiều so với trễ 1 cổng inverter 130 nm → phải dùng điều chỉnh điện dung mịn (SCI). |
| 4 | Max \|DNL\| | ≤ 0.3 LSB | Cạnh lên, mọi PVT | **Nút thắt #1:** Gắt gấp ~3 lần Spec A (`0.8 LSB`). |
| 5 | Max \|INL\| | ≤ 0.5 LSB | Mọi PVT | **Nút thắt #1:** Cả dải 127 bước không được võng quá `±0.5 LSB`. |
| 6 | Monotonic | Đạt | PVT + MC 3σ | Mọi bước tăng `code → code+1` bắt buộc dương 100% kể cả khi có mismatch. |
| 7 | Range worst corner | ≥ 45 ps | FF (−40°C, 1.98 V) & SS (125°C, 1.62 V) | Góc làm Range thu hẹp nhất là **FF (−40°C, 1.98 V)**. |
| 8 | Range danh định | ≥ 64.3 ps | TT, 27°C, 1.80 V | Nên giữ biên dự phòng để tránh hụt dải sau khi cộng ký sinh. |
| 9 | Jitter DCDL (rms) | ≤ 0.1 ps (100 fs) | Transient noise / `.noise` | **Nút thắt #2:** Rất gắt trên 130 nm → cần ít tầng inverter, driver đủ mạnh để giữ slew rate cao và giảm $k_B T/C$. |
| 10 | Năng lượng / lần chuyển | TBD | Chỉ ghi nhận | Có thể tăng kích thước `W` hợp lý để đổi lấy biên an toàn cho Jitter và MC 3σ. |

---

## Phần 2 — Chẩn đoán mạch nền `SCI_TG_5bit.sch` (7-bit Binary TG + NMOS MOSCAP)

Mạch gốc dùng **2 inverter nối tiếp**, nút giữa `MID` gánh 7 nhánh nhị phân `TG + NMOS MOSCAP` với `W = 0.5, 1, 2, 4, 8, 16, 32 µm` (`nf = 1`).

- **Điểm làm tốt (được kế thừa):** Scale đồng bộ cả TG lẫn MOSCAP theo tỷ lệ `1:1` giúp hằng số thời gian nội bộ $R_{\text{on}} \cdot C_{\text{cap}}$ đồng đều → mạch đơn điệu ở TT và `Max |DNL| = 0.317 LSB`.
- **3 nguyên nhân khiến mạch gốc không đạt Spec B:**
  1. **INL = −3.39 LSB (vượt trần `0.5 LSB` gần 7 lần):** Dồn toàn bộ 127× tụ vào **1 nút duy nhất (`MID`)** làm delay tăng từ `83.7 → 218.7 ps` (2.6×). Cạnh xung tại `MID` bị chậm dần mạnh ở mã cao khiến tầng sau bị trễ cong lên.
  2. **Rủi ro mất Monotonic ở MC 3σ với 7-bit Binary:** Tại điểm chuyển `63 → 64`, mạch phải tắt 63 ô và bật 64 ô (`127` ô đổi trạng thái). Chỉ cần mismatch nhỏ giữa nhánh `A6` và `A0..A5` là bước nhảy bị tụt ngược.
  3. **Rủi ro Jitter > 100 fs & khó layout:** Driver `4/10.5 µm` gây jitter lớn ở mã cao; `W = 32 µm` để `nf = 1` không thuận lợi khi vẽ layout.

---

## Phần 3 — Quy trình thiết kế, tối ưu & hoàn thiện bản cuối

```text
[Mạch nền 7-bit Binary]
        │
        ▼ (1) Phân tầng 2-Stage + phát hiện bù INL bằng PMOS MOSCAP
[2-Stage Balanced PMOS MOSCAP — INL giảm 3.39 → 0.288 LSB]
        │
        ▼ (2) Impedance Scaling & tăng kích thước driver/buffer
[Giảm nhiễu kT/C & tăng slew rate — kéo Jitter xuống dưới 100 fs]
        │
        ▼ (3) Segmented 4T+3B cân bằng 2 tầng + kiểm chứng Monte Carlo
[16 khối cap_bank_8x — 600/600 mẫu MC đơn điệu 100%]
        │
        ▼ (4) Dựng Schematic 2 cấp + decoder_4to15 + xử lý Clock Feedthrough
[Tăng lực lái inv_1x (8/16 µm), nand2 (8/8 µm), thêm 3 cặp buf_2x cho A0..A2]
        │
        ▼ (5) Tinh chỉnh Asymmetric-TG + chuẩn hóa nf chẵn cho Layout
[TG 1.15/2.10 µm, CAP 0.42 µm, Inv 20/50 & 18/45 — 17/17 PVT PASS]
        │
        ▼ (6) Full-Custom Layout → DRC/LVS/Antenna → PEX Post-Layout → GDSII
[94.35 × 80.30 µm · Magic/KLayout DRC=0 · LVS PASS · GDSII Round-Trip PASS]
```

### Bước 1 — Phân tầng 2-Stage & tự bù INL bằng PMOS MOSCAP
- Chuyển từ dồn 127 ô trên 1 nút sang chia đôi thành **2 tầng đối xứng (`MID0` và `MID1`)** với các ô tụ đơn vị giống hệt nhau → **Max |DNL| giảm mạnh** và độ trễ cạnh bớt võng.
- **Phát hiện quan trọng:** Trên NMOS MOSCAP, cạnh xuống (`MID` đi lên) có độ tuyến tính tốt hơn cạnh lên tới ~10 lần nhờ đặc tuyến $C(V_G)$ tự bù ngược lại độ cong slew-rate của tầng đệm sau.
- Đổi sang **PMOS MOSCAP (`D = S = B = VDD`) đặt trên nút `MID` đi xuống** để chuyển hiệu ứng tự bù INL đó sang đúng **cạnh lên** theo yêu cầu Spec B, trong khi vẫn giữ **chỉ 2 tầng = 4 inverter tổng cộng** (tối ưu nhất cho Jitter). Kết quả ban đầu ở TT đã hạ **`Max |INL|` từ `3.39` xuống `0.288 LSB`**.

### Bước 2 — Impedance Scaling để giảm Jitter
- Đo phổ nhiễu bằng `.noise` BSIM4 và kiểm chứng bằng mô phỏng nhiễu miền thời gian `TRNOISE`.
- Với bản nhỏ ban đầu, Jitter mã 127 vượt `100 fs` do tụ tải nhỏ và độ dốc cạnh (`Slew Rate`) chưa đủ nhanh. Áp dụng nguyên lý **$v_{n,\text{rms}} \propto \sqrt{k_B T / C}$** và tăng đồng bộ lực lái của tầng `Inv_drv` / `Inv_buf` để giảm điện áp nhiễu tích phân đồng thời tăng độ dốc cạnh, giữ mismatch thấp theo định luật Pelgrom ($\sigma \propto 1/\sqrt{WL}$).

### Bước 3 — Segmented `4T + 3B` cân bằng 2 tầng & Monte Carlo
- Thay vì 7-bit Binary (tráo `63 → 64` đổi `127` ô) hay Full Thermometer (`128` dây điều khiển), mạch dùng **`4T + 3B`**:
  - 4 bit MSB (`A6..A3`) → qua `decoder_4to15` thành 15 dây Thermometer `T1..T15` (mỗi dây bật `8` ô `1x`).
  - 3 bit LSB (`A2..A0`) → bật trực tiếp `4, 2, 1` ô `1x` (+ `1` ô dummy khóa `VSS` = đủ `128` ô).
  - Điểm chuyển lớn nhất chỉ còn **`7 → 8` (`15` ô đổi trạng thái)** thay vì `127` ô.
- **Chia cân bằng 2 tầng:** Nếu dồn cả 8 ô `T1` lên `MID0` còn `A2..A0` lên `MID1`, bước nhảy chéo tầng `7 → 8` bị vọt DNL. Khi chia đều mỗi nhóm lên `MID0 / MID1` (`T_k = 4+4`, `A2 = 2+2`, `A1 = 1+1`, `A0 = 0+1`), tại mọi điểm chuyển lớn mỗi tầng chỉ đổi nhẹ → đạt **`600/600` mẫu PVT + MC (`ff/tt/ss_mm`) đơn điệu 100%**.

### Bước 4 — Dựng Schematic 2 cấp + `decoder_4to15` & xử lý Clock Feedthrough
- Tổ chức gọn trong `spec_b_work/xschem/`:
  - **Cấp 1:** `cap_bank_8x.sch` (`4+4` ô) và `cap_bank_8x_lsb.sch` (`4+2+1+1` ô), có inverter nội `inv_4_2` tạo tín hiệu đảo tại chỗ.
  - **Cấp 2 (Top-level):** `dcdl_7bit_specB.sch` gồm 4 inverter chính (`Inv_drv0/1`, `Inv_buf0/1`), 16 khối `cap_bank_8x*`, `decoder_4to15` và 3 bộ đệm `buf_2x` cho `A0..A2` (tổng **11 chân**: `IN, OUT, VDD, VSS, A0..A6`).
- Khi ghép `decoder_4to15`, lực lái nhỏ làm tụ $C_{gd}$ của 8 TG kéo tụt áp dây `T_k` khi `MID` chuyển cạnh nhanh (*clock feedthrough*). Tăng lực lái `inv_1x` lên **`8/16 µm`**, `nand2` lên **`8/8 µm`** và thêm 3 cặp buffer đồng bộ cho `A0..A2` đã giảm mạnh hiện tượng này trong mô phỏng.

### Bước 5 — Tinh chỉnh TG bất đối xứng & chuẩn hóa `nf` chẵn (bản cuối Pre-Layout)
- Khi quét đủ **17 góc PVT** (gồm cả 5 góc chuẩn và 12 góc biên chéo ở `−40°C / 125°C`, `1.62 V / 1.98 V`), việc cân chỉnh độc lập nhánh PMOS và NMOS của công tắc TG giúp cân tâm INL ở cả áp cao lẫn áp thấp.
- **Thông số bản cuối:**
  - `Inv_drv0 / Inv_drv1`: **PMOS `50.0 µm (nf=20)` / NMOS `20.0 µm (nf=20)`** (`L = 0.15 µm`, cùng `nf = 20` chẵn).
  - `Inv_buf0 / Inv_buf1`: **PMOS `45.0 µm (nf=18)` / NMOS `18.0 µm (nf=18)`** (`L = 0.15 µm`, cùng `nf = 18` chẵn).
  - Unit-cell (`×128`): **TG bất đối xứng `W_N = 1.15 µm / W_P = 2.10 µm`**, **PMOS MOSCAP `W_cap = 0.42 µm` (`L = 0.15 µm`)** — dùng thống nhất 1 mẫu cell duy nhất, toàn bộ kích thước tròn lưới `5 nm`.
  - `inv_4_2` (`×36`): `P 4.0 / N 2.0 µm (nf=2)`. `inv_1x` (`×50`): `P 16.0 / N 8.0 µm (nf=8)`.
- **Kết quả Pre-Layout (ĐÃ ĐO, [PRE_LAYOUT_REPORT.md](PRE_LAYOUT_REPORT.md)):** đạt `17/17` góc PVT (`|INL_EP| ∈ [-0.469, +0.467] LSB` — sát ngưỡng ở `SF/FF 125°C`, `Max |DNL| ≤ 0.1154 LSB`, `Avg LSB = 0.6865 ps` tại `TT`, `Max Step = 1.0810 ps`), đơn điệu `600/600` MC (3 biên `k=15`) và `40/40` MC đủ 128 mã (`TT_MM`), **`TRNOISE` Jitter (`N=500`, `NT=5 ps` @ C127) = `45.02 ± 1.42 fs` (`TT`) / `63.89 ± 2.02 fs` (`SS 125°C`)** (`.noise` tĩnh tại $V_M$: `64.78 / 125.97 fs`).

### Bước 6 — Full-Custom Layout, Kiểm chứng, PEX Post-Layout & GDSII
- Vẽ full-custom bằng **Magic 8.3.684** (`sky130A`, lưới `0.05 µm`), kích thước đo được **`94.350 × 80.300 µm = 7,576.30 µm²`** (`0.00758 mm²`).
- **Tổ chức layout:**
  - Đường clock gập chữ U (`IN → Inv_drv0 → MID0 → Inv_buf0 → STG1 → Inv_drv1 → MID1 → Inv_buf1 → OUT`) rút ngắn dây liên tầng `STG1` và giữ đối xứng Stage 1 / Stage 2.
  - Vòng nguồn `metal4` khép kín (`VDD` ngoài, `VSS` trong), 2 vòng đồng hồ đối xứng `MID0/MID1` bằng `metal4`, và thanh **`ptap` (`VSS`) Guard Bar** cách ly nhiễu nền giữa khối số (`decoder_4to15`, `3 × buf_2x`) với lõi trễ phía dưới.
  - Strap cổng `metal2` và via stack đôi trên cả 4 tầng đệm clock lớn (`inv_drv`, `inv_buf`).
- **Kiểm tra vật lý (mức khối IP):** **Magic `drc(full) = 0`**, **Netgen LVS `Circuits match uniquely`** (`31/31` device, `35/35` net, `11/11` pin), **Antenna `0` lỗi**, **KLayout DRC (`sky130A_mr.drc`, `feol=true, beol=true, offgrid=true, seal=false, floating_met=false`) = `0` lỗi**, **GDSII (`1013 KB`, 32 cell) round-trip DRC=0 / LVS PASS**.
- **Mô phỏng Post-Layout (`PEX-C` & `PEX-RC`, xem chi tiết [../../layout/README.md](../../layout/README.md)):**
  - `TT` đủ 128 mã: `PEX-RC mr0` đạt `Range = 111.84 ps`, `Avg LSB = 0.8806 ps`, `Max Step = 0.9620 ps`, `Max |DNL| = 0.0924 LSB`, `INL_EP = +0.3402 LSB`, đơn điệu `128/128`; riêng `PEX-C` (`R=0`, có coupling) cho **`INL_EP = -0.5895 LSB (C41)` — chưa đạt `≤ 0.50 LSB`** (`INL_BF = +0.4564`).
  - `5` góc PVT trên `PEX-RC mr1000`: đủ 128 mã ở `SS 125°C` (`Range = 160.81 ps`, `Max Step = 1.3900 ps`, `INL_EP = +0.3515`), `FF −40°C` (`Range = 82.83 ps`, `INL_EP = +0.2552`), **`FF 125°C 1.62 V` (`INL_EP = +0.5291 LSB @ C70` — chưa đạt `≤ 0.50 LSB`, 3/128 mã vượt ngưỡng)**; 38 mã đo + 90 mã nội suy ở `SF 125°C` (`INL_EP = -0.2221`, đạt) và **`FS 125°C` (`+0.4968 LSB @ C70` đo trực tiếp 9 mã vùng đỉnh — đạt, sát ngưỡng, margin `0.0032 LSB`)**.
  - Post-Layout MC (`PEX-RC mr1000`, `FF_MM`, `63→64`, `N=52`): `DNL = -0.0463 ± 0.0348 LSB` (`95% CI 1σ = [0.0292, 0.0432]`), đơn điệu `52/52`.
  - `TRNOISE` Jitter (`NT=5 ps`, Code 127): `PEX-RC` (`N=200`) đạt **`60.11 ± 3.01 fs`** (`TT`, `95% CI [54.7, 66.7]`) / **`85.75 ± 4.30 fs`** (`SS 125°C`, `95% CI [78.1, 95.1]` — biên trên sát ngưỡng `100 fs`, margin `4.9 fs`); `PEX-C` (`N=500`) đạt `42.98 ± 1.36 / 64.93 ± 2.06 fs`; ước lượng tĩnh `.noise` tại $V_M$ ở `SS` vượt `100 fs` (`138.16 / 169.93 fs`).

---

## Phần 4 — Nguyên lý hoạt động tổng thể của mạch `dcdl_7bit_specB`

### 1. Sơ đồ khối tổng thể

```text
                      ┌──────────────────────────────────────────────────────────┐
                      │                    dcdl_7bit_specB                       │
                      │                                                          │
  IN ───► [Inv_drv0] ─┼── MID0 ──► [Inv_buf0] ── STG1 ──► [Inv_drv1] ── MID1 ──► [Inv_buf1] ──► OUT
          (20/50 µm)  │     │      (18/45 µm)             (20/50 µm)     │       (18/45 µm)
           nf = 20    │     ▼      nf = 18                 nf = 20       ▼        nf = 18
                      │ ┌───────────────────┐                        ┌───────────────────┐
                      │ │ 8 × cap_bank_8x*  │                        │ 8 × cap_bank_8x*  │
                      │ │ (64 ô PMOSCAP:    │                        │ (64 ô PMOSCAP:    │
                      │ │  T1..T15 mỗi 4 ô, │                        │  T1..T15 mỗi 4 ô, │
                      │ │  A2:2, A1:1, dum) │                        │  A2:2, A1:1, A0:1)│
                      │ └─────────▲─────────┘                        └─────────▲─────────┘
                      │           └──────────────┬─────────────────────────────┘ │
                      │                          │ T1..T15 (15 dây)              │
  A[6:3] ─────────────┼──► [decoder_4to15] ──────┘                               │
  A[2:0] ─────────────┼──► [3 × buf_2x] ─────► A0_BUF, A1_BUF, A2_BUF            │
                      └──────────────────────────────────────────────────────────┘
```

### 2. Đường tín hiệu chính (Clock Path — 4 Inverter)
Khi cạnh lên **`IN` (`0 → 1.8 V`)** đi vào:
1. **`Inv_drv0` (`20/50 µm, nf=20`)** kéo nút **`MID0` đi XUỐNG (`1.8 → 0 V`)**. Tốc độ kéo xuống phụ thuộc tổng số ô tụ đang bật trên `MID0` (`0..63` ô).
2. **`Inv_buf0` (`18/45 µm, nf=18`)** đóng vai trò **tầng hồi phục cạnh (Slew-Rate Regenerator)**: nắn cạnh `MID0` thành cạnh **`STG1` đi LÊN (`0 → 1.8 V`)** sắc nét trước khi đưa sang tầng 2.
3. **`Inv_drv1` (`20/50 µm, nf=20`)** kéo nút **`MID1` đi XUỐNG (`1.8 → 0 V`)** giống hệt `MID0` (cùng chiều, cùng tải `0..64` ô, cùng cơ chế PMOS MOSCAP tự bù INL).
4. **`Inv_buf1` (`18/45 µm, nf=18`)** đảo lại lần cuối thành cạnh **`OUT` đi LÊN (`0 → 1.8 V`)**, cùng pha với `IN` và lái tải đầu ra.

### 3. Nguyên lý của 1 ô tụ đơn vị (`tg_cap_unit`)
Mỗi ô trong 128 ô gồm 3 transistor: **1 NMOS TG (`1.15 µm`) + 1 PMOS TG (`2.10 µm`) + 1 PMOS MOSCAP (`0.42 µm`, nối `D = S = B = VDD`)**:
- Khi **`EN = 0` (`ENB = 1`)**: Công tắc TG **ngắt** → tách tụ PMOS MOSCAP khỏi nút `MID`. `MID` chỉ thấy tụ ký sinh nhỏ cực máng của TG → độ trễ nhỏ nhất.
- Khi **`EN = 1` (`ENB = 0`)**: Công tắc TG **đóng** → nối cực Gate của PMOS MOSCAP vào nút `MID`. Mỗi khi `MID` sụt từ `1.8 → 0 V`, `Inv_drv` phải xả thêm đúng một lượng điện tích $\Delta Q_1$ → tăng thêm khoảng **`~0.69 ps`** (Pre-Layout) hoặc **`~0.88 ps`** (Post-Layout `PEX-RC`).
- Khi bật song song $k$ ô giống hệt nhau trên cùng nút điện áp, tổng điện tích cần xả tăng tuyến tính theo $k$, đồng thời chiều cong $C(V_G)$ của PMOS MOSCAP trên cạnh đi xuống **tự bù độ cong slew-rate** của tầng `Inv_buf`.

### 4. Nguyên lý giải mã số `Segmented 4T + 3B` (`decoder_4to15`)
- 7 bit đầu vào `A[6:0]` biểu diễn mã `code = 0..127`:
  $$\text{code} = 8 \times \underbrace{(A_6 A_5 A_4 A_3)_2}_{\text{MSB } \in \{0..15\}} \;+\; \underbrace{(A_2 A_1 A_0)_2}_{\text{LSB } \in \{0..7\}}$$
- **4 bit cao `A[6:3]`** đi vào **`decoder_4to15`**: nếu giá trị bằng $m$, đúng $m$ dây `T1..Tm` lên mức `1.8 V`, bật $m \times 8$ ô tụ (chia đều $4m$ ô trên `MID0` và $4m$ ô trên `MID1`).
- **3 bit thấp `A[2:0]`** đi qua 3 bộ đệm `buf_2x` để bật thêm `4·A2 + 2·A1 + 1·A0` ô tụ (chia `2+2` cho `A2`, `1+1` cho `A1`, `0+1` cho `A0`, và 1 ô dummy khóa `VSS` trên `MID0`).
- **Tổng số ô đang bật = đúng bằng `code`**, số ô trên `MID0` và `MID1` lệch tối đa 1 ô, giữ `DNL` nhỏ (`≤ 0.1175 LSB` trên các góc `PEX-RC` đã đo), đơn điệu trên các tập PVT/MC đã kiểm tra và `TRNOISE` Jitter ở mức `45.02 ± 1.42 / 63.89 ± 2.02 fs` (Pre-Layout, `N=500`) và `60.11 ± 3.01 / 85.75 ± 4.30 fs` (Post-Layout `PEX-RC`, `N=200`).

---

## Phần 5 — Bảng tổng kết đối chiếu Spec B (Pre-Layout vs Post-Layout)

| STT | Thông số Spec B | Yêu cầu | Pre-Layout (17 PVT, ĐÃ ĐO) | Post-Layout (`PEX-RC` / `PEX-C`) | Đánh giá Post-Layout |
| :-: | :--- | :---: | :--- | :--- | :--- |
| 1 | Tổng số bit | `7 bit` (128 mã) | `7 bit` (128 mã, 127 bước) | `7 bit` (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | `1.0810 ps` (`SS 125°C, 1.62 V`) | `0.9620 ps` (`TT`) / `1.3900 ps` (`SS 125°C`, đủ 128 mã, margin `0.110 ps`) | **PASS** |
| 3 | LSB trung bình (`TT`) | `≤ 1.00 ps` (`TT`) | `0.6865 ps` (`TT`; 17 PVT: `0.499–0.998 ps`) | `0.8806 ps` (`PEX-RC TT`) · `0.6586 ps` (`PEX-C TT`) | **PASS** |
| 4 | Max \|DNL\| | `≤ 0.30 LSB` | `0.0654 – 0.1154 LSB` (`TT: 0.0822`) | `PEX-RC`: `0.0677 – 0.1175 LSB` (6 góc đã kiểm tra) · `PEX-C TT`: `0.2436 LSB` | **PASS** |
| 5 | Max \|INL_EP\| (End-Point) | `≤ 0.50 LSB` | `0.1409 – 0.4689 LSB` (`17/17 PASS`, sát ngưỡng ở `SF/FF 125°C`) | `PEX-RC`: `TT +0.340`, `SS +0.352`, `FF -40°C +0.255`, `SF -0.222` (38+90), `FS +0.4968` (đo đỉnh, sát ngưỡng) · **`FF 125°C: +0.5291` (128 mã)** · **`PEX-C TT: -0.5895` (128 mã)** | **CHƯA ĐẠT ở `PEX-C TT` & `PEX-RC FF 125°C`; `FS` sát ngưỡng** |
| 6 | Monotonic | `100%` | `17/17 PVT`, `600/600 MC` (3 biên), `40/40 MC` (128 mã `TT_MM`) | `128/128` trên 6 góc PVT đã kiểm tra & `52/52 MC` (`PEX-RC FF_MM`, `63→64`) | **PASS** *(trong phạm vi đã chạy)* |
| 7 | Range góc nhanh nhất (`FF -40°C`) | `≥ 45.0 ps` | `63.36 ps` | `82.83 ps` (`PEX-RC`, 128 mã; `SS`: `160.81 ps`) | **PASS** |
| 8 | Range danh định (`TT`) | `≥ 64.3 ps` | `87.19 ps` | `111.84 ps` (`PEX-RC`) · `83.64 ps` (`PEX-C`) | **PASS** |
| 9a | Jitter RMS (`TRNOISE`, `NT=5 ps` @ C127) | `≤ 100 fs rms` | `45.02 ± 1.42` (`TT`) / `63.89 ± 2.02 fs` (`SS`, `N=500`) | `PEX-RC` (`N=200`): `60.11 ± 3.01` (`TT`) / `85.75 ± 4.30 fs` (`SS`, 95% CI `[78.1, 95.1]`) · `PEX-C` (`N=500`): `42.98 / 64.93 fs` | **PASS (`TRNOISE`, `PEX-RC SS` sát ngưỡng ở biên trên 95% CI)** |
| 9b | Jitter `.noise` tĩnh ($V_n/SR$ @ $V_M$, C127) | *(tham khảo)* | `64.78` (`TT`) / **`125.97 fs`** (`SS`) | `PEX-C`: `69.06 / 138.16 fs` · `PEX-RC`: `89.99 / 169.93 fs` | **Vượt `100 fs` ở `SS` (ước lượng tĩnh)** |
| 10 | Năng lượng / chu kỳ `E_cyc` @ C127 | Ghi nhận | `5,078.4 fJ` (`TT`) / `4,361.0 fJ` (`SS`) | `PEX-RC`: `6,272.1 fJ` (`TT`) / `5,312.2 fJ` (`SS`) · `PEX-C`: `5,945.9 / 5,060.8 fJ` | Ghi nhận |

- Xem chi tiết bảng Pre-Layout 17 góc PVT, Monte Carlo, Jitter: [PRE_LAYOUT_REPORT.md](PRE_LAYOUT_REPORT.md)
- Xem chi tiết Layout, DRC/LVS/Antenna, PEX và GDSII: [../../layout/README.md](../../layout/README.md)

---

## Phần 6 — Chưa kiểm chứng / Hạn chế

1. **Chưa có netlist `PEX-RC + coupling` không lỗi trên Magic 8.3.684** (Issue #550: đếm đôi tụ clock và mất tụ ở `T1/T8`), nên Post-Layout đang báo cáo tách rời hai mô hình `PEX-C` và `PEX-RC (no coupling)`.
2. **Hai trường hợp Post-Layout chưa đạt `|INL_EP| ≤ 0.50 LSB`** (`PEX-C TT = -0.5895 LSB` và `PEX-RC FF 125°C, 1.62 V = +0.5291 LSB`) và một góc sát ngưỡng (`PEX-RC FS 125°C = +0.4968 LSB`, margin `0.0032 LSB`); layout chưa chỉnh sửa lại để khắc phục.
3. **Độ phủ Post-Layout:** mới đo đủ 128 mã ở 4 góc (`TT`, `SS 125°C`, `FF -40°C`, `FF 125°C`), 38 mã đo + 90 mã nội suy ở `SF`/`FS` (+9 mã đỉnh đo thật cho `FS`), và Post-Layout Monte Carlo mới kiểm tra 1 biên `63→64` ở `FF_MM` (`N = 52`).
4. **Mô hình Jitter & bước thời gian:** `TRNOISE` chỉ xét 4 nút lõi với nguồn `VDD` lý tưởng (chưa gồm nhiễu nguồn, $1/f$, decoder, đệm ngoài); trên `PEX-RC SS`, kiểm tra bước `NT = 2 ps` (`101.02 ± 13.26 fs`, `N = 30`) chưa đủ mẫu để khẳng định đã hội tụ so với `NT = 5 ps` (`85.75 ± 4.30 fs`, `N = 200`).
5. **DRC mức khối IP:** KLayout DRC chưa kiểm tra `seal` và `floating_met` (mật độ kim loại / metal fill) và chưa phân tích electromigration (EM).
