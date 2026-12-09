# Phase 5. Thực nghiệm lặp thu hồi từ production

Khôi phục 15 lượt chạy lặp được ghi trong audit cũ dưới trạng thái tạm thời. Đọc lại chi tiết trực tiếp cho thấy cả 15 lượt lặp và 15 lượt ghép trong C hoàn tất. Các cặp gồm năm chủ đề kinh tế và ba cấu hình BM25 100/15, theo khía cạnh 100/15 và theo khía cạnh 350/60. Trong mỗi cặp, ID tài liệu, nhà cung cấp, trường model, hash mô tả và nội dung cấu hình trên API giống nhau. Mỗi lượt trả bốn câu, tổng 120 đầu ra. Trường model chưa chứng minh được revision máy chủ hoặc seed giống nhau.

Trung vị Jaccard của bộ câu dẫn chuẩn hóa là **1/7**. Chỉ có hai chữ ký câu dẫn–phương án–đáp án trùng giữa hai lượt của cùng cặp. Chỉ số trùng chữ không đo tương đương ý nghĩa.

Chọn ngẫu nhiên một câu mỗi lượt với seed 202612023. Xáo phương án và đảo thứ tự tập, tách mã lượt và khóa. Giải hoặc đối chiếu với học liệu trước khi mở khóa. Cả mẫu chỉ gồm nội dung kinh tế. Không dùng 30 câu này để coi là 30 tác vụ độc lập.

| Lượt | Câu đã chấm | Khóa đúng | Khóa đúng và duy nhất | Dùng ngay |
|---|---:|---:|---:|---:|
| Trong C | 15 | 13 | 12 | 9 |
| Chạy lặp ngoài C | 15 | 15 | 14 | 8 |

Số khóa đúng và duy nhất cao hơn ở lượt lặp trong mẫu này, còn số câu dùng ngay thấp hơn. Cấu hình không có mục tiêu tối ưu theo kết quả này. Thứ tự thời gian không được ngẫu nhiên và việc lặp xuất phát từ vận hành. Không kết luận lần chạy sau tốt hơn, hay kỹ thuật truy hồi nào tốt hơn. Không có usage hoặc hóa đơn cho các lượt này nên không tính chi phí/câu dùng ngay. Không phát sinh sinh câu mới trong lần kiểm tra này.

Bootstrap 10.000 lượt theo năm cụm chủ đề cho chênh lệch mô tả tỷ lệ khóa đúng, duy nhất là +13,3 điểm phần trăm, khoảng phân vị 95% từ −13,3 đến +33,3 điểm. Với tỷ lệ dùng ngay, chênh lệch −6,7 điểm, khoảng từ −40 đến +20 điểm. Khoảng này phản ánh độ nhạy khi lấy lại mẫu năm chủ đề, chưa bao gồm bất định giữa người chấm. [Kết quả lấy mẫu lại](../statistics/phase05_repeat_topic_sensitivity.json)

[Đối chiếu từng cặp](../tables/phase05_paired_production_repetitions.csv) · [Phiếu đã đối chiếu khóa](../evaluation/bank430/pilot_blind_key_comparison.csv)
