# Kiểm chứng đầu ra đã lưu

Đã sàng lọc 619 dòng đầu ra A và C. Tập B có 152 dòng đã thuộc C. Phiếu lịch sử của A được ghép theo nhiệm vụ, điều kiện, mô hình, thứ tự câu, câu dẫn và khóa. Dữ liệu giữ nguyên.

| Phạm vi | Có đánh giá chuyên môn | Khóa đúng | Khóa đúng và duy nhất | Dùng ngay theo phiếu hiện có |
|---|---:|---:|---:|---:|
| A, mẫu có phiếu và một phép tính chính xác bổ sung | 27/279 | 23/27 | 21/27 | 16/27 |
| C, mẫu bốn câu mỗi nguồn | 40/340 | 34/40 | 32/40 | 16/40 |

Tổng cộng 552 dòng chưa có nhãn chuyên môn. 66 phiếu nguồn là rà soát có hỗ trợ AI. Một câu xác suất được xác nhận lại bằng số học chính xác khi khóa đã có trong nhật ký. Không ghi đây là đánh giá mù mới. Chưa có tỷ lệ căn cứ chuyên môn trên toàn bộ đầu ra. Khớp nguyên văn trong điều kiện yêu cầu căn cứ của A là GPT 18/24, Gemini 19/24, theo quy tắc của script ban đầu.

Đã xác định ba lỗi khóa trong A và sáu lỗi khóa trong C ở các câu vẫn đạt cấu trúc. Các trường hợp đã xác định được lý do có bản sửa đề xuất riêng. Các mã không đủ căn cứ và chưa phân biệt nhiều đáp án với không có đáp án được ghi riêng. Tệp từ chối chỉ chứa các phiếu đã có quyết định loại, không suy luận từ dữ liệu chưa chấm.

[Kết quả từng dòng](../evaluation/question_reviews.csv) · [Rubric cho lượt chấm mới](../evaluation/expert_review_rubric_vi.md)
