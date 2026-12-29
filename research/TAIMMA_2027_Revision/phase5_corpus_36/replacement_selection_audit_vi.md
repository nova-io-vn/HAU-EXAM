# Kiểm toán lựa chọn 3 học liệu thay thế

## Quyết định

Chọn ba nguồn PTIT sau để thay ba vị trí bị loại khỏi corpus ban đầu (nguồn 2, 7 và 19):

| ID nghiên cứu | Học liệu | Trang vật lý | Trang có văn bản trích xuất | Nhánh nguồn | Quyết định |
|---:|---|---:|---:|---|---|
| 37 | Thiết kế hệ thống VLSI (2014) | 170 | 170/170 | Thiết kế bán dẫn | Chọn |
| 38 | Quản trị nhân lực (2017) | 220 | 220/220 | Quản trị nhân lực | Chọn |
| 40 | Quản trị marketing (2017) | 306 | 306/306 | Marketing | Chọn |
| 39 (ứng viên) | Quản trị kinh doanh quốc tế (2016) | 41 | 41/41 | Kinh doanh quốc tế | Loại khỏi corpus thay thế |

Cả bốn PDF đều trích xuất được văn bản trên các trang vật lý. Lý do loại tài liệu Kinh doanh quốc tế không phải do PDF scan: mục lục của tài liệu dẫn tới các chương và nội dung ở các trang in vượt quá 100, trong khi tệp hiện có chỉ dài 41 trang và phần thân dừng ở Chương 2, trang in 35. Tệp này không đủ để đại diện cho toàn bộ giáo trình.

## Kiểm tra nguồn và liên kết production

Ba PDF được chọn đã có trong thư viện của C130124. Checksum SHA-256 trên production trùng với tệp local; không tải bản trùng lên. Hồ sơ nguồn chi tiết, checksum và ID tài liệu nằm trong `replacement_sources.json`.

| ID | SHA-256 | ID tài liệu production |
|---:|---|---|
| 37 | `6c17df3672ed29694c7d580516f6331ce0aa9b87524c60dd63ae62e0f2d02489` | `43842ede-1043-4fc8-b8fc-5bce998eda06` |
| 38 | `eceb970d425adfdafd11d6f0b8aa81684749844764be3dc7731f1029c7a4bd21` | `446f4f1c-48a4-4a01-9a16-9a54764ec6f7` |
| 40 | `d2b90e6385641d38580a817663db632d1b9e68d4376cd9be79a0fac37053127a` | `66f5f339-25b8-4a3a-b8d9-9cdd8b671cc7` |

## Tác vụ nghiên cứu đã dựng

Các môn và phạm vi câu hỏi được tạo bằng luồng Subject–Chapter–Topic hiện có, giao cho C130124. Mỗi tác vụ dùng một chủ đề có vị trí trang kiểm tra được trong PDF:

| Nguồn | Môn | Chương | Chủ đề | Trang PDF |
|---:|---|---|---|---:|
| 37 | RAG379-VLSI | Giới thiệu về hệ thống VLSI | Chu trình thiết kế VLSI | 14 |
| 38 | RAG379-QTNL | Hoạch định nguồn nhân lực | Quá trình kế hoạch hóa nguồn nhân lực | 50 |
| 40 | RAG379-MKT | Hoạch định chiến lược marketing và marketing hỗn hợp | Phương thức marketing phân biệt | 101 |

ID taxonomy và task record nằm trong `replacement_tasks_pending.json`. Các cấu trúc tài liệu có trạng thái `READY`; chúng chưa được xác nhận là outline hoàn chỉnh. Kiểm tra sơ bộ thấy cấu trúc tự trích xuất của VLSI có một số mục dạng câu văn, còn Quản trị nhân lực có tên chương chung chung. Vì vậy tác vụ nghiên cứu dùng chương/chủ đề được đối chiếu riêng với PDF, không coi toàn bộ outline tự sinh là nhãn chuẩn.

## Ma trận điều kiện cần hoàn tất

Tám điều kiện được ghi rõ như sau:

1. Không đưa ngữ cảnh truy hồi.
2. Toàn văn trích xuất.
3. Cosine trên véc-tơ băm.
4. BM25 với tách từ tiếng Việt.
5. Truy hồi theo độ bao phủ khía cạnh.
6. Prompt yêu cầu trích dẫn bằng chứng — dùng cùng ngữ cảnh truy hồi theo khía cạnh, nhưng thêm yêu cầu trích một câu nguồn trong lời giải. Đây là điều kiện prompt/căn cứ, không phải một thuật toán truy hồi độc lập.
7. Truy hồi dense BGE-M3.
8. Hybrid reciprocal-rank fusion, hằng số RRF = 60.

Runner GPT đang chạy được khởi tạo với bảy điều kiện, chưa có ba nguồn thay thế và chưa có điều kiện thứ sáu ở trên. Không sửa `next_tasks.json` trong khi runner hoạt động. Sau khi block đang chạy kết thúc, phải hợp nhất kết quả, bổ sung các ô còn thiếu và chạy điều kiện bằng chứng theo một lịch riêng.

Thiết kế hoàn chỉnh dự kiến là 36 tác vụ × 8 điều kiện × 2 mô hình × 3 lần lặp = 1.728 ô sinh, tương đương tối đa 5.184 câu được yêu cầu (3 câu/ô). Sau khi ma trận 33 tác vụ × 7 điều kiện hiện tại hoàn tất, phần mở rộng thiết kế là 126 ô cho ba nguồn mới và 216 ô cho điều kiện prompt bằng chứng trên 36 nguồn, tổng 342 ô/1.026 câu được yêu cầu. Đây là số lượng kế hoạch; câu trả về thực tế và các ô cần chạy lại phải lấy từ kết quả API đã đối soát.

## Trạng thái bằng chứng

- Ba nguồn thay thế: đã chọn, checksum xác minh, PDF production đã tồn tại.
- Môn/chương/chủ đề cho ba tác vụ: đã tạo và lưu ID.
- Tạo câu hỏi cho ba tác vụ: **chưa chạy**; không tính vào kết quả thực nghiệm.
- Context retrieval cho ba tác vụ: đã chuẩn bị 15 context cho năm phương pháp truy hồi; tất cả khớp SHA-256 nguồn và nằm trong giới hạn 256 token. Không gọi GPT/Gemini ở bước này.
- Số token context đã tạo: VLSI 150–248; Quản trị nhân lực 256; Quản trị marketing 256. Mỗi nguồn có hai passage được chọn (trừ cách biểu diễn rút gọn nếu chunk cuối ngắn hơn).
- Passage references: VLSI trang 12–14; Quản trị nhân lực trang 48–50; Quản trị marketing trang 101–102.
- Thẩm định bản quyền/cho phép phân phối học liệu: chưa có bằng chứng xác nhận.
- Kết quả GPT đang chạy: giữ nguyên; file cấu hình active không bị sửa.
