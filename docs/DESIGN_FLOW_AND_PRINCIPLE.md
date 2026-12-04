# Báo cáo Quy trình Thiết kế, Tối ưu & Nguyên lý Hoạt động DCDL 7-bit (Spec B — SKY130)

Tài liệu này tóm tắt trọn vẹn **lộ trình từ lúc khảo sát mạch nền 7-bit Binary (`SCI_TG_5bit.sch`) cho đến khi hoàn thiện mạch `dcdl_7bit_specB.sch` đạt chuẩn Spec B**, kèm phần giải thích nguyên lý mạch dễ hiểu để phục vụ viết báo cáo tiến độ và thuyết trình.

---

## Phần 1 — Phân tích đầu bài (Spec B) & Các nút thắt kỹ thuật

| STT | Thông số Spec B | Mục tiêu | Điều kiện đo | Đánh giá kỹ thuật trên SKY130 (130 nm) |
|---:|---|---|---|---|
| 1 | Tổng số bit | ≤ 7 bit | Cứng | Bắt buộc dùng **đúng 7 bit** (128 mã, 127 bước). Nếu dùng 6 bit (63 bước) thì $\text{LSB} \ge 64.3/63 = 1.02\text{ ps} > 1.0\text{ ps}$ (vi phạm mục 3). |
| 2 | Max step (gồm DNL) | ≤ 1.5 ps | Cạnh lên, mọi PVT | Góc nguy hiểm nhất là **SS, 125°C, 1.62 V** (bước trễ giãn ~1.35× so với TT). |
| 3 | LSB trung bình | ≤ 1.0 ps | Cạnh lên, TT | Bước `~0.64 ps` nhỏ hơn 1/30 trễ cổng inverter 130 nm → phải dùng điều chỉnh điện dung mịn (SCI). |
| 4 | Max \|DNL\| | ≤ 0.3 LSB | Cạnh lên, mọi PVT | **Nút thắt #1:** Gắt gấp ~3 lần Spec A (`0.8 LSB`). Với `LSB ≈ 0.64 ps`, sai số cho phép chỉ `±0.19 ps`. |
| 5 | Max \|INL\| | ≤ 0.5 LSB | Mọi PVT | **Nút thắt #1:** Cả dải 127 bước không được võng quá `±0.32 ps`. |
| 6 | Monotonic | Đạt | PVT + MC 3σ | Mọi bước tăng `code → code+1` bắt buộc dương 100% kể cả khi có sai số sản xuất (mismatch). |
| 7 | Range worst corner | ≥ 45 ps | FF (−40°C, 1.98 V) & SS (125°C, 1.62 V) | Góc làm Range thu hẹp nhất về vật lý là **FF** (~0.7× TT); vẫn kiểm tra cả hai góc FF và SS. |
| 8 | Range danh định | ≥ 64.3 ps | TT, 27°C, 1.80 V | Chọn cửa sổ thiết kế đẹp: **$\text{LSB}_{\text{TT}} \approx 0.60–0.70\text{ ps}$** (`Range_TT ≈ 76–88 ps`). |
| 9 | Jitter DCDL (rms) | ≤ 0.1 ps (100 fs) | Transient noise / `.noise` | **Nút thắt #2:** Rất gắt trên 130 nm → cần ít tầng inverter và transistor đủ rộng để giảm $k_B T/C$. |
| 10 | Năng lượng / lần chuyển | TBD | Chỉ ghi nhận | **Lợi thế lớn:** Được phép tăng kích thước `W` để mua biên an toàn cho Jitter và MC 3σ. |

---

## Phần 2 — Chẩn đoán mạch nền `SCI_TG_5bit.sch` (7-bit Binary TG + NMOS MOSCAP)

Mạch gốc của nhóm sử dụng **2 inverter nối tiếp**, nút giữa `MID` gánh 7 nhánh nhị phân `TG + NMOS MOSCAP` với `W = 0.5, 1, 2, 4, 8, 16, 32 µm` (`nf = 1`).

