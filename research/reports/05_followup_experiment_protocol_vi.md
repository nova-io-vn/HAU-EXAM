# Giao thức thí nghiệm tiếp theo

## Câu hỏi nghiên cứu và tiêu chí quyết định

- RQ1 hiện trả lời được lượng ngữ cảnh và độ trùng đoạn. Phần đủ căn cứ cần nhãn tham chiếu ở cấp dữ kiện, giả thiết hoặc quan hệ, có trang và đoạn.
- RQ2 chỉ có phân tích thăm dò. Chỉ tiêu chính khi mở rộng là khóa đúng và duy nhất, với cấu hình khóa trước khi tạo dữ liệu và hai người chấm độc lập.
- RQ3 phân biệt cả ba mức khớp chuỗi, hỗ trợ suy luận và thực sự được gửi cho mô hình. Tách điều kiện đổi prompt khỏi điều kiện đổi retriever.
- RQ4 báo token, thời gian và chi phí theo lượt. Chi phí theo câu dùng ngay đợi bộ nhãn nối đúng mã lượt.
- RQ5 có thể đo bằng dữ liệu đầu vào cố định và nhãn chuyên môn, dùng ma trận phát hiện theo từng lỗi. Bản hiện tại chỉ mô tả chẩn đoán và kiểm tra hậu nghiệm.
- RQ6 báo các lỗi đã xác minh và các trường hợp khó phân loại, giữ nguyên phạm vi mẫu.

## So sánh dự kiến

Giữ nguồn, phiên bản model, prompt cơ sở, temperature 0,2, giới hạn đầu ra, số câu, retry và ngân sách giống nhau trong từng khối. Thí nghiệm ngân sách tự nhiên chạy riêng với thí nghiệm ghép trần. Chọn cấu hình trên nguồn phát triển và tách cả họ Giải tích II khi chia nguồn. Loại bỏ tham chiếu tên phương pháp khỏi đầu vào người chấm. Lấy mẫu lại theo cụm nhiệm vụ và kiểm tra theo họ nguồn sau khi có số cụm đủ lớn.

Pilot tối thiểu có hai nhiệm vụ, ba chế độ (toàn văn, BM25 và theo khía cạnh), mỗi model một lượt. Tổng 12 lượt và 36 câu yêu cầu. Phép ngoại suy từ chi phí trong A cho dự toán 6 lượt GPT khoảng 0,010 USD, trước dự phòng retry. Đây là dự toán, chưa xác nhận đơn giá thực trả hoặc mức sử dụng GPU. Thực nghiệm phân bổ 24 nhiệm vụ × 6 điều kiện × 2 mô hình × 3 lần lặp là 864 lượt và 2.592 câu yêu cầu. MMR, BGE-M3 và BM25 kết hợp BGE-M3 đã có kết quả truy hồi offline. Thực nghiệm sinh câu mới với các đối chứng này còn chờ thiết kế ghép ngân sách và nguồn lực.

### Kiểm chứng V0–V5

Khóa tập câu đầu vào và thứ tự mù trước khi thực hiện. V0 giữ nguyên đầu ra. V1 áp kiểm tra cấu trúc. V2 thêm kiểm trích dẫn. V3 thêm đánh giá căn cứ ngữ nghĩa. V4 dùng trình giải mù có nguồn, không nguồn và đảo phương án. V5 tổ hợp kiểm chứng, quy tắc kết hợp xác định trên tập phát triển. So sánh quyết định lọc trên bộ nhãn chuẩn. Ghi đúng bị loại, sai bị bỏ sót, thời gian và chi phí. Đánh giá cơ chế sửa riêng bằng phiên bản mới, lưu khóa gốc.

Thông tin để chạy đủ so sánh trả phí chưa được xác nhận. Nhật ký cần mã commit, định danh model, mã prompt, mã nguồn học liệu và chỉ số đoạn, số token, retry, trạng thái lỗi và thời gian. Không công bố dữ liệu học liệu chưa xác minh quyền.
