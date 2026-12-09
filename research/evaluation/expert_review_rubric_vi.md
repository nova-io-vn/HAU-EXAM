# Phiếu và quy trình rà soát câu trắc nghiệm

Người chấm mở tệp mù, giải và nộp nhận xét trước khi đối chiếu khóa. Ghi riêng phương án giải được và giải thích A, B, C, D. Trường hợp nhiều cách hiểu, giữ tất cả phương án có thể bảo vệ được. Tệp ánh xạ chỉ dùng sau bước nộp. Việc xáo nhãn hỗ trợ giảm dấu hiệu vị trí đáp án. Không dùng số lượng câu cùng lượt làm số quan sát độc lập khi kiểm định.

| Tiêu chí | 0 | 1 | 2 |
|---|---|---|---|
| Chính xác sự kiện và phép tính | Sai dữ kiện hoặc tính sai | Sai sót nhỏ chưa đổi kết quả | Dữ kiện và phép tính nhất quán |
| Thuộc học liệu | Nội dung nằm ngoài nguồn | Nguồn có chủ đề nhưng thiếu một phần | Nội dung được xác nhận trong nguồn |
| Căn cứ chứng minh | Mâu thuẫn hoặc không liên quan | Liên quan nhưng thiếu mắt xích | Đủ dữ kiện và giả thiết để chứng minh |
| Bám nhiệm vụ | Lạc chủ đề | Đo một phần mục tiêu | Đúng mục tiêu đã ghi |
| Rõ ràng | Thiếu dữ kiện để giải hoặc nhiều cách hiểu | Hiểu được nhưng cần chỉnh từ ngữ | Câu dẫn đứng độc lập và đủ điều kiện |
| Phương án nhiễu | Hiển nhiên sai hoặc có lựa chọn đúng thêm | Một số nhiễu yếu | Các nhiễu hợp lý nhưng chứng minh được là sai |
| Lời giải | Sai lập luận hoặc không nhất quán với khóa | Đúng nhưng nhảy bước | Đủ lập luận và nhất quán với khóa |
| Độ khó | Lệch đáng kể mục tiêu dự kiến | Lệch nhẹ | Phù hợp với mức yêu cầu và lý do được ghi |

Đúng và duy nhất là hai trường độc lập. Ghi thêm cấp độ Bloom, loại mới (chuyển thể, đổi dữ kiện, vận dụng mới, chưa xác định), quyết định và lý do. Ghi NA khi phép đo không áp dụng, chưa có dữ liệu khi không truy được căn cứ. Với câu lịch sử, phải lần về chủ thể, thời điểm và đoạn dẫn nhập. Với câu toán, kiểm định giả thiết, thứ tự biến và sự tương đương của các phương án.

- ACCEPT đòi hỏi khóa đúng, duy nhất, đủ giả thiết và đủ căn cứ để duyệt.
- MINOR_REVISION dùng cho lỗi biên tập nhỏ. MAJOR_REVISION dùng khi cần sửa khóa, giả thiết hoặc phương án. REJECT dành cho câu không phù hợp. NEEDS_HUMAN_REVIEW dành cho thiếu bằng chứng hoặc bất đồng chưa giải quyết.
- Một trích dẫn khớp chữ có thể đạt kiểm tra chuỗi nhưng chỉ đạt mức 1 hoặc 0 về khả năng chứng minh. Neo nguồn và bằng chứng ngữ cảnh thực gửi là hai trường riêng.

Phiếu cũ dùng thang nhiễu 1–5 được bảo toàn, chưa quy đổi sang rubric này. Không lấy trung bình tổng hợp để lấn át lỗi khóa đáp án.

## Tiêu chí công khai áp dụng cho lượt chấm 311 câu

- Câu hỏi một đáp án tốt nhất cần một nhiệm vụ rõ, phương án cùng loại, đủ điều kiện để tự giải trước khi xem các lựa chọn và đúng một đáp án tốt nhất. Dùng lỗi suy luận hoặc hiểu nhầm thường gặp làm phương án nhiễu. [NBME về câu hỏi một đáp án tốt nhất](https://www2.nbme.org/nbme/IWTutorial/eIWW_3/index.html) · [Haladyna, Downing và Rodriguez, 2002](https://doi.org/10.1207/S15324818AME1503_5)
- Tách khả năng trả lời, độ rõ, sự liên quan và tính nhất quán của đáp án. Khi đáp án thiếu hoặc có hai biểu thức tương đương, ghi lỗi riêng dù bốn phương án đã đủ cấu trúc. [QGEval](https://aclanthology.org/2024.emnlp-main.658/)
- Đọc trang nguồn để xác định đoạn có chứng minh, chỉ liên quan, hay mâu thuẫn với cách gán đáp án. Đối chiếu văn bản nguồn gốc và nhật ký ngữ cảnh bằng hai trường khác nhau. [ARES](https://aclanthology.org/2024.naacl-long.20/)

Vòng bổ sung dùng các nhãn `?` khi chưa quyết định được và `-` khi các phương án đều không bảo vệ được. Lời giải và phân tích phương án được băm trước khi mở khóa. Cột `Quyết định sơ bộ` xét nội dung câu. Quyết định có xét nguồn chỉ cho phép dùng ngay ở lượt mới khi khóa đúng, duy nhất và có căn cứ nguồn xác nhận. Những trường nguồn chưa xác nhận được để trống. Mức độ khó là nhận định biên tập sơ bộ theo yêu cầu suy luận. Thời gian sửa thực tế, chất lượng lời giải gốc và tính mới để trống nếu chưa đo hoặc thiếu dữ liệu.