- **Điểm làm rất tốt (được kế thừa):**
  - Ý tưởng **scale đồng bộ cả TG lẫn MOSCAP** theo tỷ lệ `1:1` giúp hằng số thời gian nội bộ $R_{\text{on}} \cdot C_{\text{cap}}$ đồng đều → mạch đạt **100% Monotonic ở TT** và `Max |DNL| = 0.317 LSB` (chỉ lố `0.017 LSB`).
- **3 nguyên nhân khiến mạch gốc không đạt Spec B:**
  1. **INL = −3.39 LSB (vượt trần `0.5 LSB` gần 7 lần):** Dồn toàn bộ 127× tụ vào **1 nút duy nhất (`MID`)** làm delay tăng từ `83.7 → 218.7 ps` (2.6×). Cạnh xung tại `MID` bị chậm dần mạnh ở các mã cao, làm tầng inverter thứ 2 bị trễ cong lên (bước đầu `0.935 ps`, bước cuối `1.132 ps`, chênh +21%).
  2. **Rủi ro mất Monotonic ở MC 3σ với 7-bit Binary:** Tại điểm chuyển `63 → 64`, mạch phải tắt 63 ô và bật 64 ô (`127` ô đổi trạng thái). Chỉ cần mismatch ~2% giữa nhánh `A6` và `A0..A5` là bước nhảy tụt ngược (mất đơn điệu), đồng thời 1 transistor `W=32 µm` có tỷ lệ điện dung mép rìa khác tổng 6 transistor nhỏ.
  3. **Rủi ro Jitter > 100 fs & khó layout:** Driver `4/10.5 µm` kết hợp slew chậm ở mã cao gây jitter lớn; `W = 32 µm` để `nf = 1` không chuẩn layout.

---

## Phần 3 — Quy trình (Flow) thiết kế, suy luận & kiểm chứng từng bước

Toàn bộ quá trình phát triển được thực hiện độc lập trong thư mục `spec_b_work/` theo đúng 5 giai đoạn khép kín:

```text
[Mạch nền 7-bit Binary]
        │
        ▼ (1) Phân tầng + Phát hiện tự triệt tiêu INL (PMOS MOSCAP)
[2-Stage Distributed PMOS MOSCAP — INL giảm 3.39 → 0.288 LSB]
        │
        ▼ (2) Kiểm tra Jitter & Impedance Scaling (1× → 2×)
[Scale 2× (Inv 16/40 & 12/30) — Jitter giảm 108 → 73.6 fs rms]
        │
        ▼ (3) Nội suy tỷ lệ W_tg / W_cap qua 5 góc PVT
[Chốt GOLDEN: W_tg=1.00, W_cap=0.96 — PASS 100% TT/SS/FF/FS]
        │
        ▼ (4) Segmented 4T+3B cân bằng 4+4 / 2+2 / 1+1 + MC 3σ
[16 khối cap_bank_8x — DNL 3σ = 0.18–0.21 LSB, 100% Monotonic]
        │
        ▼ (5) Dựng Schematic Xschem 2 cấp + Decoder 4-to-15 + Fix Clock Feedthrough
[dcdl_7bit_specB.sch — PASS 100% 128 mã TT + 128 sóng GAW]
```

### Giai đoạn 1 — Khảo sát phân tầng & Phát hiện đột phá tự triệt tiêu INL
- **Vòng 1 (Thử 2 tầng × 64 ô vs 4 tầng × 32 ô, `W_cap = 0.8–1.0 µm, L = 0.25 µm`):**
  - Chuyển sang unit cell giống hệt nhau lập tức kéo **Max |DNL| giảm một nửa** xuống `0.150–0.193 LSB` (PASS).
  - Tuy nhiên `Range ≈ 160–183 ps` (gấp đôi mục tiêu) nên `INL` vẫn `1.0–1.9 LSB`.
