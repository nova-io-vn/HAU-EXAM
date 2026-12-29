# Tiến độ hoàn thiện bằng chứng thực nghiệm

## Đã hoàn thành

- Kiểm tra 4 PDF mới trên local và đối chiếu SHA-256 với tài liệu production.
- Chọn 3 nguồn đủ tính toàn vẹn: VLSI (37), Quản trị nhân lực (38), Quản trị marketing (40). Loại source 39 vì tệp hiện có chỉ chứa phần đầu giáo trình.
- Tạo môn, chapter/topic và gắn phạm vi nghiên cứu cho 3 nguồn thay thế qua các luồng API hiện có; không thay đổi mã backend.
- Chuẩn bị và kiểm tra hash 15 ngữ cảnh cho 5 phương pháp retrieval, trần 256 token.
- Đối chiếu runner: 33 tác vụ hiện hành = 3 tác vụ pilot + 30 tác vụ có cấu trúc đủ điều kiện. Hai record HTTP 500 bị lọc; học liệu source 19 bị loại do không trích xuất được văn bản.
- Xác định rõ thiết kế cuối có 8 điều kiện. Điều kiện prompt yêu cầu bằng chứng dùng ngữ cảnh aspect-aware và thêm yêu cầu trích câu nguồn; không tính nó là thuật toán retrieval độc lập.
- Lập dự toán bổ sung OpenAI riêng, tổng dự toán bảo thủ hiện là 18,7838 USD, thấp hơn trần 50 USD. Đây là ước tính, không phải hóa đơn/billing.

## Đang chạy

- GPT-4.1 mini: lô hiện hữu 33 tác vụ × 7 điều kiện × 3 lượt lặp, mục tiêu 693 ô. Runner PID 66344 đang hoạt động. Không sửa queue hoặc đổi provider khi runner này còn chạy.

## Còn phải làm

1. Đợi lô GPT hiện hữu kết thúc và đối chiếu từng JSON/job ID.
2. Hoàn thành phần Gemini của ma trận 33 × 7 × 3; giữ riêng các lượt `INVALID_AI_OUTPUT` và provider failure.
3. Chạy 126 ô cho ba tài liệu thay thế × 7 điều kiện × 2 mô hình × 3 lượt lặp.
4. Chạy 216 ô điều kiện prompt bằng chứng × 36 tác vụ × 2 mô hình × 3 lượt lặp.
5. Tổng hợp số yêu cầu, số câu thực trả, đạt cấu trúc, lỗi, usage token, chi phí ước tính và kết quả kiểm chứng; không dùng 5.184 làm số câu đã sinh.
6. Xuất phiếu chấm sau khi chốt snapshot bất biến của toàn bộ câu trả về.

## Kiểm soát dữ liệu

- Không ghi đè JSON lỗi hoặc kết quả đã có.
- Không cộng dữ liệu của source 2, 7, 19 vào mẫu cuối.
- Không gộp các tài liệu lịch sử trùng nội dung thành nguồn độc lập.
- Không gọi câu trả về là “dùng được” trước khi có nhãn đánh giá tương ứng.
- Quyền chia sẻ PDF chưa được xác minh; hồ sơ nghiên cứu chỉ ghi metadata/checksum cho tới khi có căn cứ quyền sử dụng.
