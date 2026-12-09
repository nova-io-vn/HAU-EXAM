# Lỗi có bằng chứng ở cấp câu

- **Khóa đáp án sai**. Câu xác suất toàn phần ở A có bốn phương án 0,020, 0,019, 0,021 và 0,025. Phép tính chính xác cho 0,019. JSON đánh dấu C, trong khi phương án B đúng. Trường giải thích ghi tổng đúng. Đề xuất sửa khóa đã lưu.
- **Phương án trùng giá trị**. Câu S02-019 có hai cách tích phân cho diện tích 1. Phương án C tích phân trên miền phản xạ nên cho cùng giá trị với A. Có thể đổi C hoặc yêu cầu biểu diễn trực tiếp miền đã nêu.
- **Gán nhầm sự kiện**. Câu S06-007 gán chiến lược chung hai miền cho Hội nghị Trung ương 15 trong khi hai chiến lược được xác định tại Đại hội III. Đối chiếu PDF vật lý trang 92 và 94. Trường hợp ở A còn cho thấy trích dẫn đúng chữ vẫn có thể gán sai sự kiện.
- **Thiếu giả thiết**. Với tích phân đường, đẳng thức đạo hàm chéo cần điều kiện miền thích hợp để suy ra độc lập đường đi. Một trường hằng cũng có tính độc lập đường đi, tạo thêm cách trả lời nếu câu dẫn không chỉ rõ phạm vi.
- **Thiên lệch vị trí**. C có 204 khóa A, 99 B, 31 C và 6 D trước khi xáo trộn. Chưa đo được tác động lên bài làm của sinh viên hoặc tác động nhân quả của riêng prompt.
- **Trùng câu dẫn**. Có 30 dòng trong 14 nhóm trùng trong cùng nguồn của C. Không gán lỗi trùng ngữ nghĩa bằng so khớp chuỗi.

Sự thiếu căn cứ trong ngữ cảnh thực gửi và lỗi sinh khi đã có căn cứ cần được phân loại riêng. Với C, thiếu bản ghi nguyên văn của từng lời nhắc nên nhiều trường hợp chỉ có thể xác nhận lỗi ở đầu ra. Các bảng [câu mơ hồ](../evaluation/ambiguous_questions.csv), [lỗi căn cứ](../evaluation/grounding_errors.csv) và [đề xuất sửa](../evaluation/corrected_question_proposals.jsonl) chỉ chứa các trường hợp đã xác định.
