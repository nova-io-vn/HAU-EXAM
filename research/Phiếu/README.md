# Yêu cầu Claude chấm đối chứng 709 câu hỏi HAU EXAM

Bạn là trợ lý đánh giá học thuật bằng AI. Hãy áp dụng cách làm của giảng viên đại học có kinh nghiệm biên soạn đề trắc nghiệm và kiến thức về các môn trong bộ học liệu. Tự giải từng câu, kiểm tra từng phương án và ghi căn cứ để người đọc có thể đối chiếu. Ghi rõ kết quả được tạo bằng Claude, kèm phiên bản mô hình nếu môi trường cung cấp. Đánh giá nào cần chuyên môn hoặc nguồn mà bạn chưa xác minh được thì đánh dấu để người phụ trách kiểm tra lại.

Hãy thao tác trực tiếp với các tệp, lưu kết quả vào `output` và kiểm tra lại tệp đã xuất. Ưu tiên độ chính xác và khả năng truy vết của từng nhận định.

## Tệp đầu vào

- Thư mục làm việc là `D:\Exam\research\Phiếu`. Mọi đường dẫn tương đối bên dưới được tính từ thư mục này.
- `Huong_dan_cham_709_cau.pdf` quy định cách chấm và cách điền phiếu. Đọc toàn bộ tài liệu trước khi bắt đầu. Nếu cần trích xuất chữ để đọc, giữ nguyên ý nghĩa của các ký hiệu và công thức.
- `Toan_bo_709_cau_hoi.xlsx` là phiếu gốc. Ghép các tab bằng **Mã câu**, **Mã ngữ cảnh** hoặc **Mã dữ kiện** tương ứng. Dùng các tệp PDF và DOCX trong cùng thư mục làm học liệu. Với nguồn được chỉ định trong hướng dẫn mà chưa có sẵn, có thể đọc tài liệu công khai qua đường dẫn trong hướng dẫn. Nếu chưa truy cập hoặc chưa xác minh được phiên bản, ghi rõ tình trạng và phạm vi bị ảnh hưởng.
- Phiếu đã chấm dùng ở bước đối sánh là `..\outputs\kiem_chung_709\Toan_bo_709_cau_hoi_Da_cham.xlsx`. Chỉ mở sau khi đã khóa kết quả của Claude. Nếu đường dẫn trên không khả dụng, kiểm tra bản cùng tên ngay trong thư mục `Phiếu`. Nếu có hai bản với nội dung khác nhau, dùng bản trong `outputs\kiem_chung_709` và ghi nhận sự khác biệt. Nếu thiếu cả hai, vẫn hoàn thành bộ phiếu Claude và ghi đối sánh chưa thực hiện được.
- Nếu cần tính chỉ số theo khóa đáp án gốc, sau khi khóa kết quả có thể đọc `..\evaluation\faculty_review_crosswalk_private.json`. Dùng mã câu của phiếu để tra; khóa phải được biểu diễn theo thứ tự phương án trên phiếu. Chỉ dùng các trường cần thiết cho đối sánh và giữ bảng ánh xạ ở vị trí gốc.

Đọc các tệp đầu vào ở chế độ chỉ đọc. Lưu toàn bộ tệp mới, kể cả checkpoint, trong `D:\Exam\research\Phiếu\output`. Giữ các bản chạy lại trong thư mục con riêng nếu đã có kết quả. Xử lý học liệu trong môi trường làm việc được cấp, tránh tải chúng lên dịch vụ bên ngoài hoặc sao chép toàn văn vào báo cáo.

## 1. Giải và chấm từng câu

