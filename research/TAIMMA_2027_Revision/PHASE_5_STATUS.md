# Phase 5 — Tiến độ chạy thực nghiệm chính

**Đang chặn bởi quota production, không phải OpenAI billing.** Thiết kế đã cố định ở 4.896 câu yêu cầu, 1.632 job (816 mỗi mô hình): khối ngữ cảnh tự nhiên 24 nguồn × 8 điều kiện × 2 mô hình × 3 lượt × 3 câu; khối passage-cap 24 × 5 bộ chọn × 2 mô hình × 2 lượt × 3 câu, trần 256 token `o200k_base`.

## Đã chạy

- GPT-4.1 mini: 20 job chính được production chấp nhận và hoàn tất, 60 câu trả về.
- Một POST kế tiếp bị `429 AI_USAGE_LIMIT_EXCEEDED`; không gửi tiếp. Hai job đã accepted trước lỗi được admin poll và hoàn tất, không mất kết quả.
- 9 job GPT của pilot được chuyển riêng vào `pilot/gpt/`, không tính vào mẫu chính.
- Ước tính chi phí cho 20 job chính: 0,062846 USD; đây là ước tính cục bộ có biên dự phòng, không phải usage/billing provider.
- Tệp `gpt/T04_full_1.json` ghi lại request bị từ chối, không có jobId và không có câu trả về.

## Vì sao dừng

`AiUsagePolicy` trong AI Service mặc định giới hạn 30 tác vụ AI mỗi người dùng trong cửa sổ một giờ. Bộ đếm dùng chung cho sinh câu hỏi, phân tích và chat tài liệu; các hoạt động người dùng khác trong cùng cửa sổ cũng có thể tiêu quota. Chính sách được kiểm tra trước khi tạo job. Tôi không chuyển sang tài khoản khác để né quota và không tăng quota production khi chưa có chỉ đạo rõ vì đây là guard chi phí tác động mọi người dùng.

Để chạy toàn bộ, cần hoặc (a) tiếp tục theo hạn mức hiện tại và chờ/quản lý 30 lượt mỗi giờ, hoặc (b) chủ dự án phê duyệt tạm tăng `ai.usage.jobs-per-hour` trong production, áp dụng toàn hệ thống và khôi phục sau khi chạy. Hiện không có override env/deployment trong mã hiện tại; cấu hình đang dùng giá trị mặc định 30.

## Tệp kiểm toán

- `gpt/*.json`: dữ liệu chính đã tạo và trạng thái job.
- `pilot/gpt/*.json`: dữ liệu pilot tách riêng.
- `usage_estimates.json`: token/cost estimate cho thư mục chính.