- **Vòng 2 (Giảm unit cell về `W_cap = 0.5 µm, L = 0.15 µm`):**
  - `Range` rơi trúng điểm ngọt `89.1 ps` (`Avg LSB = 0.702 ps`).
  - **Phát hiện đột phá:** Trên cùng mạch đó, cạnh lên (`MID` đi xuống) có `INL = 0.947 LSB`, nhưng cạnh xuống (**`MID` đi lên**) lại có **`INL chỉ 0.096 LSB`** (tốt hơn **10 lần**!).
  - *Giải thích vật lý:* Đặc tuyến $C(V_G)$ của NMOS MOSCAP khi nút `MID` đi lên tự bù ngược lại độ cong slew-rate của tầng đệm phía sau.
- **Vòng 3 (Đưa hiệu ứng tự bù INL sang đúng cạnh lên):**
  - Đổi sang **PMOS MOSCAP (`D=S=B=VDD`) đặt trên nút `MID` đi xuống** (đối xứng vật lý hoàn hảo với NMOS MOSCAP trên nút đi lên), giữ nguyên **chỉ 2 tầng = 4 inverter tổng cộng** (ít tầng nhất → tối ưu nhất cho Jitter!).
  - Kết quả TT ngay lập tức: `Range = 80.29 ps`, `LSB = 0.632 ps`, **`Max |INL| = 0.288 LSB` (PASS ≤ 0.5 LSB!)**.

### Giai đoạn 2 — Đo Jitter & Áp dụng quy luật Impedance Scaling (`1× → 2×`)
- **Phương pháp đo:** Dùng phân tích `.noise` BSIM4 của SKY130 tại điểm chuyển mạch cho từng tầng để lấy điện áp nhiễu tích phân $v_{n,\text{rms}}$, chia cho độ dốc cạnh (`Slew Rate`) từ `.tran`, rồi cộng bình phương các tầng: $\sigma_{t,\text{tot}} = \sqrt{\sum (v_{n,i}/SR_i)^2}$.
- **Kết quả & quyết định sizing:**
  - Bản **`scale 1×`** (`Inv_drv = 8/20`, `Inv_buf = 6/15`, `W_tg = W_cap = 0.50 µm`): Jitter tại mã 127 = **`108.0 fs rms` → FAIL (> 100 fs)**.
  - Áp dụng **Impedance Scaling `2×`** (`Inv_drv = 16/40`, `Inv_buf = 12/30`, `W_tg = W_cap = 1.00 µm`): tích $R \cdot C$ không đổi (giữ nguyên LSB/Range/INL), nhưng tụ $C$ tăng `2×` làm điện áp nhiễu $v_{n,\text{rms}} \propto \sqrt{k_B T / C}$ giảm đúng $\sqrt{2}\times$ (`0.933 → 0.673 mV`) → **Jitter mã 127 giảm còn `73.6 fs rms` (PASS, dư biên 26%!)**, đồng thời diện tích $W \cdot L$ gấp đôi giúp giảm mismatch MC 3σ đi $\sqrt{2}\times$.
  - *Kết luận quan trọng:* Không thể thu nhỏ `W_cap` về `0.42 µm` (min SKY130) vì sẽ làm cả Jitter (`~115–120 fs`) lẫn MC 3σ DNL trượt Spec B.

### Giai đoạn 3 — Tinh chỉnh tỷ lệ `W_tg / W_cap` để PASS toàn bộ PVT
- Khi chạy đa góc PVT (`TT, SS, FF, FS`) ở `W_tg = 1.00, W_cap = 1.00`: góc `FF (−40°C, 1.98 V)` có `INL = −0.497 LSB` (sát biên `0.50`) do cạnh xuống tại `MID` ở góc `FF` quá nhanh (`30 ps`), điện trở $R_{\text{on}}$ của TG tạo hiệu ứng **RC shielding** làm nhỏ bước ở mã thấp.
- Thử nghiệm nút vặn **`W_tg / W_cap`**:
  - `1.60 / 1.00`: `FF` nhảy sang `+0.445 LSB` (quá tay làm `SS` lên `+0.90 LSB`).
  - `1.15 / 0.90`: `FF = +0.239 LSB`, `SS = +0.629 LSB`.
  - `1.05 / 0.95`: `FF = 0.310 LSB`, `SS = 0.518 LSB`.
  - **Chốt GOLDEN (`W_tg = 1.00 µm, W_cap = 0.96 µm`)**: **PASS 100% cả 4 góc PVT!**

