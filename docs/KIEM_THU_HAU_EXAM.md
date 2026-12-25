# HAU EXAM — Hồ sơ kiểm thử chức năng

Ngày chạy 25/12/2026 trên Windows, Java 21. Kiểm thử cục bộ theo từng module. Không sử dụng dữ liệu sinh viên, không gửi thư thật, không triển khai production.

## Kết quả tự động

|Phạm vi|Đạt|Bỏ qua|Lỗi|
|---|---:|---:|---:|
|Sáu module backend trước AI và thông báo|158|0|0|
|AI Service|78|0|0|
|Notification Service|41|1|0|
|Web, Node test|44|0|0|

Maven chạy từ thư mục gốc bằng `mvn -B test`. Lần đầu dừng tại biên dịch notification-service vì thư viện Cloudinary không hỗ trợ phương thức flags trên Url. Đã sửa và chạy lại `mvn -B -pl notification-service test`. Đã chạy lại `mvn -B -pl ai-service test` sau khi bổ sung hai ca kiểm tra tài liệu. Bảng lấy kết quả cuối mỗi module, không cộng lặp. Xem báo cáo từng module trong target/surefire-reports. RealSmtpEmailSettingsIntegrationTest được bỏ qua.

Trong hau-exam chạy `node --test`, đặt VITE_API_BASE_URL trỏ về gateway local rồi chạy `npm run build`. Trong hau-exam-app chạy `npm run typecheck`. Build và kiểm tra kiểu không tính là kiểm thử thao tác người dùng.

## Các ca đã chạy bằng mã

|Mã|Thiết lập và thao tác|Mong đợi|Kết quả và bằng chứng|
|---|---|---|---|
|COV01|Dùng bộ dữ liệu có nhiều câu cho cùng một đơn vị, tính lại độ phủ|Đếm đơn vị phân biệt, tách chỉ tiêu độ khó|Đạt, CoverageServiceTest|
|COV02|Môn chưa có đơn vị, đọc báo cáo|Trả về 0, không chia cho 0|Đạt, CoverageServiceTest|
|COV03|Xét quyền xem môn dùng chung và môn ngoài phạm vi|Đúng quản trị viên chuyên môn được xem, các vai trò khác bị từ chối|Đạt, CoverageServiceTest|
|DOC01|Mô phỏng dung lượng đúng 20 MiB, mở bằng chủ sở hữu và tài khoản khác|Chủ sở hữu nhận PDF, no-store. Sai chủ sở hữu không đọc kho|Đạt, DocumentPreviewTest. Kiểm tra ở mức service/controller, chưa truyền tệp 20 MiB qua gateway|
|DOC02|Khai báo dung lượng lớn hơn 1 byte|Từ chối trước khi ghi kho|Đạt, DocumentPreviewTest|
|DOC03|Gửi định dạng ngoài danh sách cho service|Bị từ chối|Đạt, DocumentServiceTest|
|KT01|Đọc mục lục lặp với thân bài, tên chương xuống dòng, chương II và mục 1.1.1|Hai chương riêng, không nhân đôi mục và giữ đúng cấp|Đạt, TextbookOutlineTest|
|KT02|Đưa văn bản không có tiêu đề vào bộ nhận diện|Không bịa chương|Đạt, TextbookOutlineTest|
|CHAT01|Gửi ảnh chụp màn hình cùng nội dung bằng dịch vụ nhắn tin với kho giả lập|Tin có cả nội dung và ảnh|Đạt, SupportChatServiceTest|
|CHAT02|Hai người tham gia thử thu hồi tin do một người gửi|Chỉ người gửi được thu hồi|Đạt, SupportChatServiceTest|

## Phiếu nghiệm thu cần chạy trực tiếp

Chuẩn bị môi trường local có gateway, PostgreSQL, RabbitMQ, Redis và kho tệp thử nghiệm. Dùng tài khoản giảng viên G, quản trị viên chuyên môn Q cùng khoa, quản trị viên hệ thống S. Dùng học liệu được phép chia sẻ. Chưa đánh dấu đạt cho các ca sau.

|Mã|Vai trò và bước làm|Kết quả mong đợi|Thực tế|
|---|---|---|---|
|UI01|Q mở Độ bao phủ kiến thức cho môn có 10 đơn vị, 6 đã phủ. Đặt 80%, tải lại|Hiện 60%, còn thiếu 2, duy trì mục tiêu trên trình duyệt này|Chưa chạy|
|UI02|Q đặt mục tiêu dễ 2, vừa 1, khó 1 cho đơn vị chỉ có 1 câu dễ. Mở lại môn|Đã phủ nhưng còn thiếu 1 dễ, 1 vừa, 1 khó|Chưa chạy|
|UI03|G tải PDF, DOCX và TXT có tiếng Việt, bấm Xem trước sau khi tải lại trang|PDF giữ bố cục, tài liệu còn lại hiển thị văn bản, đóng mở không lẫn tệp|Chưa chạy|
|UI04|Q tải giáo trình PDF, mở bản gốc, đối chiếu cây chương, sửa tên mục rồi xác nhận trên môn thử|Không hiện JSON, cấu trúc lưu đúng thay đổi|Chưa chạy|
|UI05|G và Q tải PDF hợp lệ 20 MiB rồi tệp vượt 1 byte|Tệp đầu thành công qua gateway, tệp sau bị chặn|Chưa chạy|
|UI06|G lần lượt chọn các cách dùng học liệu, xem mô tả và các trường độ dài, phần lặp, số đoạn. Không gửi yêu cầu tính phí|Nhãn dễ hiểu, giá trị kỹ thuật vẫn ánh xạ như cũ|Chưa chạy|
|UI07|G đính kèm ảnh PNG 2 MB, nhập mô tả lỗi có dấu, gửi Q một lần, cả hai tải lại|Một tin duy nhất, đủ ảnh và chữ, không có lỗi dữ liệu|Chưa chạy|
|UI08|G gửi kèm PDF nhỏ, Q mở tài liệu. G thu hồi rồi Q tải lại hội thoại|Tài liệu đúng trước khi thu hồi, không cấp liên kết mới sau thu hồi|Chưa chạy|
|UI09|G thử riêng tin chữ, riêng ảnh và tệp vượt 5 MiB theo cấu hình mặc định|Hai trường hợp hợp lệ gửi được, tệp quá lớn có cảnh báo|Chưa chạy|
|UI10|Trên điện thoại mở TXT, PDF, quay lại rồi gửi ảnh kèm chữ|TXT hiện trong ứng dụng, PDF chuyển sang trình mở của thiết bị, người nhận có đủ nội dung|Chưa chạy|
|UI11|S mở trang quản trị, G mở thư viện, Q mở cấu trúc|Menu và dữ liệu đúng phạm vi từng vai trò|Chưa chạy|

Khi nghiệm thu ghi mã ca, phiên bản, nền tảng, người thực hiện, kết quả quan sát, đạt hoặc không đạt, mã lỗi và ảnh đã che thông tin cá nhân. Chạy lại các ca không đạt sau sửa. Xem thêm KIEM_THU_AN_TOAN.md.
