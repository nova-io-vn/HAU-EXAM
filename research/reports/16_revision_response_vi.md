# Xử lý phản biện

| Nhận xét | Đã xử lý | Còn mở |
|---|---|---|
| Tính mới và baseline | Thêm MMR, BGE-M3, RRF, ablation và so sánh ở cùng trần 128, 192 và 256 token cục bộ. Định vị bài là nghiên cứu thực nghiệm. | Nhãn căn cứ độc lập, thực nghiệm tạo sinh ở cùng ngân sách. |
| Dữ liệu thiếu provenance | Đối chiếu 430 ID, gồm 403 AI và 27 thủ công. D có 0 câu đủ phạm vi ở snapshot. | Gán duy nhất tác vụ cho 11 ID trùng chữ ký và kiểm đếm ngoài phạm vi tài khoản. |
| Thiếu kiểm chứng | Có 430 phiếu đánh giá. Thêm 311 lượt chấm mù theo rubric công khai. Đối chiếu 16 phép tính bằng công cụ. So sánh 96 vị trí ghép và chạy tự động V0–V5 trên 48 đầu ra cũ. | Bảy ID thiếu căn cứ để kết luận khóa. Nhãn chưa có kiểm định độ đồng thuận của giảng viên con người. |
| Chỉ số chi phí thiếu bất định | Tính lại token, phí ước tính và bootstrap ghép theo nhiệm vụ. Phân tích 15 cặp vận hành cùng cấu hình có dữ liệu lưu. | Hóa đơn và chi phí mỗi câu đạt yêu cầu của giảng viên. Chạy lặp mới có kiểm soát và lưu phí từng lần. |
| Thiếu phân tích PDF | Xác định 253/253 trang PDF thi công thiếu lớp văn bản, thử replay một đoạn OCR. Đọc ảnh 8 khối công thức và đối chiếu PDFBox/PyMuPDF. | Mẫu có chủ đích. Chưa đo OCR công thức trên bộ nhãn đại diện. |

Mức phản biện nội bộ sau sửa vẫn là Major Revision. Mức 6,5/10 trước đó là nhận xét tham khảo. Chưa gán điểm mới vì tiêu chí bằng chứng độc lập vẫn thiếu.