| Corner PVT | Range (ps) | Avg LSB (ps) | Max step (ps) | Max \|INL\| (LSB) | Monotonic | Kết quả |
|---|---:|---:|---:|---:|---|---|
| **TT (27°C, 1.80 V)** | **79.92** (≥ 64.3) | **0.629** (≤ 1.0) | **0.636** (≤ 1.5) | **0.255** (≤ 0.5) | YES | **PASS** |
| **SS (125°C, 1.62 V)** | **111.39** (≥ 45.0) | 0.877 | **0.887** (≤ 1.5) | **0.464** (≤ 0.5) | YES | **PASS** |
| **FF (−40°C, 1.98 V)** | **59.66** (≥ 45.0) | 0.470 | **0.475** (≤ 1.5) | **0.410** (≤ 0.5) | YES | **PASS** |
| **FS (27°C, 1.80 V)** | **79.13** (≥ 45.0) | 0.623 | **0.630** (≤ 1.5) | **0.282** (≤ 0.5) | YES | **PASS** |

### Giai đoạn 4 — Chuyển sang Segmented `4T + 3B` cân bằng & Kiểm chứng Monte Carlo 3σ
- Thay vì 128 dây điều khiển (Full Thermometer) hay 7-bit Binary (tráo `63 → 64` dễ mất Monotonic), ta dùng **Segmented `4T + 3B`**:
  - 4 bit MSB (`A6..A3`) → qua `decoder_4to15` thành 15 tín hiệu Thermometer `T1..T15` (mỗi tín hiệu bật 8 ô `1x`).
  - 3 bit LSB (`A2..A0`) → bật trực tiếp `4, 2, 1` ô `1x` (+ `1` ô dummy khóa OFF = đủ `128` ô).
  - Điểm chuyển lớn nhất chỉ còn **`7 → 8` (15 ô đổi trạng thái)** thay vì `63 → 64` (127 ô), giảm sai số mismatch gần **3 lần**.
- **Lỗi thực tế bắt được khi chạy MC 3σ (`SKY130 tt_mm`):**
  - Lần đầu đặt toàn bộ 8 ô `T1` lên `MID0` còn `A2..A0` ở `MID1` → bước `7 → 8` nhảy chéo tầng bị vọt `DNL = +0.73 LSB` (FAIL).
  - **Cách sửa:** Chia cân bằng **một nửa lên `MID0`, một nửa lên `MID1`** cho tất cả các nhóm (`T_k = 4+4`, `A2 = 2+2`, `A1 = 1+1`, `A0 = 0+1`). Nhờ đó tại mọi điểm carry lớn, tổng số ô đổi trên 1 tầng bằng `0`, tầng kia tăng đúng `+1` → MC 3σ đạt **`DNL 3σ = 0.18–0.21 LSB ≤ 0.30 LSB`**, **100% Monotonic**!

### Giai đoạn 5 — Dựng Schematic Xschem 2 cấp + `decoder_4to15` & Gỡ lỗi Clock Feedthrough
- Dựng cấu trúc 2 cấp gọn gàng trong `spec_b_work/xschem/`:
  - **Cấp 1:** `cap_bank_8x.sch` (`4+4` ô) & `cap_bank_8x_lsb.sch` (`4+2+1+1` ô), có inverter nhỏ tạo `ENB` tại chỗ.
  - **Cấp 2 (Top-level):** `dcdl_7bit_specB.sch` vẽ thẳng 4 inverter chính + 16 khối `cap_bank_8x` + `decoder_4to15` (chỉ còn 11 chân `IN, OUT, VDD, VSS, A0..A6`).
