# So sánh chuyên môn ghép theo nhiệm vụ và mô hình

Giữ cố định một vị trí trong ba vị trí yêu cầu sinh ở mỗi khối nhiệm vụ × mô hình. Chọn vị trí với seed 202612026. Dùng cùng vị trí ở sáu điều kiện, giấu tên điều kiện, model và khóa, xáo phương án, ghi lời giải rồi mới đối chiếu. Mẫu có 96 vị trí, gồm 93 câu trả về và 3 vị trí không có câu. Một câu trả về chưa xác định được lựa chọn đúng một cách tin cậy. Mỗi điều kiện giữ mẫu số 16 kể cả đầu ra thiếu. [Nhãn chi tiết](../evaluation/bank430/paired_quality_a_96.csv)

| Điều kiện | Trả về | Đạt cấu trúc | Khóa đúng, duy nhất | Dùng ngay về nội dung |
|---|---:|---:|---:|---:|
| Không ngữ cảnh | 16 | 15 | 12 | 9 |
| Toàn văn | 15 | 15 | 12 | 9 |
| Cosine trên véc-tơ băm | 16 | 16 | 13 | 12 |
| BM25 | 15 | 15 | 13 | 9 |
| Theo khía cạnh | 15 | 15 | 12 | 4 |
| Yêu cầu căn cứ | 16 | 15 | 12 | 8 |

Truy hồi theo khía cạnh ngang toàn văn ở tỷ lệ khóa đúng, duy nhất theo mẫu số yêu cầu (12/16). Chênh lệch 0 điểm phần trăm có khoảng lấy mẫu lại 95% từ −25 đến +25 điểm phần trăm. So với BM25, chênh lệch −6,25 điểm phần trăm với khoảng từ −25 đến +12,5 điểm. Tiêu chí dùng ngay về nội dung cho tín hiệu thấp hơn ở truy hồi theo khía cạnh (4/16 so với 9/16 của BM25 và toàn văn). Với cùng lượt gọi, một câu khác có thể cho kết quả khác. Mỗi nhiệm vụ là một cụm lấy mẫu lại, giữ cả hai mô hình. Kết quả còn nhạy với người chấm và cách hiểu mệnh đề thiếu điều kiện. [Chênh lệch ghép cặp](../tables/paired_question_quality_a_effects.csv)

Đây là đánh giá mù của đầu ra thực nghiệm A đã lưu. Phép chấm không bổ sung thêm lượt gọi GPT hoặc Gemini. Các câu có thể trùng với những mẫu chẩn đoán khác của A. Không cộng số phiếu của các nghiên cứu với nhau để suy ra số câu độc lập.
