# Đối soát ma trận thực nghiệm cuối

## Mẫu và số lượt yêu cầu

Thiết kế cuối gồm 36 tác vụ nguồn, 8 điều kiện, 2 mô hình và 3 lần lặp: **1.728 ô sinh**. Mỗi ô yêu cầu 3 câu, vì vậy tổng mục tiêu là **5.184 câu được yêu cầu sinh**. Đây là quy mô thiết kế; số câu thực tế trả về, hợp lệ cấu trúc và đạt đánh giá phải được tính từ kết quả đã lưu.

Ba tài liệu thay thế được chọn là VLSI, Quản trị nhân lực và Quản trị marketing (source 37, 38, 40). Tài liệu Quản trị kinh doanh quốc tế (source 39) không được chọn vì tệp 41 trang hiện có kết thúc ở Chương 2 dù mục lục dẫn các chương sau ở trang in vượt quá 100. Ba nguồn thay thế đã có trong thư viện production và SHA-256 khớp với bản local. Đã chuẩn bị 15 ngữ cảnh truy hồi, mỗi ngữ cảnh tối đa 256 token; chưa gửi lượt sinh cho ba nguồn mới.

## Tám điều kiện

1. Không đưa ngữ cảnh truy hồi.
2. Toàn văn trích xuất.
3. Cosine trên véc-tơ băm.
4. BM25 có tách từ tiếng Việt bằng `underthesea`.
5. Truy hồi theo độ bao phủ khía cạnh.
6. Prompt yêu cầu bằng chứng: dùng cùng ngữ cảnh khía cạnh, nhưng yêu cầu lời giải trích một câu ngắn từ học liệu và giải thích quan hệ với đáp án. Đây là điều kiện prompt/căn cứ, **không phải thuật toán retrieval thứ sáu**.
7. Dense retrieval BGE-M3.
8. Hybrid retrieval bằng reciprocal-rank fusion, hằng số 60.

Do đó, ma trận 7 điều kiện trong runner GPT hiện tại chưa có điều kiện số 6 ở danh sách trên (`EVIDENCE_PROMPT`). Bảy điều kiện runner hiện có là hai baseline ngữ cảnh và năm phương pháp truy hồi. Không được gọi thiết kế đang chạy là ma trận 8 điều kiện.

## Trạng thái runner đang chạy

Runner GPT đang chạy với mục tiêu 33 tác vụ đủ điều kiện × 7 điều kiện × 3 lần lặp = 693 ô. Trong 32 bản ghi ở `next_tasks.json`, 30 bản ghi có cấu trúc đủ điều kiện; hai bản ghi HTTP 500 (source 2 và 7) được bộ lọc của runner loại ra. Ba tác vụ pilot source 24, 33 và 36 đã được tính trong 33 tác vụ. Source 19 bị loại vì PDF không có lớp văn bản đọc được. Cấu hình runner đang chạy được giữ nguyên.

Gemini đã ghi nhận 105 ô: 101 hoàn tất và 4 lỗi (3 `INVALID_AI_OUTPUT`, 1 `PROVIDER_FAILURE`). Trong khối gốc 33 × 7 × 3 còn 588 ô chưa được thử tại thời điểm ghi manifest; lỗi provider cần được đối soát trước khi quyết định chạy bù. Lỗi đầu ra không hợp lệ được giữ trong dữ liệu và không bị ghi đè.

## Phần còn thiếu sau khi runner GPT kết thúc

- 588 ô Gemini chưa chạy trong khối gốc, cộng một lần thử lại cho ô có `PROVIDER_FAILURE` nếu provider/config được xác nhận ổn định.
- 126 ô cho ba nguồn thay thế × 7 điều kiện hiện hữu × 2 mô hình × 3 lần lặp.
- 216 ô cho điều kiện prompt bằng chứng × 36 tác vụ × 2 mô hình × 3 lần lặp.

Tổng phần mở rộng thiết kế là 342 ô mới; số thực phải được tính lại từ file JSON ngay trước khi gửi để tránh trùng job. Dự toán OpenAI 16,0218 USD hiện có là dự toán, không phải số tiền billing đã xác nhận. Trước khi chạy bổ sung phải tính lại token/chi phí trên ba tài liệu mới và phần prompt bằng chứng, giữ tổng trong trần 50 USD.

## Giới hạn cần giữ trong bài báo

- Các outline tự nhận diện ở trạng thái `READY` chưa phải nhãn chuẩn đã được giảng viên xác nhận. Task của ba tài liệu mới dùng chương/chủ đề/trang đã đối chiếu thủ công; không suy rộng thành kiểm định độ chính xác của toàn bộ outline.
- Quyền phân phối học liệu chưa được xác minh; chỉ chia sẻ metadata cần tái lập nếu chưa có quyền phát hành PDF.
- Không cộng số câu yêu cầu với số câu trả về. Mọi tỷ lệ phải ghi mẫu số theo phạm vi tương ứng.
- Không kết luận phương pháp nào tốt hơn chỉ từ kết quả retrieval; chất lượng câu hỏi, độ phủ bằng chứng, chi phí và tỷ lệ lỗi được báo cáo riêng.