- **Lỗi thực tế bắt được khi ghép `decoder_4to15`:**
  - Với `inv_1x` nhỏ (`0.5/1.0 µm`), khi `MID0/MID1` chuyển cạnh nhanh, điện dung $C_{gd}$ của 8 TG kéo tụt áp dây `T_k` (clock feedthrough), làm mất đơn điệu ở `7→8`, `95→96`.
  - Tăng lực lái `inv_1x (8/16 µm)` + `nand2 (8/8 µm)` và thêm 3 cặp buffer đồng bộ cho `A0..A2` → mạch **PASS 100% cả 128 mã trên TT**:
    - `Range = 81.64 ps` (`≥ 64.3`), `Avg LSB = 0.643 ps` (`≤ 1.0`), `Max step = 0.749 ps` (`≤ 1.5`), **`Max |DNL| = 0.291 LSB`** (`≤ 0.30`), **`Max |INL| = 0.288 LSB`** (`≤ 0.50`), **`Monotonic = YES`**.
- **Ghi chú hướng tối ưu tiếp theo (cho giai đoạn sau):** Hiện `Max |DNL| = 0.291 LSB` (tại bước `95→96` do `T5..T7, T9..T11` ra từ `nand2` còn `T12` dùng chung nút `R3`) đang sát biên `0.30 LSB` ở TT. Ở bước hoàn thiện kế tiếp, chỉ cần tách 1 tầng buffer đầu ra đồng nhất cho cả 15 đường `T1..T15` (trong khi logic bên trong decoder giữ nhỏ `0.5/1.0 µm` để tiết kiệm diện tích) là `Max |DNL|` sẽ giảm về `~0.10 LSB` trên toàn bộ PVT.

---

## Phần 4 — Nguyên lý hoạt động tổng thể của mạch `dcdl_7bit_specB`

### 1. Sơ đồ khối tổng thể

```text
                      ┌──────────────────────────────────────────────────────────┐
                      │                    dcdl_7bit_specB                       │
                      │                                                          │
  IN ───► [Inv_drv0] ─┼── MID0 ──► [Inv_buf0] ── STG1 ──► [Inv_drv1] ── MID1 ──► [Inv_buf1] ──► OUT
          (16/40 µm)  │     │      (12/30 µm)             (16/40 µm)     │       (12/30 µm)
                      │     ▼                                            ▼       │
                      │ ┌───────────────────┐                        ┌───────────────────┐
                      │ │ 8 × cap_bank_8x   │                        │ 8 × cap_bank_8x   │
                      │ │ (64 ô PMOSCAP:    │                        │ (64 ô PMOSCAP:    │
                      │ │  T1..T15 mỗi 4 ô, │                        │  T1..T15 mỗi 4 ô, │
                      │ │  A2:2, A1:1, dum) │                        │  A2:2, A1:1, A0:1)│
                      │ └─────────▲─────────┘                        └─────────▲─────────┘
                      │           └──────────────┬─────────────────────────────┘ │
                      │                          │ T1..T15 (15 dây)              │
  A[6:3] ─────────────┼──► [decoder_4to15] ──────┘                               │
  A[2:0] ─────────────┼──► [Buffer A0..A2] ──► A0_BUF, A1_BUF, A2_BUF            │
                      └──────────────────────────────────────────────────────────┘
```

### 2. Đường tín hiệu chính (Clock Path — 4 Inverter)
- Khi cạnh lên **`IN` (`0 → 1.8 V`)** đi vào:
  1. **`Inv_drv0` (`16/40 µm`)** kéo nút **`MID0` đi XUỐNG (`1.8 → 0 V`)**. Tốc độ kéo xuống tỷ lệ thuận với tổng số ô tụ đang bật trên `MID0` (từ `0` đến `63` ô).
  2. **`Inv_buf0` (`12/30 µm`)** không gánh tụ tải nặng nên đóng vai trò **tầng hồi phục cạnh (Slew-Rate Regenerator)**: nắn cạnh `MID0` thành cạnh **`STG1` đi LÊN (`0 → 1.8 V`)** sắc nét trở lại trước khi đưa sang Tầng 1.
  3. **`Inv_drv1` (`16/40 µm`)** kéo nút **`MID1` đi XUỐNG (`1.8 → 0 V`)** giống hệt `MID0` (cùng chiều, cùng tải `0..64` ô, cùng cơ chế PMOS MOSCAP tự bù INL).
  4. **`Inv_buf1` (`12/30 µm`)** đảo lại lần cuối thành cạnh **`OUT` đi LÊN (`0 → 1.8 V`)**, cùng pha với `IN` và lái tải đầu ra.

