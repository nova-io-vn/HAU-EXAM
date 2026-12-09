# Phase 2. Tiến độ kiểm chứng 430 mục ngân hàng

Lập phiếu cho từng ID trong snapshot 430 mục, kể cả câu thủ công và đầu ra AI ngoài C. Đã giải mù cả 27 câu thủ công. Các câu thủ công được đánh giá về nội dung và khả năng sử dụng từ câu dẫn, phương án và kiến thức chuyên môn. Không có tài liệu gốc liên kết cho từng câu thủ công, nên để trống xác nhận căn cứ theo nguồn. Mẫu 30 câu lặp được chấm riêng rồi nối vào ngân hàng qua dấu vân tay. Các phiếu C trước đó vẫn giữ nguyên nguồn chấm. Với các bản ghi có cùng dấu vân tay, một nhận xét có thể áp dụng cho nhiều ID. Nếu khóa hoặc tính duy nhất có kết luận bất đồng thì để trạng thái cần xác minh. Nếu chỉ khác quyết định biên tập thì giữ quyết định nghiêm hơn.

| Nguồn | ID ngân hàng | Có đánh giá | Đúng | Đúng và duy nhất | Dùng ngay | Chưa có đánh giá |
|---|---:|---:|---:|---:|---:|---:|
| AI | 403 | 92 | 81 | 77 | 40 | 311 |
| Thủ công | 27 | 27 | 26 | 26 | 15 | 0 |
| Gộp theo ID | 430 | 119 | 107 | 103 | 55 | 311 |

Có 116 nội dung khác nhau trong 119 ID đã đánh giá. Chỉ dùng các số gộp để theo dõi mức hoàn thành kiểm chứng. Mẫu AI có nhiều chiến lược chọn khác nhau. Không suy rộng tỷ lệ ở bảng ra toàn bộ ngân hàng hoặc dùng để so sánh nhân quả AI với thủ công. Các lượt rà soát là có hỗ trợ AI, chưa có giảng viên con người tham gia. Với trường hợp nghiêm trọng, phiếu đề xuất sửa được lưu riêng ngoài dữ liệu gốc.

Các lỗi được xác nhận bổ sung gồm công thức GDP tổng quát và rút gọn cùng đúng khi xuất khẩu ròng bằng 0, nhận định tuyệt đối rằng giá trị vàng không bao giờ giảm, và câu thủ công chỉ ghi “Ai là gì?” với các phương án lẫn phản hồi “Biết” và “Không biết”.

Kiểm tra lại 10 câu toán thủ công bằng SymPy hoặc định nghĩa cho 10/10 khóa khớp với phép xác minh. Ví dụ, với trường \((x^2y,y^2z,z^2x)\), phân kỳ tại \((1,2,3)\) là 22. [Kết quả kiểm SymPy và định nghĩa](../statistics/bank430_symbolic_manual_checks.json)

[Sổ đánh giá 430 ID](../evaluation/bank430/question_reviews.csv) · [Số liệu theo nguồn](../statistics/production_bank_review_430.json)

Phiếu chấm mù cho 311 ID còn lại có ba trang tính gồm câu hỏi, ô nhận xét và thang đánh giá. Mỗi câu được xáo thứ tự phương án và gắn mã phiếu. Tệp khóa lưu riêng. Cửa sổ trang chỉ xuất hiện khi đối chiếu được với dữ liệu nguồn của C. Khả năng chứng minh phải được người chấm ghi nhận riêng. [Phiếu Excel nội bộ](../evaluation/human_review_template.xlsx)