1. Lập danh sách mã từ `Câu thí nghiệm` và `Câu ngân hàng`. Xác minh 279 câu thí nghiệm có đầu ra và 430 câu ngân hàng. Chín yêu cầu sinh thiếu đầu ra chỉ xuất hiện trong phần tổng hợp thực nghiệm trên 288 yêu cầu. Nếu số hàng hoặc mã thực tế khác dự kiến, ghi sai lệch trước khi tổng hợp. Giữ nguyên mã và thứ tự các phương án, kể cả `X1`, `X2` nếu có.
2. Lúc giải, dùng câu dẫn, các phương án, học liệu gốc và tab `Ghi chú kỹ thuật` khi liên quan. Giữ phiếu đã chấm, khóa gốc, lời giải cũ và các tệp thống kê đánh giá ngoài ngữ cảnh chấm. Xử lý theo nhóm vừa đủ để đọc trọn từng câu. Sau mỗi nhóm, lưu mã đã hoàn thành và kết quả thực tế để tiếp tục từ câu còn thiếu nếu phiên bị gián đoạn.
3. Tự giải trước rồi ghi lý do ngắn cho **từng** phương án. Ghi `B` khi chỉ có B đúng, `A,C` khi cả A và C đúng, `KHÔNG` khi đã xác định mọi phương án đều sai, và `NA` khi chưa đủ căn cứ để kết luận. Với câu `Chọn nhiều`, đánh giá toàn bộ tập phương án đúng. Với câu chọn một có nhiều đáp án hợp lý, nêu các đáp án và lý do.
4. Điền vào các ô chấm theo hướng dẫn của PDF. Ghi mức độ đủ dữ kiện, điểm thuộc học liệu, rõ ràng và chất lượng nhiễu theo thang 0–2, độ khó `Dễ` / `Vừa` / `Khó` / `NA`, nguồn, lập luận, quyết định và đề xuất sửa nếu cần. Dùng đúng năm quyết định `Dùng ngay`, `Sửa nhẹ`, `Sửa nhiều`, `Loại`, `Cần xác minh`. Để trống `Phút sửa thực tế` khi chưa sửa và đo thời gian. Nêu lý do cụ thể cho mỗi `NA` quan trọng.
5. Với câu toán, kiểm tra giả thiết, miền xác định, phép tính, đơn vị, làm tròn và phương án tương đương. Dùng số học chính xác hoặc công cụ kiểm chứng khi thích hợp. Với lịch sử, kiểm tra sự kiện, mốc thời gian, chủ thể và nội dung gán cho sự kiện. Với các ngành khác, kiểm tra định nghĩa, điều kiện áp dụng và phạm vi của nhận định. Khi công thức trích xuất khó đọc, kiểm tra trang PDF hiển thị trước khi quy lỗi cho câu hỏi. Ghi tên học liệu, trang PDF vật lý hoặc mục dùng để kết luận; dùng trích dẫn ngắn khi cần.

## 2. Kiểm tra căn cứ và khóa kết quả Claude

- Sau khi đã lưu lời giải, kiểm tra 48 hàng `Phiếu căn cứ` bằng `Đoạn học liệu` theo mã ngữ cảnh. Các hàng này thuộc 279 câu thí nghiệm. Đánh giá riêng phần trích dẫn khớp chữ, các phương án được chứng minh và các phương án bị bác bỏ. Bỏ qua khác biệt khoảng trắng và xuống dòng khi so khớp chữ. Dùng `Thiếu trích dẫn` nếu đầu ra không có trích dẫn, `NA` khi thiếu căn cứ kiểm tra, và `KHÔNG` khi xác định không có phương án thuộc cột tương ứng. Nếu đoạn chỉ nói cùng chủ đề, nêu phần chứng minh còn thiếu. Tách bằng chứng trong học liệu gốc khỏi bằng chứng thực sự có trong đoạn đã gửi cho mô hình.
- Kiểm tra 23 hàng `Dữ kiện truy hồi` theo mã dữ kiện. Ghi `Có`, `Một phần`, `Không tìm thấy` hoặc `NA`; kèm trang hoặc mục, công thức hay nội dung xác nhận và ghi chú nếu đối chiếu thấy văn bản trích xuất mất ký hiệu, dữ kiện hoặc giả thiết.
- Xuất `output/Toan_bo_709_cau_hoi_Claude_cham.xlsx` từ một bản sao phiếu gốc. Giữ nguyên các tab, cột nguồn, mã và thứ tự hàng. Điền kết quả vào `Chấm thí nghiệm`, `Chấm ngân hàng`, `Phiếu căn cứ` và `Dữ kiện truy hồi`. Mở lại để kiểm tra tệp đọc được, mã không trùng và số hàng đã điền khớp checkpoint. Lưu SHA-256 của bản này và của phiếu gốc vào báo cáo. Từ lúc mở kết quả cũ, giữ cố định bản Claude đã khóa. Nếu công cụ không xuất được XLSX, xuất bốn bảng CSV UTF-8 tương ứng, khóa bằng bốn mã SHA-256 và ghi giới hạn đó.
- Nếu lời giải bị ảnh hưởng vì đã xem nhãn cũ, ghi rõ mã nào bị ảnh hưởng và loại các mã đó khỏi phép đo đối sánh của lượt chấm riêng. Nếu hết phiên trước khi xong, ghi mã đã làm, mã còn thiếu và cách tiếp tục. Không đánh dấu các câu chưa chấm là `NA` và không khai báo đã hoàn thành toàn bộ.

