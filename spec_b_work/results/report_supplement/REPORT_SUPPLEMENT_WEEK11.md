# Tài Liệu Bổ Sung Report & Slide (Giải Đáp Góp Ý Tuần 10)

Tất cả số liệu và hình ảnh dưới đây được trích xuất **100% từ mô phỏng Ngspice thật** trên bản schematic đóng băng `r7_even_nf` (`spec_b_work/spice/tb_dcdl_7bit_specB.spice`).

---

## 1. So Sánh Mô Phỏng PVT vs Monte Carlo Mismatch

| Tiêu chí | Mô phỏng **PVT** (17 góc) | Mô phỏng **Monte Carlo Mismatch (`*_mm`)** |
| :--- | :--- | :--- |
| **Bản chất sai số** | **Toàn cục (Global / Die-to-Die):** lệch công nghệ giữa các chip/lô, nhiệt độ (`-40°C .. 125°C`), điện áp nguồn (`1.62 V .. 1.98 V`). | **Cục bộ (Local / Within-Die):** sai lệch ngẫu nhiên về $V_{th}$, $W/L$ giữa các transistor đặt cạnh nhau **trong cùng 1 chip**. |
| **Cách tác động** | Mọi transistor cùng loại trong 1 góc đều nhanh/chậm đồng loạt như nhau. | Mỗi transistor trong 128 ô tụ và 4 inverter rút 1 sai số Gaussian độc lập. |
| **Chỉ tiêu chịu ảnh hưởng chính** | $t_d(0)$, **Range**, **Max Step**, độ cong **INL**, Duty Cycle. | **DNL tại các biên chuyển lớn** (`7→8`, `63→64`, `119→120`) và **tính đơn điệu**. |
| **Phương pháp chạy** | Tất định tại 17 góc biên (`FF → TT → SS`). | Thống kê lặp `N = 200` mẫu/góc (`600` mẫu trên `FF_MM`, `TT_MM`, `SS_MM`), đo $\mu$ và $1\sigma$. |

---

## 2. Bảng Tóm Tắt 17 Góc PVT Dành Cho Slide (`Min – Typ – Max`)

| Thông số (qua 17 góc PVT) | Spec B | Min | Typ (`TT 27°C, 1.80 V`) | Max |
| :--- | :---: | :---: | :---: | :---: |
| $t_d(0)$ (ps) | Ghi nhận | `106.32` *(FF -40°C, 1.98V)* | **`145.60`** | `210.36` *(SS 125°C, 1.62V)* |
| Range (ps) | `≥ 45.0` / `≥ 64.3` (TT) | **`63.36`** *(FF -40°C, 1.98V)* | **`87.19`** | `126.70` *(SS 125°C, 1.62V)* |
| LSB trung bình (ps) | `≤ 1.00` (TT) | `0.4989` *(FF -40°C, 1.98V)* | **`0.6865`** | `0.9976` *(SS 125°C, 1.62V)* |
| Max Step (ps) | `≤ 1.50` | `0.5480` *(FF -40°C, 1.98V)* | **`0.7430`** | **`1.0810`** *(SS 125°C, 1.62V)* |
| Max `\|DNL\|` (LSB) | `≤ 0.30` | `0.0654` *(FS -40°C, 1.62V)* | **`0.0822`** | **`0.1154`** *(FF 125°C, 1.62V)* |
| Max `\|INL\|` (LSB) | `≤ 0.50` | `0.1409` *(SF -40°C, 1.62V)* | **`0.1444`** | **`0.4689`** *(SF 125°C, 1.98V)* |

---

## 3. Bảng Monte Carlo Chuẩn Hóa (`Mean μ` và `1σ`, Đồng Nhất Đơn Vị `LSB`)

Công thức quy đổi: $\text{Giá trị (ps)} = \text{Giá trị (LSB)} \times \text{LSB (ps)}$.

| Góc PVT + MC ($N=200$) | `1 LSB` (ps) | Range $1\sigma$ (LSB) | DNL $7\to 8$: $\mu$ (LSB) | DNL $7\to 8$: $1\sigma$ (LSB) | DNL $63\to 64$: $1\sigma$ (LSB) | DNL $119\to 120$: $1\sigma$ (LSB) | Đơn điệu |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `FF_MM` (`-40°C, 1.98V`) | `0.5000` | `0.279` | `-0.0399` | **`0.0488`** *(~24.4 fs)* | `0.0392` | `0.0331` | `200/200` |
| `TT_MM` (`27°C, 1.80V`) | `0.6863` | `0.375` | `-0.0417` | **`0.0388`** *(~26.7 fs)* | `0.0362` | `0.0379` | `200/200` |
| `SS_MM` (`125°C, 1.62V`) | `0.9977` | `0.403` | `+0.0166` | **`0.0469`** *(~46.8 fs)* | `0.0448` | `0.0391` | `200/200` |

- Hình đính kèm: [`mc_1sigma_lsb_histograms.png`](mc_1sigma_lsb_histograms.png)

---

## 4. Waveform Hoạt Động & Eye Diagram Jitter (500 Chu Kỳ `TRNOISE`)

- **Dạng sóng chuyển mạch (`waveform_codes_0_64_127.png`):**
  - Tại `TT (27°C, 1.80 V)`: $t_d(0) = 145.57\text{ ps}$, $t_d(64) = 189.54\text{ ps}$, $t_d(127) = 232.79\text{ ps}$ $\Rightarrow$ $\text{Range} = 87.22\text{ ps}$ (`LSB = 0.6868 ps`).
  - Quan sát nút `MID0` thấy cạnh lên thoải dần khi tăng code (tải tụ tăng), sau đó `Inv_buf0` dựng đứng lại sạch sẽ tại `STG1`.
- **Eye Diagram & Zoom ngưỡng $V_{DD}/2$ (`jitter_eye_diagram_500cycles.png`):**
  - `TT (27°C, 1.80 V, Code 127)` (61 chu kỳ): Mean $t_d = 232.658\text{ ps}$, **RMS Jitter ($1\sigma$) = `42.55 fs`**, Peak-to-Peak = `206.8 fs`.
  - `SS (125°C, 1.62 V, Code 127)` (61 chu kỳ): Mean $t_d = 336.767\text{ ps}$, **RMS Jitter ($1\sigma$) = `50.16 fs`**, Peak-to-Peak = `249.8 fs`.
