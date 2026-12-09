# Phase 1. Tập dữ liệu và trích xuất học liệu

## Tập dữ liệu đã lập chỉ mục

Đã bổ sung snapshot ngân hàng 430 ID. Đối chiếu đa tập xác nhận đúng 403 đầu ra AI, gồm 340 C, 60 từ tác vụ chạy lặp đã ghi và 3 từ tài liệu ngoài phạm vi. Còn 27 mục thủ công. Trạng thái D cho snapshot này là **0 đầu ra AI bổ sung đủ phạm vi 10 học liệu**. Bảng dưới đây ghi trạng thái lịch sử tại thời điểm lập chỉ mục ban đầu. [Kết quả kiểm kê 430 ID](01_production_bank_census_430_vi.md)

| Tập | Đơn vị | Số yêu cầu | Đầu ra giữ lại | Phạm vi và quan hệ |
|---|---|---:|---:|---|
| A | 96 lượt đối chứng API | 288 | 279 | Tám nhiệm vụ, sáu điều kiện, hai mô hình. |
| B | 32 tác vụ HAU EXAM | 164 | 152 | Toàn bộ 152 đầu ra khớp với C theo mã tác vụ, thứ tự, câu dẫn và khóa đáp án. |
| C | 83 tác vụ HAU EXAM | 368 | 340 | 10 tệp. Trong đó có 152 đầu ra B và 188 đầu ra còn lại ngoài B. |
| D | Câu mới chưa tham gia nghiên cứu | Chưa xác minh | Chưa xác minh | Chưa có ID hoặc mã tác vụ để phân biệt đầu ra mới với bản sửa và câu thuộc các hoạt động khác trong ngân hàng. |

Đã kiểm tra SHA-256 từng tệp đầu vào và 10 học liệu. Chỉ mục có 619 dòng quan sát gồm A và C. Mã B được ghi trên cùng dòng C tương ứng. Không có câu dẫn chuẩn hóa khớp chính xác giữa A và C. Chỉ số này chưa đo mức trùng ý.

## Kiểm tra trích xuất

[Bảng học liệu](../data/document_inventory.csv) ghi tác giả, năm nếu xác định được, nhóm tài liệu, trang PDF vật lý, dấu hiệu chương, ký tự, đơn vị khoảng trắng, số đoạn ước tính và số câu trả về. Bốn lưu ý khi sử dụng:

- S01 và S02 là hai phiên bản của bài giảng Giải tích II. Giữ chung nguồn họ tài liệu khi chia dữ liệu phát triển và đánh giá. S06 và S10 cùng đề tài Lịch sử Đảng, nguồn gốc của DOCX còn thiếu. Khi chia thực nghiệm cần rà soát giao nhau ở cấp đoạn.
- S09 có 253 trang và cả 253 trang thiếu văn bản có thể trích bằng PyMuPDF. Lượt nghiên cứu trước đưa các trích đoạn OCR vào HAU EXAM. Tỷ lệ nhận dạng và độ chính xác công thức OCR chưa được đo. Cột số ký tự có thể gồm dấu phân trang. Số đơn vị khoảng trắng bằng 0.
- S10 có 3.831 đơn vị khoảng trắng và một bảng OOXML. Số trang DOCX phụ thuộc công cụ dàn trang nên để trống. Số chương dò theo mẫu văn bản, số ký tự và số đoạn trên toàn tệp là chỉ số kiểm kê. Dấu vết từng tác vụ mới là căn cứ cho số đoạn thực tế được đưa vào mô hình.
- Công thức PDF có thể mất thứ tự, cận hoặc ký hiệu trong khi số ký tự lỗi Unicode vẫn bằng 0. Cột số ký hiệu toán chỉ phản ánh văn bản trích xuất. Chưa xây dựng mẫu công thức đối sánh PDF với đầu ra PDFBox/OCR. Cột số token nhà cung cấp và số bảng PDF để trống cho tới khi đo bằng phương pháp xác định. Quyền phổ biến toàn văn chưa xác minh.

## Bàn giao và điểm còn mở

- [Chỉ mục câu hỏi](../data/question_inventory.csv), [manifest](../data/dataset_manifest.json), [lịch sử phiên bản](../data/dataset_version_history.json).
- [Đối chiếu nội dung với ngân hàng](../data/production_bank_read_reconciliation.json) lưu kết quả trong phạm vi hai vai trò. Một dấu vết nội dung có thể khớp nhiều bản ghi. Chưa đủ khóa liên kết để xác định bản nhập từ từng tác vụ.
- Cần ghi nhận ID của câu mới và kiểm tra thời điểm tạo, lịch sử chỉnh sửa cùng mã tác vụ trước khi xuất phiên bản D.