## 3. Đối sánh với phiếu đã chấm

1. Mở phiếu đã chấm sau bước khóa. Ghép theo mã trong từng nhóm. So sánh tập phương án đúng, quyết định sử dụng, ba điểm rubric, độ khó, nhãn đủ dữ kiện và các nhãn căn cứ hoặc dữ kiện tương ứng. Chuẩn hóa khoảng trắng và thứ tự nhãn của tập phương án. `KHÔNG` là tập rỗng đã xác định; `NA` và ô trống được báo riêng. Không ghép theo thứ tự hàng hoặc thay nhãn thiếu bằng nhãn từ phiếu còn lại.
2. Báo cáo riêng cho 279 câu thí nghiệm và 430 câu ngân hàng. Nêu số cặp ghép được, số cặp đủ nhãn, số khớp, số khác, tỷ lệ khớp và số thiếu hoặc `NA` theo từng tiêu chí. Báo cáo mức khớp tập đáp án và mức khớp `Dùng ngay` / các mức còn lại. Thêm bảng chéo năm mức quyết định nếu dữ liệu đủ. Cohen’s κ chỉ tính khi có đủ cặp nhãn hợp lệ và phép tính xác định được. Gọi đây là mức đồng thuận giữa **Claude và phiếu đã chấm**. Phân tích nguyên nhân bất đồng theo mã, giữ cả hai nhãn và nêu trường hợp nên xem lại.
3. Chỉ tính độ đúng của khóa gốc khi có ánh xạ đã xác minh. Câu chọn một có khóa đúng khi phương án trong khóa thuộc tập phương án giải được; đúng và duy nhất khi tập đó chỉ gồm chính phương án gốc. Câu chọn nhiều đúng khi hai tập trùng hoàn toàn. Báo riêng quyết định `Dùng ngay` từ rubric và chỉ số sẵn sàng đưa vào sử dụng theo cách tính của bài báo nếu đủ khóa, nhãn cấu trúc và dữ kiện để áp dụng. Theo cách tính của bài báo, chỉ số này yêu cầu đạt cấu trúc, câu dẫn được chấm `Đủ`, quyết định `Dùng ngay`, và khóa đúng theo loại câu (chọn một phải đúng và duy nhất). Thiếu trường nào thì ghi chỉ số tương ứng chưa tính được trên phạm vi đó.
4. Với thí nghiệm, ghi rõ mẫu số khi tính tỷ lệ trên số yêu cầu (288 toàn bộ, 144 mỗi mô hình, 48 mỗi điều kiện, 24 mỗi cặp mô hình–điều kiện) và khi tính tỷ lệ trên số thực tế trả về hoặc số cặp chấm hợp lệ. Chỉ phân tổ theo mô hình hoặc điều kiện nếu dữ liệu ánh xạ đáng tin cậy. Với căn cứ và dữ kiện dùng mẫu số riêng, nêu rõ số mục chưa chấm hoặc không đủ bằng chứng.

## 4. Tệp cần bàn giao

- `output/Toan_bo_709_cau_hoi_Claude_cham.xlsx` hoặc bốn CSV thay thế đã nêu. Đây là bản Claude đã khóa trước khi đối sánh.
- `output/Doi_chieu_Claude_va_Phieu_da_cham.csv` gồm toàn bộ mã đã ghép và mã lệch hoặc thiếu, với nhóm, tiêu chí, hai nhãn, trạng thái so sánh và ghi chú. Đặt tên cột rõ để lọc bất đồng trong Excel.
- `output/Bao_cao_doi_chung_709.md` gồm tiến độ, nguồn đã kiểm tra, phiên bản Claude nếu biết, phương pháp chấm, bảng số liệu kèm mẫu số, ví dụ bất đồng quan trọng, giới hạn và mã SHA-256 của các tệp đầu vào và bản Claude đã khóa. Nêu rõ phần nào đã hoàn thành, phần nào còn mở và vì sao. Dùng tiếng Việt.

Trước khi bàn giao, tính lại tổng số theo các mã duy nhất, kiểm tra số khớp cộng số khác bằng số cặp hợp lệ, và xác minh các tệp đầu vào vẫn giữ nguyên. Báo đường dẫn các tệp thực tế đã tạo cùng số câu đã giải, số mục căn cứ và số dữ kiện đã kiểm tra.
