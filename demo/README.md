# Kịch bản demo HAU Exam với học liệu Lịch sử Đảng

Dùng ba phần đầu của [Lịch sử đảng.docx](./Lịch%20sử%20đảng.docx). Bộ mẫu gồm 3 chương, 3 chủ đề, 6 đơn vị kiến thức và 18 câu trắc nghiệm. Mỗi đơn vị có một câu Dễ, một câu Trung bình và một câu Khó. [Ngân hàng câu hỏi](cau-hoi-lich-su.md) có đáp án và đoạn đối chiếu. [Dữ liệu JSON](bo-du-lieu-lich-su.json) là bản tham chiếu để điền biểu mẫu. Các mã C, T, K và LS dùng để tra cứu, hệ thống sẽ cấp định danh riêng khi lưu.

## 1. Chuẩn bị danh mục

Dùng tài khoản quản trị viên chuyên môn và giảng viên thuộc khoa phù hợp. Quản trị viên chuyên môn tạo môn **DEMO-LSD – Lịch sử Đảng Cộng sản Việt Nam – Demo**, rồi phân công giảng viên phụ trách môn. Tạo chương, chủ đề và đơn vị theo bảng. Đặt chỉ tiêu mỗi đơn vị là **1 Dễ, 1 Trung bình, 1 Khó**.

| Chương | Chủ đề | Đơn vị kiến thức |
|---|---|---|
| C01. Nguyễn Ái Quốc và sự ra đời của Đảng | T01. Tìm đường cứu nước và chuẩn bị tổ chức | K01-1. Quá trình tìm đường cứu nước · K01-2. Chuẩn bị tổ chức và hợp nhất |
| C02. Chuyển hướng chỉ đạo chiến lược 1939–1941 | T02. Hội nghị Trung ương 6, 7 và 8 | K02-1. Tiến trình qua ba hội nghị · K02-2. Nội dung chuyển hướng chiến lược |
| C03. Cách mạng Tháng Tám 1945 | T03. Thời cơ, chỉ đạo và diễn biến | K03-1. Thời cơ và quyết định tổng khởi nghĩa · K03-2. Diễn biến và kết quả |

## 2. Demo phân công và xét duyệt

1. Giao **3 câu**, mỗi mức độ khó một câu, ở đơn vị **K01-1**. Chọn hạn hoàn thành sau ngày demo.
2. Giảng viên nhập các câu **LS-01, LS-03, LS-05** từ ngân hàng mẫu, chọn đúng công việc được giao và gửi duyệt.
3. Quản trị viên chuyên môn duyệt từng câu. Đối chiếu tiến độ sau câu đầu tiên với kỳ vọng **1/3 đã duyệt**. Sau ba câu hợp lệ được duyệt, kỳ vọng **3/3**.
4. Để demo sinh đề, nhập và duyệt 15 câu còn lại. Cả 18 câu cần được lưu đúng đơn vị và độ khó. Khi đủ câu, độ bao phủ kỳ vọng là **6/6 đơn vị (100%)**.

## 3. Demo tạo sinh AI

Giảng viên tải **Lịch sử đảng.docx** ở Trợ lý AI, sau đó mở **Tạo câu hỏi bằng AI** và chọn chương **C03**. Chọn **RAG có kiểm tra trích dẫn và giải thích đáp án**, yêu cầu **3 câu tiếng Việt** ở mức Trung bình.

- **Truy vấn:** Hội nghị toàn quốc ở Tân Trào tháng 8/1945, nguyên tắc chỉ đạo Tổng khởi nghĩa và trình tự các mốc 19/8, 23/8, 30/8, 2/9.
- **Yêu cầu bổ sung:** Mỗi câu có bốn phương án và một đáp án đúng. Phân biệt câu hỏi về quyết định, nguyên tắc và diễn biến. Giải thích đáp án dựa trên đoạn nguồn.
- **Tham số gợi ý:** Kích thước đoạn 250, chồng lấn 50 và Top-k 5.

Mở tác vụ để xem trạng thái, model được ghi nhận và kết quả. Dùng ba câu AI để minh họa kiểm tra nguồn. Giữ chúng ở trạng thái Nháp nếu cần sinh đề với đúng ngân hàng 18 câu đã chuẩn bị. Chất lượng và số câu hợp lệ từ AI cần kiểm tra trong lần chạy thực tế.

## 4. Demo sinh bộ đề và xuất PDF

Tạo ma trận **Ma trận Lịch sử Đảng – Demo**, tổng **9 câu**. Với mỗi chương C01, C02, C03, đặt **1 Dễ, 1 Trung bình, 1 Khó** và áp dụng quy tắc ở cấp chương.

Sau khi duyệt đủ 18 câu mẫu, tạo bộ đề mã **DEMO-LSD-01**, thời lượng **20 phút**, phiên bản **101–102**. Bật đảo câu và đảo phương án, tắt chọn có hoàn lại. Mở từng phiên bản và xuất PDF. Số câu kỳ vọng là 9 mỗi phiên bản, với đủ ba mức độ khó ở mỗi chương.

Các con số ở trên là giá trị kỳ vọng của kịch bản. Khi dùng làm minh chứng cho đồ án, chụp màn hình từ lần chạy thật.
