# Scripts (`scripts/`)

Toàn bộ script tự dò đường dẫn repo và PDK `sky130A`, chạy được từ bất kỳ thư mục nào trong repo.

| Script | Công dụng | Ví dụ |
| :--- | :--- | :--- |
| [schematic.sh](schematic.sh) | Mở sơ đồ nguyên lý (Xschem) | `./scripts/schematic.sh` (`top` \| `tb` \| `dec` \| `<cell>`) |
| [layout.sh](layout.sh) | Mở layout full-custom (Magic, mặc định `-d XR`) | `./scripts/layout.sh` hoặc `... decoder_4to15` |
| [gdsii.sh](gdsii.sh) | Mở xem GDSII trong KLayout (nạp sẵn `sky130A.lyp`) | `./scripts/gdsii.sh` |
| [drc_lvs.sh](drc_lvs.sh) | Chạy Magic `drc(full)` + Netgen LVS | `./scripts/drc_lvs.sh` hoặc `... cap_bank_8x` |
| [klayout_drc.sh](klayout_drc.sh) | Chạy KLayout DRC (`sky130A_mr.drc`) kiểm tra chéo GDSII | `./scripts/klayout_drc.sh` |
| [export_gds.sh](export_gds.sh) | Xuất GDSII + kiểm tra ngược (`drc(full)` + Netgen LVS) | `./scripts/export_gds.sh` |
| [simulate.sh](simulate.sh) | Mô phỏng Pre-Layout (`pvt`, `cross`, `mc`, `jitter`, `analyze`) | `./scripts/simulate.sh pvt` |
| [simulate_pex.sh](simulate_pex.sh) | Trích xuất PEX & mô phỏng Post-Layout (`extract`, `tt`, `pvt4`, `jitter`) | `./scripts/simulate_pex.sh pvt4` |
| [push_github.sh](push_github.sh) | Dọn rác, kiểm tra dung lượng & đẩy bản Final lên GitHub | `./scripts/push_github.sh --check` |

> **Gợi ý:** Trước khi đẩy GitHub lần cuối, luôn chạy `./scripts/push_github.sh --check` để rà soát danh sách file, đảm bảo không lọt file `.raw`, `.zip` hoặc thư mục `archive_local/`.
