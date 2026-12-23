# Nguyên tắc báo cáo kết quả & viết README / Report

Áp dụng cho mọi báo cáo kết quả mô phỏng, sửa README, báo cáo tiến độ và báo cáo cuối môn trong đồ án `sky130_dcdl`:

1. **Phân loại rõ nguồn kết luận:** Mỗi kết luận phải ghi rõ thuộc loại:
   - **ĐÃ ĐO** (kèm file nguồn cụ thể),
   - **NỘI SUY / TÍNH TOÁN** (kèm cách tính), hoặc
   - **SUY ĐOÁN** (chưa kiểm chứng).
2. **Không dùng ngôn từ phóng đại chưa có bằng chứng:** Không dùng các cụm từ như *"chính xác 100%"*, *"hoàn hảo"*, *"giải quyết dứt điểm"*, *"chắc chắn"*, *"bảo thủ"* nếu không có phép đo chứng minh trực tiếp.
3. **PASS/FAIL phải đi kèm điều kiện đầy đủ:** Ghi rõ netlist, góc PVT, số mã, số chu kỳ, cách tính INL (End-Point / Best-Fit). Nếu sát ngưỡng phải ghi rõ **"sát ngưỡng"** và nêu cụ thể **còn margin bao nhiêu**.
4. **Minh bạch mục chưa đạt:** Mục chưa đạt phải đặt **ngay trong bảng tóm tắt**, không giấu vào chú thích cuối bảng. Không đổi cách đo hay định nghĩa chỉ để biến FAIL thành PASS.
5. **Báo cáo đầy đủ sai số thống kê cho đại lượng ngẫu nhiên:** Jitter và Monte Carlo bắt buộc có **số mẫu ($N$)** và **sai số** ($1\sigma$ SE, khoảng tin cậy 95%). Lưu ý: *"không khác biệt có ý nghĩa thống kê"* **không đồng nghĩa** với *"đã hội tụ"*.
6. **Luôn có mục kết thúc "Chưa kiểm chứng / Hạn chế":** Mỗi báo cáo / README kỹ thuật phải kết thúc bằng danh sách rõ ràng những gì chưa đo, giả thiết mô hình và giới hạn công cụ.
7. **Trung thực kỹ thuật & phản biện có bằng chứng:** Không biết hoặc chưa chạy thì nói thẳng. Nếu nhận xét của người dùng hoặc người review sai, phải chỉ ra kèm bằng chứng cụ thể, không đồng ý cho qua.
8. **Xin xác nhận trước các thao tác lớn:** Hỏi người dùng trước khi sửa layout, đổi công cụ, chạy mô phỏng trên 30 phút, hoặc push lên GitHub.
