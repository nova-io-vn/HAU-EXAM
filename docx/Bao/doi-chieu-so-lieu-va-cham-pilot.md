# Đối chiếu số liệu và chấm sơ bộ pilot RAG

## Số liệu đối chiếu với bản 18 trang

| Nội dung | Kết quả kiểm tra |
|---|---|
| Bảng 5 và mục 8.1 | 16/16 kiểm thử phần mềm chạy lại đạt. Chuẩn bị ngữ cảnh 5, truy xuất độ bao phủ 4, kiểm tra bằng chứng 5, kiểm tra lại đáp án 2. |
| Mục 4.1 | Mặc định kích thước đoạn 500, chồng lấp 80 và Top-k 3. Đơn vị phân tách theo khoảng trắng. Nên bổ sung giới hạn chồng lấp tối đa 500 ở API, ngoài điều kiện nhỏ hơn kích thước đoạn. |
| Mục 5.2 | Chế độ kiểm tra lại có ba lượt kiểm tra mỗi câu. Một lần sinh thành công với ba câu có 10 lượt gọi danh nghĩa nếu không thử lại. Pilot chỉ yêu cầu một câu mỗi tác vụ. |
| Mục 6.4 và 8.2 | Bản 18 trang nêu phương pháp tính chi phí và chưa có tiền thực trả. Pilot này chưa ghi lượng sử dụng từ nhà cung cấp để tính chi phí. |
| Dữ liệu bổ sung | Một tài liệu lịch sử tiếng Việt, một nhiệm vụ, bảy chế độ cho mỗi mô hình. Sau sửa adapter, 14/14 tác vụ hoàn tất và trả mỗi tác vụ một câu. |

## Lượt trước và sau khi sửa

Lượt đầu, GPT-4.1 mini kết nối thành công nhưng 7/7 tác vụ bị từ chối bởi bộ kiểm tra cấu trúc. Gemini 2.5 Flash không qua kiểm tra kết nối và chưa tạo tác vụ nào. Lượt sau dùng GPT-4.1 mini với hợp đồng đầu ra JSON và Gemini 3.1 Flash-Lite. Hai lượt được lưu riêng để không gộp lỗi cấu hình ban đầu vào so sánh phương pháp.

Thời gian chờ ở máy gọi, tính trên bảy tác vụ mỗi mô hình, có trung vị 21,376 giây đối với Gemini và 4,669 giây đối với GPT. Đây là quan sát một lần chạy, có tính thời gian xếp hàng và chu kỳ hỏi trạng thái.

## Chấm sơ bộ bốn câu ở hai chế độ có kiểm tra bằng chứng

Mỗi tiêu chí nhận 0 điểm nếu có lỗi lớn, 1 điểm nếu cần chỉnh và 2 điểm nếu đạt ở lượt rà soát. Tôi đã đọc câu hỏi, các phương án, đáp án, đoạn trích và đoạn Hội nghị toàn quốc ở Tân Trào trong học liệu gốc. Tôi biết mô hình và chế độ khi chấm. Điểm dưới đây là nhận xét sơ bộ, chưa phải kết quả đánh giá mù của chuyên gia.

| Mô hình và chế độ | Căn cứ | Đáp án duy nhất | Phương án nhiễu | Bám chủ đề | Diễn đạt | Tổng |
|---|---:|---:|---:|---:|---:|---:|
| Gemini 3.1 Flash-Lite, Evidence | 2 | 2 | 1 | 2 | 2 | **9/10** |
| Gemini 3.1 Flash-Lite, Audited | 2 | 1 | 1 | 2 | 2 | **8/10** |
| GPT-4.1 mini, Evidence | 2 | 2 | 1 | 2 | 1 | **8/10** |
| GPT-4.1 mini, Audited | 2 | 2 | 2 | 2 | 1 | **9/10** |

- **Gemini Evidence** có trích dẫn khớp nội dung phát động tổng khởi nghĩa trước khi quân Đồng minh vào Đông Dương. Một số phương án nhiễu có thể loại nhanh.
- **Gemini Audited** có đáp án bám nguồn. Phương án “Chính quyền Trần Trọng Kim” gần về bối cảnh, nên câu hỏi cần nói rõ đang hỏi đối tượng được nêu trực tiếp trong học liệu. Phương án “Phát xít Đức” quá dễ loại.
- **GPT Evidence** có đáp án bám nguồn. Cụm “quan trọng nhất” đưa vào một mức độ đánh giá chủ quan. Các phương án nhiễu còn dễ phân biệt theo bối cảnh.
- **GPT Audited** có bằng chứng bám đáp án và phương án nhiễu gắn với các chủ trương thực tế ở những thời điểm khác. Cần thay “quan trọng nhất” bằng câu hỏi về quyết định nêu trong tài liệu.

Cả hai câu Audited giữ nguyên nội dung đáp án sau khi đảo thứ tự và trả lời đúng cả khi không có đoạn trích. Đây là kết quả của hai mẫu kiểm tra, chưa đủ để kết luận về độ ổn định chung.

[Dữ liệu pilot gồm mã tác vụ, tham số, dấu vết và câu trả về](ket-qua-pilot-rag.json) · [Học liệu đã dùng](../../demo/Lịch%20sử%20đảng.docx)
