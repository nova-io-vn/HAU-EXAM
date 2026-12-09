# Kiểm tra công thức từ ảnh trang và lớp chữ PDF

Chọn có chủ đích tám khối công thức từ tám trang vật lý thuộc ba tệp toán học. Đọc ảnh trang để lập biểu thức tham chiếu. So cùng khối với văn bản do PDFBox 3.0.5, phiên bản trong AI Service, và PyMuPDF trích xuất. Chấm `READABLE` nếu ký hiệu và quan hệ toán học của khối mục tiêu giữ được trong dạng tuyến tính. Chấm `LAYOUT_LOSS` nếu cận, chỉ số trên/dưới, biến đạo hàm hoặc toán tử bị thay đổi hoặc không còn gắn với đúng vị trí.

PDFBox giữ dạng đọc trực tiếp ở 2/8 khối. PyMuPDF giữ ở 1/8 khối. Ví dụ, công thức Gamma bị trải phẳng số mũ trong cả hai bản trích. Với phép đổi biến hai chiều ở S02 trang vật lý 25, PDFBox giữ trị tuyệt đối Jacobian và các dấu tích phân. PyMuPDF biến dấu tích phân kép thành `ZZ`. Một trường hợp khác xuất hiện ngay trên ảnh PDF gốc, S01 trang vật lý 163 in đạo hàm theo z của R trong thành phần thứ hai của curl, nơi công thức toán học đòi đạo hàm theo x. Phải phân biệt lỗi nguồn với lỗi trích xuất.

Đây là kiểm tra có chủ đích trên các khối có bố trí hai chiều. Không ngoại suy thành tỷ lệ lỗi của tất cả công thức trong học liệu. Chưa đánh giá OCR công thức trả phí. [Bảng từng khối và SHA-256](../tables/pdf_formula_probe.csv)
