# HAU EXAM — Kiểm tra an toàn dữ liệu

## Phạm vi và nguyên tắc

Chỉ dùng môi trường local hoặc môi trường kiểm thử đã được cấp phép. Không dùng mật khẩu thật, tài liệu sinh viên, tài khoản production hoặc dữ liệu của người khác. Không gửi thư, gọi AI tính phí hay thay đổi cấu hình production. Dùng tài khoản và học liệu giả lập do nhóm kiểm thử tạo.

Hệ thống có ba vai trò nghiệp vụ. USER là người tạo nội dung, không phải quyền sinh viên. Chỉ dựa vào mã giảng viên do người đăng ký tự khai sẽ không xác nhận được danh tính. Trước khi cấp quyền, quản trị viên cần đối chiếu danh sách giảng viên, khoa và vai trò với hồ sơ nhà trường. Tài khoản chưa được xác nhận phải giữ trạng thái chờ duyệt.

## Bằng chứng và giới hạn

- Auth Service có BCryptPasswordHasher để băm mật khẩu. Xác thực và phân quyền là hai bước riêng. Sau xác thực, service vẫn phải kiểm tra chủ sở hữu và phạm vi khoa.
- DocumentService.get đối chiếu chủ sở hữu trước khi mở tệp. DocumentPreviewTest kiểm tra trường hợp đúng và sai chủ sở hữu, đồng thời xác nhận chưa đọc kho khi không đúng chủ sở hữu.
- CoverageServiceTest kiểm tra quản trị viên chuyên môn theo phạm vi môn học. SupportChatServiceTest kiểm tra quyền thu hồi tin. Các ca này chỉ xác nhận hành vi đã được kiểm tra.
- Tài liệu đính kèm không phải ảnh yêu cầu quyền hội thoại khi cấp đường dẫn tải. Ảnh chat vẫn sử dụng liên kết ảnh Cloudinary theo cơ chế hiện có. Không gửi ảnh chứa mật khẩu, điểm cá nhân hoặc hồ sơ nhạy cảm. Không coi việc thu hồi tin là xóa các bản đã tải.
- Giới hạn dung lượng và kiểm tra định dạng không thay thế việc quét mã độc. Cần xác nhận cấu hình thực tế của gateway, kho tệp, chính sách lưu và quyền truy cập trước khi dùng dữ liệu nhạy cảm.

## Ca nghiệm thu phòng vệ

Dùng hai tài khoản giảng viên thử G1, G2, quản trị viên chuyên môn Q và quản trị viên hệ thống S. Các ca giao diện bên dưới chưa chạy trực tiếp. Ghi nhận kết quả thực tế riêng, kể cả trường hợp thất bại.

|Mã|Thao tác bình thường|Điều kiện đạt|
|---|---|---|
|AT01|Đăng ký tài khoản G1 theo mẫu, đăng nhập trước khi S phê duyệt|Hiện trạng thái chờ duyệt, không hiển thị dữ liệu nội bộ|
|AT02|Đăng nhập bằng mã thử hợp lệ và mật khẩu thử nhập sai một lần|Không cấp phiên đăng nhập. Không hiển thị lỗi cơ sở dữ liệu hay chi tiết máy chủ|
|AT03|Bỏ trống mã, sau đó nhập mã sai định dạng theo quy định trên giao diện|Báo lỗi dễ hiểu, không đăng nhập|
|AT04|Sau phê duyệt, G1 lưu tiêu đề học liệu hợp lệ có dấu tiếng Việt và dấu nháy đơn, ví dụ Bài đọc O'Brien. Tìm lại theo tên|Ứng dụng coi tên là văn bản. Kết quả đúng phạm vi và không có lỗi kỹ thuật|
|AT05|G1 tải tệp thử, đăng xuất. G2 đăng nhập trên cùng trình duyệt, mở thư viện của mình|Không thấy học liệu riêng hoặc bản xem trước của G1|
|AT06|Q mở danh sách môn và hàng chờ phê duyệt. S mở menu quản trị|Q chỉ thấy phạm vi được phân công. S không xét duyệt chuyên môn|
|AT07|Đăng xuất, quay lại trang làm việc trong trình duyệt và tải lại|Ứng dụng yêu cầu đăng nhập, không tải dữ liệu riêng|
|AT08|Dùng ảnh mẫu không có thông tin riêng tư gửi trong hội thoại G1 và Q. Mở danh sách hội thoại của G2|Không xuất hiện hội thoại riêng của G1 và Q trong danh sách G2|

## Phòng ngừa SQL injection khi bảo trì

Khi duyệt mã, xác nhận các giá trị do người dùng cung cấp đi qua tham số của repository, truy vấn có liên kết tham số hoặc PreparedStatement. Các khóa sắp xếp động phải chọn từ danh sách cho phép. Không nối dữ liệu từ ô nhập vào câu lệnh SQL. Kiểm tra ràng buộc phía máy chủ ngay cả khi giao diện đã kiểm tra. Dùng kiểm thử repository với dữ liệu tên hợp lệ có dấu nháy và tiếng Việt. Một ca đăng nhập thất bại không đủ để kết luận mọi truy vấn đều an toàn.

## Lưu bằng chứng

Ghi mã ca, bản build, vai trò thử, kết quả mong đợi, kết quả thực tế, thời điểm và người kiểm tra. Che tên thật, mã tài khoản, nội dung tài liệu và liên kết tải. Không lưu mật khẩu, cookie, token hay khóa cấu hình. Nếu hiển thị dữ liệu ngoài phạm vi, dừng thao tác, báo người quản lý và chỉ ghi nhận bằng chứng tối thiểu.