### 3. Nguyên lý của 1 ô tụ đơn vị (`tg_pmoscap_1x`)
Mỗi ô trong 128 ô gồm 3 transistor: **1 NMOS TG (`1.0 µm`) + 1 PMOS TG (`1.0 µm`) + 1 PMOS MOSCAP (`0.96 µm`, nối `D=S=B=VDD`)**:
- Khi **`EN = 0` (`ENB = 1`)**: Công tắc TG **ngắt** → tách tụ PMOS MOSCAP khỏi nút `MID`. `MID` chỉ thấy điện dung ký sinh cực máng nhỏ của TG → trễ nhỏ nhất.
- Khi **`EN = 1` (`ENB = 0`)**: Công tắc TG **đóng** → nối cực Gate của PMOS MOSCAP vào nút `MID`. Mỗi khi `MID` sụt từ `1.8 V → 0 V`, `Inv_drv` phải xả thêm đúng một lượng điện tích $\Delta Q_1$ của ô tụ này → tăng thêm đúng **`~0.64 ps`** độ trễ.
- Dù $C(V_G)$ của 1 ô MOSCAP thay đổi theo điện áp, nhưng khi bật song song $k$ ô giống hệt nhau trên cùng một điện áp $V_{\text{MID}}(t)$, tổng điện tích cần xả bằng đúng $k \cdot \Delta Q_1$ → **độ trễ tăng tuyến tính theo số ô $k$**, và chiều cong $C(V)$ của PMOS MOSCAP trên nút đi xuống còn **tự triệt tiêu độ cong slew-rate** của tầng `Inv_buf`.

### 4. Nguyên lý giải mã số `Segmented 4T + 3B` (`decoder_4to15`)
- 7 bit đầu vào `A[6:0]` biểu diễn mã `code = 0..127`:
  $$\text{code} = 8 \times \underbrace{(A_6 A_5 A_4 A_3)_2}_{\text{MSB } \in \{0..15\}} \;+\; \underbrace{(A_2 A_1 A_0)_2}_{\text{LSB } \in \{0..7\}}$$
- **4 bit cao `A[6:3]`** đi vào **`decoder_4to15`** (kiến trúc hàng–cột `4 × 4`): nếu giá trị 4 bit cao bằng $m$, đúng $m$ dây đầu tiên `T1..Tm` lên mức `1.8 V`, bật $m \times 8$ ô tụ (chia đều $4m$ ô trên `MID0` và $4m$ ô trên `MID1`).
- **3 bit thấp `A[2:0]`** đi qua 3 cặp buffer đồng bộ để bật thêm `4·A2 + 2·A1 + 1·A0` ô tụ (cũng chia cân bằng `2+2` cho `A2`, `1+1` cho `A1`, `0+1` cho `A0`, và 1 ô dummy khóa `VSS` trên `MID0`).
- **Tổng số ô đang bật = đúng bằng `code`** (`0..127`), số ô trên `MID0` và `MID1` luôn cân bằng nhau (lệch tối đa 1 ô), đảm bảo cả **tuyến tính (DNL/INL)**, **đơn điệu (MC 3σ)** lẫn **Jitter thấp (73.6 fs rms)**!

---

## Phần 5 — Bảng tổng kết đối chiếu Spec B & Giới hạn công nghệ 130 nm

