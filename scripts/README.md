# Scripts (`scripts/`)

Toàn bộ script tự dò đường dẫn repo và PDK `sky130A`, có thể gọi từ bất kỳ thư mục nào trong repo.

| Script | Công dụng | Ví dụ |
| :--- | :--- | :--- |
| [schematic.sh](schematic.sh) | Mở sơ đồ nguyên lý (Xschem) | `./scripts/schematic.sh` (`top` \| `tb` \| `dec` \| `<cell>`) |
| [layout.sh](layout.sh) | Mở layout full-custom (Magic, mặc định `-d XR`) | `./scripts/layout.sh` hoặc `./scripts/layout.sh decoder_4to15` |
| [gdsii.sh](gdsii.sh) | Mở xem GDSII trong KLayout (nạp sẵn `sky130A.lyp`) | `./scripts/gdsii.sh` |
| [drc_lvs.sh](drc_lvs.sh) | Chạy Magic `drc(full)` + Netgen LVS | `./scripts/drc_lvs.sh` hoặc `./scripts/drc_lvs.sh cap_bank_8x` |
| [klayout_drc.sh](klayout_drc.sh) | Chạy KLayout DRC (`sky130A_mr.drc`, mức khối IP: `feol=true, beol=true, offgrid=true, seal=false, floating_met=false`) | `./scripts/klayout_drc.sh` |
| [export_gds.sh](export_gds.sh) | Xuất GDSII + kiểm tra ngược (`drc(full)` + Netgen LVS) | `./scripts/export_gds.sh` |
| [simulate.sh](simulate.sh) | Mô phỏng Pre-Layout (`pvt`, `mc`, `jitter`, `analyze`) | `./scripts/simulate.sh pvt` |
| [simulate_pex.sh](simulate_pex.sh) | Trích xuất PEX & mô phỏng Post-Layout (`extract`, `tt`, `pvt10`, `corner128`, `interp38`, `mc`, `jitter`, `jitter200`) | `./scripts/simulate_pex.sh corner128 --corner SS_125C_1p62V` |
| [push_github.sh](push_github.sh) | Dọn file tạm, kiểm tra dung lượng & đẩy lên GitHub | `./scripts/push_github.sh --check` |

## Lưu ý tài nguyên & vận hành
- **Giới hạn RAM với `PEX-RC`:** Mỗi tiến trình Ngspice chạy netlist `PEX-RC` tốn khoảng `1.6 – 1.7 GiB` RAM. Trên máy 14–16 GiB RAM, nên giữ `--workers 4` (mặc định của các script trong `layout/pex/`) để tránh tràn sang swap.
- **Thời gian chạy ước lượng (4 luồng):** `pvt10` (~8 phút), `interp38` (~12–13 phút/góc), `mc` 52 mẫu (~45 phút), `corner128` (~50–60 phút/góc), `jitter200` (~100 phút cho `PEX-RC SS`).
- **Trước khi đẩy GitHub:** luôn chạy `./scripts/push_github.sh --check` để rà soát danh sách file, tránh đẩy nhầm file `.raw` cỡ lớn hoặc thư mục `archive_local/`.
