# Thực nghiệm bổ sung trên bộ 36 học liệu

## Phạm vi đã xác minh

Production có 38 tài liệu ở thư viện C130124. Sau khi loại QAGT2-C03.pdf và Đinh Quốc Bảo - Báo cáo thực tập.docx, 36 tệp còn lại đều khớp SHA-256 với bản gốc trong thư mục demo/mơi. Có 35 PDF và một DOCX. Tài liệu lịch sử PDF và DOCX cần được xem xét cùng nhóm nguồn nếu trùng nội dung. Hai giáo trình hệ thống nhúng cũng cần đối chiếu mục lục và tác giả trước khi phân nhóm nguồn.

Lô thử dùng ba nhiệm vụ về độ cong, thang đo thống kê và ngăn xếp/hàng đợi. A130124 tái sử dụng hoặc tạo môn tương ứng, gắn C130124, tạo mục chuyên môn đã đối chiếu và nạp bản giáo trình PDF vào Cấu trúc kiến thức. Các bản tự trích xuất ở trạng thái READY được giữ để rà soát. C130124 gửi các tác vụ bằng tài liệu gốc đang có trong thư viện. Không dùng phiếu đánh giá cũ làm nhãn cho câu mới.

## Thiết kế chính đang chuẩn bị

- Mục tiêu 4.536 câu yêu cầu từ 1.512 lượt: 36 nhiệm vụ × 7 điều kiện × 2 mô hình × 3 lần lặp × 3 câu. Báo số thực tế trả về riêng. Chốt chương, chủ đề, vị trí nguồn và nhóm nguồn trước khi chạy chính.
- Bảy điều kiện dự kiến gồm không ngữ cảnh, toàn văn trích xuất, cosine trên véc-tơ băm, BM25 có tách từ tiếng Việt, theo khía cạnh, Dense và Hybrid. Lô thử production chỉ kiểm tra các chế độ native hiện có. BM25 native không được ghi nhãn là BM25 có tách từ tiếng Việt nếu pipeline không dùng bộ tách từ đó.
- So sánh các phương pháp xếp hạng dưới cùng trần token bằng pipeline gửi ngữ cảnh có kiểm soát. Lưu danh sách đoạn, nguồn, thứ tự, token và cấu hình. So sánh thêm với đường cơ sở không ngữ cảnh và toàn văn theo ngân sách tự nhiên. Không đồng nhất top-k và chunk size với cùng số token.
- Dùng thứ tự điều kiện được xáo trộn có seed, mỗi lượt có mã riêng và ghi nhận job ID trước khi gửi lượt tiếp theo. Theo dõi provider, ngân sách OpenAI và thời gian xử lý. Production hiện chỉ có một mô hình GPT-4.1 mini đang hoạt động, và chưa hỗ trợ tham số chọn mô hình riêng từng tác vụ.
- Chưa gửi lô chính cho các điều kiện chưa có đường chạy tương thích. Cần xác nhận Dense, Hybrid, trần token và mô hình thứ hai trên cùng luồng sinh. Lô thử được lưu tách biệt trong pilot/.

## Kiểm tra văn bản đầu vào

Trích xuất kiểm tra cục bộ bằng PyMuPDF cho 35 PDF và đọc văn bản XML của DOCX. 35/36 tệp có văn bản. Kỹ thuật công trình.pdf có 253 trang, không trang nào trả về lớp văn bản. Giữ tài liệu này trong kiểm kê và cần OCR rồi đối chiếu bản gốc trước khi đưa vào điều kiện truy hồi. Thiết kế trên 35 nhiệm vụ còn lại yêu cầu 4.410 câu nếu các nhiệm vụ và các điều kiện đều đủ điều kiện chạy.

## Pilot ngữ cảnh cùng trần và lượt chạy chính đầu tiên

