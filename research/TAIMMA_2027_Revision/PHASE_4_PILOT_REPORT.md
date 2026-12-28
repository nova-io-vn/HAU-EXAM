# Phase 4 — Pilot kỹ thuật và kiểm tra output

**Trạng thái: PILOT KỸ THUẬT HOÀN THÀNH; pilot so sánh hai mô hình CHƯA HOÀN THÀNH.** Đã xác minh bằng Generation Trace rằng 9 job thử thuộc GPT-4.1 mini; mỗi job yêu cầu 3 câu và hệ thống trả về 27/27 câu. Cả 27 câu qua kiểm tra cấu trúc cơ bản (đủ stem, bốn nhãn A–D đúng thứ tự, khóa thuộc A–D, có giải thích). Đây chỉ là kiểm tra luồng và schema, không phải đánh giá chính xác chuyên môn hay chứng minh chất lượng.

Trong mẫu nhỏ này có 6 lần trùng stem sau chuẩn hóa giữa các điều kiện; vị trí khóa phân bố {'B': 17, 'C': 8, 'D': 1, 'A': 1}. Vì cùng một nguồn/chủ đề và chỉ một lượt, không dùng các số này để kết luận thiên lệch đáp án hoặc hiệu quả retrieval. Các câu lặp sẽ được giữ nguyên ở dữ liệu thô; phiếu chấm sẽ cho biết mã mù và hỗ trợ phát hiện trùng để phân tích, không xóa mẫu.

**Chưa chạy pilot Gemini.** Lưu khóa Gemini vào cấu hình production sẽ ghi đè trường mã hóa duy nhất đang chứa khóa OpenAI; hệ thống không trả khóa hiện hữu để khôi phục. Tôi chưa thay cấu hình production để tránh làm hỏng GPT. Ngoài ra, login API của C130124 hiện trả `INVALID_CREDENTIALS`, nên các lượt tạo câu hỏi với role USER đang bị chặn.

Không có usage token thực tế trong job trace. Không ghi chi phí API chính xác cho pilot; log hiện chỉ lưu output và trace, không lưu usage provider.
