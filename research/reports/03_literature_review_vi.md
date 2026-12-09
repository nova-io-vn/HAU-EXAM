# Nghiên cứu liên quan và khoảng trống

| Công trình | Bằng chứng và liên hệ |
|---|---|
| [Lewis et al., 2020](https://arxiv.org/abs/2005.11401) | Công trình nền dùng thành phần truy hồi để bổ sung tri thức cho mô hình. HAU EXAM khảo sát điều kiện ngữ cảnh của biên soạn câu hỏi trên dữ liệu tiếng Việt. |
| [Robertson và Zaragoza, 2009](https://doi.org/10.1561/1500000019), [Carbonell và Goldstein, 1998](https://doi.org/10.1145/290941.291025) | BM25 là mốc từ vựng. MMR cân bằng liên quan toàn truy vấn với độ tương tự đoạn đã chọn. HAU EXAM dùng mức tăng bao phủ từng khía cạnh. Khi chỉ có một khía cạnh, hai tín hiệu gain và relevance phụ thuộc nhau. |
| [Guinet et al., ICML 2024](https://proceedings.mlr.press/v235/guinet24a.html) | Đề trắc nghiệm tổng hợp đo năng lực RAG trên bốn miền hỏi đáp. HAU EXAM đo khóa đúng, tính duy nhất và khả năng sử dụng của từng câu trong ngân hàng. |
| [Fu et al., EMNLP 2024](https://aclanthology.org/2024.emnlp-main.658/) | QGEval tách bảy chiều đánh giá, bao gồm khả năng trả lời và tính nhất quán. Khung này hỗ trợ tách nhãn cấu trúc, đúng khóa, chất lượng nhiễu và căn cứ. |
| [Benedetto et al., BEA 2025](https://aclanthology.org/2025.bea-1.5/) | Tổng quan đánh giá tự động phương án nhiễu. Nhiễu có thể hợp cú pháp nhưng quá dễ loại hoặc tương đương một lựa chọn đúng. |
| [Saad-Falcon et al., NAACL 2024](https://aclanthology.org/2024.naacl-long.20/) | ARES đo liên quan ngữ cảnh, bám căn cứ và liên quan đáp án. Phương pháp dùng một lượng nhãn con người để hiệu chỉnh đánh giá. Dữ liệu của HAU EXAM chưa có phần hiệu chỉnh này. |
| [Pezeshkpour và Hruschka, 2024](https://aclanthology.org/2024.findings-naacl.130/) | Đổi thứ tự phương án có thể làm thay đổi đáp án mô hình chọn. Cần phân biệt độ ổn định khi giải và vị trí khóa trong đầu ra sinh. |
| [ViRE, EACL Findings 2026](https://aclanthology.org/2026.findings-eacl.110/), [Chen et al., ACL Findings 2024](https://aclanthology.org/2024.findings-acl.137/) | ViRE đối chiếu từ vựng, dense, neural sparse và hybrid ở sáu miền tiếng Việt. BGE-M3 là ứng viên đa ngôn ngữ. Hiệu năng hỏi đáp không suy trực tiếp thành hiệu năng sinh câu hỏi từ giáo trình. |
| [UITeduQ, danh mục UIT](https://khcn.uit.edu.vn/cbkhcn/loaibai/baibao/3?order=Page&page=7&sort=desc) | Danh mục ghi công trình kết hợp LLM và RAG sinh trắc nghiệm tiếng Việt. Dùng thông tin thư mục để định vị công trình song song. Chưa dựa vào dữ liệu định lượng vì chưa xác minh toàn văn. |

Đã rà 19 mục nguồn của bản cũ. Các đầu mục công khai có thể đối chiếu từ trang xuất bản, ACL, PMLR, nhà cung cấp hoặc bản PDF đã có. DOI MMR và tổng quan Kurdi không trả toàn văn qua tuyến truy cập. Đường dẫn UEL chưa mở được qua công cụ web, vẫn có bản PDF cục bộ dùng để trích xuất. Hai tài liệu nội bộ và các bản giáo trình cần xác nhận quyền dùng trước khi phát hành dữ liệu.

Định vị đóng góp là bằng chứng thực nghiệm trên học liệu tiếng Việt, phép đối chiếu retriever trong cùng ngữ cảnh, và hệ phân loại các lỗi có hậu quả biên tập. Bằng chứng hiện có chưa xác nhận ưu thế thuật toán, độ trung thành ngữ nghĩa trên toàn tập, hoặc sự cải thiện về kết quả học tập.
