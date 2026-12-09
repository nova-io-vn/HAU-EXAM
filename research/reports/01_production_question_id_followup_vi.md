# Đối chiếu ID câu hỏi production

Đã mở ngân hàng trên Chrome bằng phiên Giảng viên và xác nhận trang chi tiết. Sau đó đọc API Question Service với sắp xếp theo thời điểm tạo để tránh nhầm câu vừa cập nhật với câu vừa tạo. Phạm vi Giảng viên cho thấy **430 mục** gồm cả các nguồn khác AI.

| ID production | ID nghiên cứu | Kết quả |
|---|---|---|
| `41aa980a-13f6-48e0-a6f3-5c9751d34d1f` | S10-016 | Câu đầu trên Chrome, nguồn AI, bản nháp, đã thuộc tập C |
| `40612b6f-beee-4163-a8e2-31fe79d81c72` | S10-015 | Đã thuộc C |
| `d3146b24-cde3-4e40-99e1-37f93ae063ae` | S10-014 | Đã thuộc C |
| `7c4d07b6-3de0-4788-bbf4-2cc1251fe0d4` | S10-013 | Đã thuộc C |

Đó là toàn bộ bốn mục có thời điểm tạo sau dấu vết truy hồi muộn nhất của C trong phạm vi API đã đọc. Chúng được ghi vào ngân hàng khoảng 9 giây sau thời điểm truy hồi và đều khớp câu dẫn cùng bốn phương án trong C. Chưa có bằng chứng về một ID mới ngoài C sau mốc này. Các mục hiện có ngoài C vẫn có thể thuộc đợt thử nghiệm khác hoặc nguồn thủ công trước mốc. Câu hỏi ngoài phạm vi tài khoản chưa được kiểm tra.

## Kiểm chứng thêm câu S10-016

Đối chiếu học liệu Lịch sử Đảng theo đúng SHA-256. Đoạn OOXML 210 xác định bối cảnh Đại hội IV, đoạn 213 nêu định hướng ưu tiên công nghiệp nặng có điều kiện. Khóa A có căn cứ và là phương án phù hợp duy nhất trong bốn lựa chọn của câu. Câu dẫn hỏi một chính sách năm 1976 trong khi tác vụ được gắn chủ đề Đổi mới và chuyển biến kinh tế. Đề xuất chuyển mục hoặc viết câu hỏi tập trung vào Đại hội VI. Việc kiểm chứng đọc học liệu sau khi đã thấy khóa trên giao diện, nên được lưu riêng ngoài mẫu cân bằng 40 câu. Chưa xác minh đoạn này có thực sự được gửi cho mô hình hay không.

[Snapshot đọc production](../data/production_new_question_lookup.json) · [Phiếu đối chiếu bổ sung](../evaluation/followup_production_verification.jsonl)