- Các phương pháp trong khối cùng trần dùng cùng cửa sổ 5 trang quanh trang tham chiếu, phân đoạn 100 đơn vị cách trắng và chồng lấp 15. Ghi vị trí trang PDF và chỉ số đoạn. BGE-M3 chạy từ revision trong model cache, pooling CLS và chuẩn hóa L2. Hybrid hợp nhất thứ hạng BM25 đã tách từ và Dense bằng RRF k=60.
- Các phương pháp cùng gửi ngữ cảnh ở trường additionalRequirements của API chính thức và đặt contextMode=NO_CONTEXT để backend không chọn thêm đoạn. API vẫn nhận documentId của PDF gốc và lưu job, kết quả theo luồng thông thường. Nhãn phương pháp nằm trong hồ sơ nghiên cứu. Trace native báo NONE vì bộ chọn chạy bên ngoài AI Service, không dùng trace native để suy ra phương pháp. Trần 256 token o200k_base chỉ áp dụng cho đoạn nguồn, không bao gồm phần chỉ dẫn, request JSON hoặc framing provider.
- Các lượt đối chứng không ngữ cảnh và toàn văn trích xuất chạy native trên PDF gốc. Lô này giữ ba lượt lặp, có hồ sơ riêng trong main_gpt_baselines. Toàn văn sử dụng toàn bộ văn bản model nhận qua pipeline native; khối cùng trần chỉ phân đoạn cửa sổ 5 trang đã định. Chỉ so sánh công bằng giữa các bộ xếp hạng trên cùng cửa sổ và cùng trần.
- Tài liệu hướng dẫn chấm GV1–GV3 đã chuẩn bị. Phiếu chính thức chỉ điền sau khi chốt lô sinh. Các lượt thử ở matched_context_pilot không được cộng vào nhóm chính.

## Mở rộng bộ tác vụ và xử lý lỗi vận hành

- Bộ đã đóng khóa cho khối tiếp theo gồm 33 nhiệm vụ. Dự kiến 1.386 lượt, yêu cầu 4.158 câu khi chạy đủ hai mô hình, bảy điều kiện và ba lần lặp. Ba học liệu nằm ngoài đợt này: Kỹ thuật công trình cần OCR và hai bản nháp cấu trúc Toán kỹ thuật, Xây dựng các hệ thống nhúng trả HTTP 500 ở luồng trưởng khoa. Tệp DOCX Lịch sử Đảng có phạm vi chương/chủ đề tạo bằng tay; đoạn nguồn truy vết theo số thứ tự đoạn văn. Hai học liệu Lịch sử Đảng được nhóm chung khi phân tích.
- Nhà cung cấp OpenAI từng báo AI_KEY_INVALID, làm lỗi 36/45 lượt khối truy hồi ban đầu. Sau khi khóa hoạt động lại, chạy bù đúng các ô lỗi với cùng request. Hồ sơ giữ cả ID lỗi và ID mới, chỉ tính một kết quả cuối cho mỗi ô.
- Từ bản gốc đọc được khoảng 3,604 triệu token o200k_base cho một lượt toàn văn trên 33 nhiệm vụ. Dự phòng riêng cho khối GPT là khoảng 16,02 USD, dùng hệ số an toàn và đơn giá dự phòng ghi trong gpt_budget_projection.json. Đây là dự toán, chưa có số thực trả và không tính lưu lượng ngoài nghiên cứu.
- Ngữ cảnh của các đề bài mở rộng lưu ở next_matched_contexts. phase5_run_remaining.py chỉ gửi sau khi có đủ ngữ cảnh cố định, có dự toán và cấu hình production đúng. Từng cụm được thu kết quả trước khi gửi cụm tiếp theo; lỗi provider hoặc cấu hình đổi sẽ dừng. Không lấy mẫu bù có chủ đích dựa trên chất lượng câu hỏi hoặc thiên lệch vị trí.

## Thứ tự chạy production và đơn vị lặp

Tiến trình Gemini-first đợi cụm GPT đã gửi hoàn tất, rồi dừng gửi GPT mới. Nó xác minh cả hai khóa, giữ Gemini đến khi đã đối chiếu đủ số ô Gemini và hàng đợi đã rỗng, rồi mới chuyển sang GPT. Định danh ô là tổ hợp nguồn, phương pháp, mô hình và lần lặp. Lượt sai định dạng đầu ra vẫn giữ trong mẫu số. Hồ sơ automation_status.json ghi chặng hiện tại, gemini_first_run.log ghi các job đã thu và gemini_first_errors.log ghi lỗi tiến trình.

Mỗi lượt gọi yêu cầu ba câu và mỗi tổ hợp có ba lượt gọi. Ba câu từ cùng một lượt có thể phụ thuộc nhau. Mỗi mô hình và phương pháp dùng cùng số câu trên một lượt, nên kết quả tiếp tục so sánh được với các lượt đã chạy. Không đổi cỡ lô trong khối thực nghiệm chính. Nếu khảo sát hiệu quả chi phí của gộp nhiều câu trên một lượt, dùng thí nghiệm riêng với số câu mỗi lượt là biến được kiểm soát.
