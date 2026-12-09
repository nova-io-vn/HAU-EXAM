# Đối chiếu 430 mục trong ngân hàng production

Đọc API Question Service theo phạm vi Giảng viên lúc 00:22 ngày 02/12/2026 (UTC+7). Danh sách theo thời điểm tạo có **430 ID duy nhất**. Truy vấn riêng trạng thái lưu trữ trả một ID đã xuất hiện trong 430 mục. Trạng thái gồm 329 nháp, 99 đã duyệt, một bị từ chối và một lưu trữ. Đây là tổng trong phạm vi người dùng nhìn thấy trên web. Chưa có bản đếm PostgreSQL toàn hệ thống.

| Nguồn và nhóm đối chiếu | Số lượng |
|---|---:|
| Đầu ra AI thuộc tập C | 340 |
| Đầu ra AI từ 15 tác vụ chạy lặp ngoài C | 60 |
| Đầu ra AI từ một tác vụ dùng tài liệu ngoài bộ học liệu | 3 |
| Câu có nguồn MANUAL | 27 |
| Tổng ID trong ngân hàng | **430** |

Dùng chữ NFC, khoảng trắng chuẩn, bỏ nhãn tác vụ \`[Kxx]\` và chuyển dấu trình bày HTML về chữ. So khớp theo câu dẫn, tập phương án giữ cả số lần lặp, và nội dung phương án được đánh dấu đúng. Phép so khớp chịu được việc xáo nhãn phương án. Đa tập dấu vân tay của **403 mục AI trùng hoàn toàn** với đa tập 340 đầu ra C và 63 đầu ra từ 16 tác vụ ngoài C đọc trực tiếp. Khớp này xác minh số lượng và nội dung ở cấp đa tập. API ngân hàng không trả mã tác vụ, nên có 11 mục có hơn một đầu ra nguồn cùng dấu vân tay. Năm mục trong đó có ứng viên thuộc cả C lẫn nhóm chạy lặp. Không gán tùy ý một mã tác vụ cho các mục này.

Theo phép chuẩn hóa đã mô tả, **11 mục nằm trong 5 nhóm trùng hoàn toàn** về câu dẫn, phương án và đáp án. **70 mục nằm trong 32 nhóm trùng câu dẫn**. Đây là hai thống kê khác nhau và không cộng lại. Có 429 câu một đáp án và một câu nhiều lựa chọn. Cả 430 đạt các kiểm tra cấu trúc tối thiểu của phép kiểm ngân hàng, gồm nội dung hoặc ảnh, ít nhất hai phương án, phân biệt nhãn và số khóa hợp lệ theo loại câu. Kiểm tra này khác tiêu chuẩn bốn phương án của thí nghiệm A.

Kho tài liệu Giảng viên có 44 mục, gồm tệp gốc và các lát cắt. Nghiên cứu vẫn có 10 học liệu đã kiểm kê. Bản ghi tác vụ Giảng viên có 108 mục, bao gồm đủ 83 tác vụ C. Lần đọc quản trị trước đó thấy 109 tác vụ, thuộc phạm vi khác. Tất cả 60 đầu ra mới thu hồi thuộc mã tác vụ lặp đã xuất hiện trong nhật ký cũ. Ba đầu ra ngoài học liệu được giữ ở nhóm ngoài phạm vi và 27 câu thủ công được đánh giá riêng. Không có câu AI mới đủ điều kiện đưa vào D trong phạm vi 10 học liệu tại snapshot này. Có thể chốt D với 0 mục đủ điều kiện ở snapshot, đồng thời để mở việc đánh giá thêm khi xuất hiện dữ liệu mới.

[Snapshot tổng hợp](../data/production_bank_census_430.json) · [Chỉ mục từng ID](../data/production_bank_inventory_430.csv) · [Tác vụ ngoài C](../data/production_non_c_job_metadata.csv)
