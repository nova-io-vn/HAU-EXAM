# Rà soát chuyên môn toàn bộ snapshot ngân hàng

Snapshot ngày 02/12/2026 có 430 ID. Lượt bổ sung đánh giá 311 ID còn thiếu, xáo thứ tự phương án và ẩn khóa, lời giải gốc, tên model và phương pháp truy hồi. Nhận xét theo cả bốn phương án được lưu cùng SHA-256 trước khi đối chiếu khóa. Phân tích do AI thực hiện theo rubric biên soạn trắc nghiệm công khai. [Rubric và nguồn tham khảo](../evaluation/expert_review_rubric_vi.md)

| Nguồn | Có phiếu | Có kết luận về khóa | Khóa đúng | Đúng và duy nhất |
|---|---:|---:|---:|---:|
| AI | 403 | 396 | 366 | 353 |
| Thủ công | 27 | 27 | 26 | 26 |
| Tổng ID | 430 | 423 | 392 | 379 |

Trong 423 ID có kết luận về khóa, tỷ lệ khóa đúng là 92,7% và tỷ lệ đúng, duy nhất là 89,6%. Nếu giữ tất cả 430 ID ở mẫu số, tỷ lệ được xác nhận đúng, duy nhất là 88,1%. Có 7 ID chưa quyết định được vì thiếu nguồn gắn câu, không xác định được phạm vi của khẳng định hoặc câu dẫn thiếu điều kiện. Một ID có thể dùng chung nội dung và khóa với một ID khác. Các tỷ lệ là thống kê mô tả của snapshot, gồm câu lịch sử và câu mới chấm bằng quy trình khác nhau. [Sổ 430 ID](../evaluation/bank430/question_reviews.csv)

Trong 311 câu chấm mới, 14 câu không có phương án bảo vệ được, 9 câu có nhiều phương án bảo vệ được và 7 câu chưa quyết định được. Các lỗi đều giữ lại trong hồ sơ. Có 138 câu đủ điều kiện **về nội dung** theo vòng chấm này. Trong số đó, 8 câu có đoạn nguồn đã xác minh đầy đủ để đạt cửa kiểm bổ sung. Các quyết định dùng ngay của 119 câu lịch sử giữ quy ước từng lượt chấm. Bảng tổng hợp 193 quyết định dùng ngay về nội dung gồm 55 quyết định lịch sử và 138 quyết định mới. Con số này chưa đo khả năng sử dụng trong một kỳ thi.

Đã kiểm trực tiếp 26 vị trí nguồn trong vòng bổ sung. Có 17 vị trí đủ căn cứ, 4 chỉ liên quan và 5 mâu thuẫn với cách đặt câu hoặc khóa dự kiến. Các vị trí được chọn theo khả năng định vị và lỗi nghiêm trọng, nên không suy ra tỷ lệ căn cứ trên 311 câu. Cột ghi bằng chứng có nằm trong prompt sinh gốc vẫn chưa xác định khi thiếu nhật ký. Thời gian sửa thực tế, tính mới so với toàn văn và chất lượng lời giải gốc để trống nếu chưa đo. [Đối chiếu nguồn](../evaluation/bank430/source_anchor_checks.json)

Ví dụ lỗi toán học nổi bật là P107 và P195. Khai triển cột 4 của ma trận ở P107 cho −59. Hai định thức thành phần ở P195 là −2 và 2, nên định thức tích bằng −4. Cả hai câu thiếu giá trị tương ứng. Ở P084, nhân nghịch đảo với (1/\alpha) và chia nghịch đảo cho (\alpha) là cùng phép toán. P302 có cả đáp án số 2 và biểu thức −det(A) bằng 2. SymPy và số học chính xác xác nhận 16 phép kiểm thuộc vòng bổ sung. [Kết quả kiểm toán](../statistics/bank430_rubric_symbolic_checks.json)

Trong học liệu lịch sử S06, trang 90 ghi chủ trương cải tạo công thương nghiệp tư bản tư doanh ở Hội nghị Trung ương 14. Trang 92 ghi Hội nghị Trung ương 15 ra nghị quyết về cách mạng miền Nam. Các câu P123, P160 và P228 đã trộn nội dung hoặc ngày giữa hai sự kiện. P150 nêu các huyện phong trào lan đến như thể đó là nơi Đồng Khởi bắt đầu. Từng câu có đề xuất riêng để sửa tiền đề hoặc lựa chọn. [Các đề xuất sửa](../evaluation/bank430/corrected_question_proposals.jsonl)

Sổ tổng hợp và phiếu Excel là tài liệu nghiên cứu nội bộ. Dữ liệu production được giữ nguyên. [Phiếu đã chấm](../evaluation/HAU_EXAM_Phieu_cham_AI_311_20261202.xlsx)
