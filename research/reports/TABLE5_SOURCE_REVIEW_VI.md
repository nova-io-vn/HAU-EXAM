# Đối chiếu Bảng 5 và nguồn học liệu

## Dữ kiện về phép nối tự nhiên

Phiếu tổng hợp xếp D22 vào nhóm đủ căn cứ theo hai trong ba phiếu. Dữ kiện này phát biểu rằng phép nối tự nhiên có thể sinh bộ giả ngay cả khi cả hai quan hệ thành phần đạt BCNF. Giáo trình Cơ sở dữ liệu xác nhận việc sinh bộ giả và trạng thái BCNF của `NV_ĐĐ` trong ví dụ. Phần mô tả ví dụ chưa xác nhận `NV_DA1` đạt BCNF. Vì vậy phân tích truy hồi xếp dữ kiện này vào nhóm được hỗ trợ một phần và giữ nguyên nhãn trong phiếu gốc. [Giáo trình Cơ sở dữ liệu, trang PDF 109–110](https://hcmuaf.edu.vn/giangvien/data/trandacphihung/GiaoTrinhCSDL.pdf#page=109)

Trong 23 dữ kiện tham chiếu, 18 đủ căn cứ, 4 được hỗ trợ một phần và 1 chưa định vị được. Chương trình `research/scripts/check_confirmed_162.py` trong gói `research/reproducibility_162` trả kết quả đã hiệu chỉnh ở trường `retrieval_if_D22_partial`. Mẫu số Bảng 5 là 18. Các tử số của sáu bộ chọn giữ nguyên so với phép tính dùng 19 dữ kiện.

| Bộ chọn | Chỉ giới hạn hai đoạn | 128 token | 192 token | 256 token |
| --- | ---: | ---: | ---: | ---: |
| Cosine trên véc-tơ băm | 9/18 | 4/18 | 5/18 | 9/18 |
| BM25 | 13/18 | 7/18 | 8/18 | 12/18 |
| Theo khía cạnh | 10/18 | 6/18 | 9/18 | 10/18 |
| MMR | 14/18 | 7/18 | 8/18 | 13/18 |
| BGE-M3 | 9/18 | 6/18 | 7/18 | 9/18 |
| BM25 + BGE-M3 (RRF) | 12/18 | 7/18 | 8/18 | 12/18 |

## Phiếu giảng viên

Ba phiếu riêng bao phủ 279 câu thực nghiệm đã trả về và 430 mục ngân hàng. Giảng viên thứ tư tổng hợp theo quy tắc ghi trong bảng tổng hợp và nhóm tác giả xác nhận. Ba phiếu thống nhất về tập đáp án ở 241/279 câu và về tiêu chí dùng ngay ở 173/279 câu. Một câu hiển thị khóa ban đầu. Kết quả chính của thực nghiệm vẫn là 162/288 câu dùng ngay theo tiêu chí cuối cùng.

## Xác minh phiên bản và khả năng truy cập

| Tài liệu | Kiểm tra truy cập và bản đã dùng | SHA-256 |
| --- | --- | --- |
| [15] Lịch sử Đảng | Tải DOCX không đăng nhập, HTTP 200. Nội dung tệp trùng với bản dùng cho Tân Trào và Đồng Khởi. [Nguồn Google Docs](https://docs.google.com/document/d/1HCNvzdHVpwAbIV0CBTaBh2jXPLzxP97A/edit) | `3de5987850ae8e741d79b7c7950d2686a131f081b40806091b77f5392fbf44d9` |
| [23] Bùi Xuân Diệu, Bài giảng Giải tích II | Tải PDF không đăng nhập, HTTP 200. Đúng bản cập nhật 28/8/2017, 173 trang, bìa ghi lưu hành nội bộ. [Bản PDF đối chiếu](https://bktoanthu.com/wp-content/uploads/2025/12/GT2-1.pdf) | `a75d21509e7d5c930f49b44b7d14e471255504ee7b83826555ecc5e3cf9e271f` |

Truy cập đã được xác minh cho đúng hai bản dùng trong nghiên cứu. Chưa có giấy phép hoặc văn bản cho phép phân phối lại hai tệp. Bản thảo dẫn nguồn và ghi rõ giới hạn này.
