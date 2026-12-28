# Tiến độ nghiên cứu — TAIMMA 2027, Paper 379

## Phase 1 — Kiểm toán bài báo, dữ liệu cũ và reviewer
**Hoàn thành.** Kết quả đối chiếu cũ ở `audit.json`; giữ riêng dữ liệu cũ, không nhập vào tập thí nghiệm mở rộng. Các số của tập cũ được báo là 288 yêu cầu, 279 câu trả về; các nhãn 162 là phiên bản dữ liệu xác nhận cũ, không dùng để thay số liệu thí nghiệm mới.

## Phase 2 — Nguồn tài liệu và 24 nhiệm vụ
**Hoàn thành ở mức danh mục.** Chọn 24 PDF hash khác nhau từ kho PTIT; tạo 24 môn thử nghiệm PTIT379-T01…T24 và xác minh API hệ thống trả về đủ 24 mã. Việc nguồn gốc/quyền sử dụng vẫn cần kiểm tra trước khi công bố tài liệu hoặc phụ lục.

## Phase 3 — Dense, Hybrid, tách từ tiếng Việt và chuẩn hóa retrieval
**Hoàn thành.** Xem `PHASE_3_REPORT.md`. Đã cố định chunk 100/15, BM25, BGE-M3, RRF k=60 và thống kê token ngữ cảnh cho đủ 24 nguồn. Chưa có gold passage nên chưa có chỉ số retrieval quality.

## Phase 4 — Pilot
**Pilot kỹ thuật hoàn thành một phần.** 9 job GPT-4.1 mini đã trả 27/27 câu; 27 câu đạt kiểm tra schema cơ bản; có 6 lần lặp stem giữa điều kiện. Xem `PHASE_4_PILOT_REPORT.md`. Chưa có pilot Gemini và không có usage token thực trong job trace. C130124 login từ tệp tích hợp hiện bị 401. Tránh đổi provider production vì trường API key duy nhất sẽ ghi đè khóa GPT hiện đang lưu.

## Phase 5–10
**Đang chặn bởi quota production.** 20 GPT job chính hoàn tất, trả 60 câu; job kế tiếp nhận 429 `AI_USAGE_LIMIT_EXCEEDED`. Xem `PHASE_5_STATUS.md`. Không né quota bằng tài khoản khác.

## Phase 6–10
**Chưa hoàn thành.** Chưa tạo phiếu đầy đủ, chưa có đánh giá giảng viên cho tập mới, chưa phân tích thống kê mới, chưa sửa bản thảo, chưa làm response/camera-ready.

## Chặn hiện tại

1. Cập nhật credential C130124 ngay trong `.env.integrations.local` trên máy của chủ dự án và báo đã cập nhật; không gửi mật khẩu trong chat.
2. Trước khi đổi provider production, cần chọn rõ có chấp nhận ghi đè khóa GPT hiện tại và để cấu hình chung production ở Gemini hay không. Không thể khôi phục khóa GPT qua API; trường mã hóa đang dùng chung cho một provider duy nhất. Có thể giữ cấu hình hiện tại và chạy Gemini ở môi trường cô lập nếu có sẵn môi trường đó.

Không có thay đổi nào được push lên Git.

## Phase 5 — Đối chiếu trên PDF nguyên bản

- T01 và T15, mỗi nhiệm vụ có ba điều kiện: không ngữ cảnh, BM25 và truy hồi theo độ bao phủ khía cạnh. Mỗi điều kiện có một lượt với GPT-4.1 mini, ba câu tiếng Việt, mức trung bình.
- 6/6 tác vụ hoàn tất, 18/18 câu được trả về. Kết quả này đo số đầu ra, chưa có chấm chuyên môn.
- Số ký tự ngữ cảnh ghi trong log (không ngữ cảnh / BM25 / theo khía cạnh): T01 0 / 10646 / 2254, T15 0 / 4619 / 2271. Các điều kiện truy hồi đặt cùng chunk size 500, overlap 80, top-k 2. Số ký tự thực gửi khác nhau. Job API không cung cấp usage token thực trả.
- Log, request và kết quả lưu tại phase5_pdf_comparison. Script chạy lại phase5_pdf_comparison.py nhận các mã nhiệm vụ. Script giữ job ID đã nhận và dừng khi gặp HTTP 429.
- T11 nhận 429 trước khi được cấp job ID. C130124 đăng nhập thành công. Quota và mô hình production giữ nguyên.
- Tập PDF so sánh này có cấu hình riêng. Không cộng vào 72 câu kiểm tra luồng PDF hoặc 60 câu của thiết kế thực nghiệm chính trước đây. Chưa có kết quả Gemini, dense, hybrid hay so sánh theo ngân sách token bằng nhau trong tập này.