| STT | Thông số Spec B | Mục tiêu | Kết quả đạt được (17 góc PVT × 128 mã) | Đánh giá |
|---:|---|---|---|---|
| 1 | Tổng số bit | `7 bit` | **7 bit** (128 mã, 127 bước) | **PASS** |
| 2 | Max step (mọi PVT) | `≤ 1.50 ps` | **0.641 ps** (TT) / **0.913 ps** (SS 125°C, 1.62 V) | **PASS** |
| 3 | LSB trung bình (TT) | `≤ 1.00 ps` | **0.581 ps** (full schematic 128 mã) | **PASS** |
| 4 | Max \|DNL\| (17 PVT) | `≤ 0.30 LSB` | **0.103 LSB** (TT) / **0.172 LSB** (worst 17 PVT) | **PASS** |
| 5 | Max \|INL\| (mọi PVT) | `≤ 0.50 LSB` | **0.257–0.452 LSB** *(5 góc chuẩn)* / **0.627–0.787 LSB** *(5/17 góc chéo 125°C)* | **CHƯA PASS MỌI PVT** *(5/5 chuẩn, 12/17 full)* |
| 6 | Monotonic | Đạt | **100% Monotonic** (`17/17` PVT & `600/600` MC `tt/ss/ff_mm`, lề `≥ 12.9σ`) | **PASS** |
| 7 | Range ở worst corner | `≥ 45.0 ps` | **55.04 ps** (FF −40°C, 1.98 V) / **103.37 ps** (SS 125°C, 1.62 V) | **PASS** |
| 8 | Range danh định (TT) | `≥ 64.3 ps` | **73.80 ps** (delay nền `td(0) = 140.66 ps`, Duty Cycle `50.07–50.56% @ 1 GHz`) | **PASS** |
| 9 | Jitter DCDL (`TRNOISE`) | `≤ 100 fs rms` | **30.77 fs** (mã 0) → **45.91 fs** (TT mã 127) / **57.81 fs** (SS 125°C mã 127) | **PASS** |
| 10 | Năng lượng / chu kỳ (TT) | `TBD` | **3.04 pJ** (mã 0) → **4.84 pJ** (mã 127) (`3.04–4.84 mW @ 1 GHz`) | **Ghi nhận** |

### Khó khăn gặp phải & Giới hạn vật lý trên tiến trình SKY130 (130 nm)
Mạch hiện tại **chưa đạt hoàn toàn yêu cầu `|INL| ≤ 0.50 LSB` trên mọi góc PVT** (chỉ đạt trên **5 góc PVT chuẩn** và **12/17 góc toàn phần**, bị **FAIL ở 5 góc biên chéo cực nóng `125°C`**):
1. **Độ khắt khe của mục tiêu sub-picosecond trên 130 nm:** với `LSB = 0.581 ps`, ngưỡng `0.50 LSB` tương đương sai số tuyến tính tuyệt đối chỉ **`≤ 0.29 ps`** (~1/150 trễ một cổng FO4 của `sky130A`) trong khi điện áp nguồn biến thiên `±10%` (`1.62–1.98 V`) và nhiệt độ trải rộng `165°C` (`-40°C → 125°C`).
2. **Phi tuyến `C(V)` của tụ PMOS-CAP theo nhiệt độ và điện áp:** ở `125°C`, ngưỡng $V_{thp}$ giảm khiến vùng lõm điện dung $C(V)$ dịch mạnh giữa `1.62 V` và `1.98 V`, phá vỡ điểm cân bằng bù độ cong giữa `Inv_drv` (INL âm) và `Inv_buf` (INL dương), dẫn đến độ trải đỉnh-đỉnh INL trên 17 góc vượt quá `1.00 LSB` (`-0.787` đến `+0.627 LSB`).
3. **Hướng giải quyết ở cấp hệ thống / công nghệ:** để pass tuyệt đối `17/17` góc PVT ở độ phân giải sub-ps, cần dùng tụ tuyến tính kim loại MOM (tự thiết kế và trích xuất PEX trong Layout), kết hợp vòng hiệu chỉnh số (Digital LUT / Background Calibration), hoặc triển khai trên tiến trình nhỏ hơn.
