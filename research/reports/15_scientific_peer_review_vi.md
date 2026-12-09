# Ba góc phản biện mô phỏng bằng AI

Đây là đọc phản biện nội bộ từ ba góc nhìn, chưa có xác nhận của ba reviewer riêng hoặc giảng viên con người.

## R1 · Truy hồi thông tin

**Điểm mạnh.** Đã tái hiện 8/8 thứ tự đoạn và có thiết kế cùng trần ngữ cảnh. Công bố cả trường hợp phương pháp đầy đủ không vượt lên ở proxy.

**Vấn đề chính.** Proxy dùng chung tín hiệu từ vựng với hàm mục tiêu. Phép đo bổ sung dùng 19 đơn vị căn cứ thăm dò và một trần token chung cho BM25, dense, hybrid, MMR và phương pháp theo khía cạnh. Thứ hạng thay đổi theo trần. Nhãn vẫn thiếu kiểm chứng độc lập và tám nhiệm vụ chưa đủ cho ngoại suy.

**Vấn đề nhỏ.** Nêu rõ convention chỉ số đoạn và việc tính nhãn ngữ cảnh vào ngân sách. **Câu hỏi.** Thuật toán chọn khác MMR ở bao nhiêu nhiệm vụ có hơn một khía cạnh thật sự? **Khuyến nghị.** Major Revision.

## R2 · NLP và mô hình ngôn ngữ

**Điểm mạnh.** Ba cấp độ căn cứ được tách rõ. Có lỗi khóa mà phép tính gốc vẫn đúng và lỗi trích đúng nhưng gán sai sự kiện.

**Vấn đề chính.** Mười lăm cặp tác vụ cùng cấu hình cung cấp bằng chứng về dao động đầu ra. Phép thử V0–V5 trên 48 câu đã chạy thật cục bộ và cho thấy tỷ lệ loại nhầm lớn. Cần kiểm tra liệu hiện tượng có lặp lại với trình giải khác và nhãn tham chiếu của giảng viên. Quy trình mới gồm chấm ghép 96 vị trí và pilot mô hình cục bộ, chưa có lịch chạy lặp mới qua GPT/Gemini.

**Vấn đề nhỏ.** Lưu phiên bản model, prompt và số lần retry trong đơn vị đo chi phí. **Câu hỏi.** Với cùng dữ kiện, V4 có phát hiện được câu sai mà V2 cho qua hay không? **Khuyến nghị.** Major Revision.

## R3 · Giáo dục và phương pháp nghiên cứu

**Điểm mạnh.** Phân biệt đáp án đúng, đáp án duy nhất và khả năng dùng ngay. Hai bản của cùng giáo trình được xác định là cùng họ tài liệu.

**Vấn đề chính.** Có phiếu hỗ trợ AI cho 430/430 ID, trong đó 7 ID chưa kết luận được khóa. Chấm ghép 96 vị trí cải thiện được khả năng so sánh điều kiện. Các tập nhãn vẫn chưa có hiệu chỉnh qua giảng viên độc lập. Độ khó được nhận định theo nội dung, chưa có dữ liệu người làm bài.

**Vấn đề nhỏ.** Bổ sung quy trình xử lý bất đồng và điều kiện sử dụng học liệu. **Câu hỏi.** Giảng viên thuộc các ngành có đồng thuận ở tiêu chí nhiễu và Bloom không? **Khuyến nghị.** Major Revision.
