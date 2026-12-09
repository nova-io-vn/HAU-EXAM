# Gói tái lập nội bộ · Phiếu tổng hợp 162/288

Mục tiêu là tính lại kết quả từ các đầu ra đã lưu và phiếu do tác giả xác nhận. Gói có văn bản trích từ học liệu, đáp án và ghi chú chấm. Chỉ dùng trong phạm vi nhóm được cấp quyền. Giữ nguyên nội dung được phép công bố tách khỏi các bản ghi này.

## Tính lại số liệu

Từ thư mục chứa README, dùng Python 3.12. Môi trường đã có openpyxl 3.1.5 và et_xmlfile 2.0.0 có thể chạy trực tiếp. Nếu thiếu, dùng tệp requirements.txt để dựng môi trường Python riêng.

    python -X utf8 -m pip install -r requirements.txt
    python -X utf8 research/scripts/check_confirmed_162.py

Lệnh thứ hai chạy ngoại tuyến, đọc các bản sao trong gói và in JSON. Có thể bỏ lệnh thứ nhất nếu dependencies đã sẵn. Kết quả tham chiếu ở [results_confirmed_162.json](results_confirmed_162.json). Đây là tái lập phép phân tích trên đầu ra hiện có, không gọi lại 96 lượt API. Các client sinh câu lưu trong gói chỉ dùng để truy vết phép chuẩn bị và gửi prompt.

[Manifest](manifest.json) lưu tên, nguồn gốc, kích thước byte và SHA-256 của các tệp đầu vào và kết quả. Kiểm tra từ thư mục này bằng Python:

    python -X utf8 -c "import hashlib,json,pathlib; d=json.loads(pathlib.Path('manifest.json').read_text(encoding='utf-8')); a=[x['path'] for x in d['files'] if hashlib.sha256(pathlib.Path(x['path']).read_bytes()).hexdigest()!=x['sha256']]; print('SHA-256: OK' if not a else a); raise SystemExit(bool(a))"

## Nội dung và cách sử dụng

| Vị trí | Nội dung |
|---|---|
| [generation_config.json](generation_config.json) | Tham số API, mô hình, truy hồi, câu lệnh prompt gốc, phần thêm cho nhiệm vụ toán và yêu cầu trích dẫn. Prompt được dựng lại từ client lưu và tệp ngữ cảnh. |
| [archived_contexts](archived_contexts/) | Hai bản ngữ cảnh chuẩn bị cho 48 tổ hợp, theo đúng SHA-256 trong metadata lịch sử. Kèm bản đặc tả nhiệm vụ PDF. |
| [docx/Bao](docx/Bao/) | Hai JSON lưu 96 lượt gọi, các ứng viên đã phân tích, trace, usage và mã client. Hai lượt HTTP 503 thiếu usage. |
| [research/Kết quả](<research/Kết quả>) | Ba phiếu nguồn và phiếu tổng hợp xác nhận, đều là bản sao nguyên byte. Chỉ phiếu tổng hợp cấp nhãn cuối. |
| [research/evaluation](research/evaluation/) | Ánh xạ hạn chế truy cập từ mã phiếu sang mã thực nghiệm và khóa đáp án. |
| [research/tables](research/tables/) | Kết quả truy hồi lưu theo truy vấn/đoạn, cờ sàng lọc lịch sử và số liệu usage làm đầu vào đối chiếu. Nhãn lịch sử nằm trong các bảng này không cấp kết luận chất lượng cho bản mới. |
| [research/scripts](research/scripts/) | Entry point ngoại tuyến và các mô-đun đọc, Bootstrap, sign-flip, phân tích chi phí cũng như mã của các thí nghiệm truy hồi trước đó. Chỉ chạy entry point nêu ở trên để tạo kết quả 162/288. |

Giá API trong script dùng để ước tính từ log. Các log không chứa toàn bộ response HTTP gốc, chứng từ thanh toán hoặc phân tách giữa giá trị cached bằng 0 và trường usage bị thiếu. Mã phiên bản BGE-M3 đã lưu, gói có kết quả truy hồi đã ghi và mã đối chiếu. Chạy lại bộ mã hóa dense từ đầu cần lấy trọng số đúng snapshot và môi trường tương ứng. Phân tích số liệu trên gói hiện tại không cần tải mô hình. Các bản PDF/DOCX toàn văn nằm trong kho dự án. Chỉ các đoạn đầu vào cần để kiểm tra lại dấu vết truy hồi được sao chép vào gói nội bộ này.
