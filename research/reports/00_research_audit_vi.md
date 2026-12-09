# Phase 0. Rà soát nghiên cứu HAU EXAM

Kiểm toán ngày 01/12/2026. Mã nguồn tại commit `0e06b594514b68288634563e471fc517d4fb0e3c`. Đây là commit được đọc tại máy làm việc. Nhật ký thí nghiệm cũ chưa gắn đầy đủ từng lượt với commit hay image triển khai. Cây làm việc có các thay đổi và tệp chưa theo dõi từ trước. Các tài liệu nghiên cứu trong `docs/Bao`, `docx/Bao` và `demo` được định danh bằng SHA-256 tại [manifest](../data/dataset_manifest.json).

## Kiểm tra số liệu và phạm vi

| Hạng mục | Trạng thái | Kết quả đối chiếu và giới hạn |
|---|---|---|
| Học liệu triển khai | VERIFIED | 10 tệp, gồm 9 PDF và 1 DOCX. Băm lại từng tệp khớp nhật ký tổng hợp. Hai bản Giải tích II của cùng tác giả phải được xem là một họ học liệu khi phân chia độc lập. Tệp kỹ thuật thi công dùng các trang OCR đã chọn trong lượt nghiên cứu. |
| A, thí nghiệm đối chứng | VERIFIED | 96 tổ hợp duy nhất gồm 8 nhiệm vụ × 6 điều kiện × 2 mô hình. 288 yêu cầu, 279 đầu ra, 275 đạt kiểm tra cấu trúc của script. Tệp minh chứng 96 lượt khớp hai nhật ký trực tiếp. Cần mô tả đây là một lượt mỗi tổ hợp và giữ lỗi API trong mẫu số. |
| B, triển khai gốc | VERIFIED | 32 tác vụ, yêu cầu 164 câu, trả 152. Mỗi đầu ra của B được đối chiếu bằng mã tác vụ, thứ tự, câu dẫn và khóa với C. B là tập con của C. |
| C, triển khai mở rộng | VERIFIED | 83 tác vụ, yêu cầu 368 câu, trả 340 đầu ra, 339 đạt kiểm tra cấu trúc theo quy tắc của bộ tổng hợp. Có 30 đầu ra thuộc 14 nhóm trùng câu dẫn chuẩn hóa trong cùng học liệu. Chỉ số này không phát hiện diễn đạt lại. |
| A giao C | PARTIALLY_VERIFIED | Không có câu dẫn khớp chính xác sau chuẩn hóa giữa hai tập. Phép đối chiếu chỉ đo trùng ký tự, chưa đánh giá tương đương ngữ nghĩa hoặc sự phụ thuộc do dùng cùng nguồn. |
| Số câu trong ngân hàng thật | PARTIALLY_VERIFIED | Đọc API ngân hàng production lúc 16:36:59 UTC. Hai vai trò cho cùng 403 mục AI theo phạm vi được phép. Khớp 188 dòng C với 191 ID ngân hàng theo câu dẫn, bốn phương án và khóa. API công khai của ứng dụng không trả khóa truy vết tác vụ; những dòng không khớp có thể đã chỉnh, chưa nhập, bị giới hạn truy cập hoặc thuộc trạng thái khác. Đây chưa phải số đếm PostgreSQL toàn hệ thống. Docker local không truy cập được. |
| D, câu bổ sung | UNVERIFIED | Chưa có Question ID hoặc định danh có thể xác nhận câu báo mới. Chênh lệch tập ngân hàng và C có thể gồm câu từ các thử nghiệm khác hoặc bản đã chỉnh. Không thể xác định D chỉ từ chênh lệch đó. |
| Số câu đã rà soát | PARTIALLY_VERIFIED | C có 40 phiếu có hỗ trợ AI và 300 đầu ra chưa có phiếu trong snapshot C. Nhật ký 69 phiếu ở các thực nghiệm khác có 26 câu dẫn khớp A sau chuẩn hóa. Bài có số 22 câu toán được rà soát thăm dò. Cần ánh xạ lại từng phiếu qua cấu hình, đầu ra và khóa trước khi tính số tất cả câu đã chấm. Chưa có bằng chứng chấm độc lập bởi giảng viên. |
| Đánh giá truy hồi có nhãn, MMR, dense, hybrid | MISSING | Rà soát nghiên cứu hiện có chưa tìm thấy kết quả sinh câu đối chứng tương ứng hoặc bộ căn cứ tham chiếu theo nhiệm vụ. Tệp 69 câu có bảng độ nhạy tham số và dấu vết chunking. Đây là bằng chứng sẵn có để kiểm toán tiếp, chưa thay thế ablation đủ các thành phần. |
| Tái lập kết quả lịch sử | PARTIALLY_VERIFIED | Đủ để tính lại sản lượng, cấu trúc, token và chi phí ước tính trên phản hồi có usage. Không thể tái hiện chính xác đầu ra lấy mẫu, prompt thực tế của mọi lượt hoặc vị trí trang ứng với từng đoạn triển khai. |

## Mã nguồn và kiến trúc

- Compose khai báo 8 Spring service gồm Eureka, Gateway, Auth, User, Question, Exam, AI và Notification. AI Worker thuộc AI Service. PostgreSQL của AI quản lý tác vụ, tài liệu và dấu vết. PostgreSQL của Question quản lý câu hỏi. `AiJobProcessor` xử lý tác vụ và phát kết quả. `AiGenerationConsumer` gọi `AiQuestionImportService` với sự kiện hoàn tất. Định danh nhập có dạng mã tác vụ và mã mục nguồn. Cấu trúc `QuestionResponse` trả ID ngân hàng nhưng không trả định danh nguồn tác vụ này.
- `DocumentExtractorStrategies` dùng PDFBox 3.0.5 đọc lớp văn bản PDF và báo yêu cầu OCR khi văn bản rỗng. DOCX dùng Apache POI 5.4.1 đọc đoạn và bảng. TXT giải mã UTF-8. Cần phân biệt PDF có lớp văn bản với đoạn OCR được chuẩn bị riêng, đồng thời đối chiếu trực quan công thức, cận và bảng trước khi quy lỗi cho truy hồi.
- `GenerationContextService` mặc định 500 đơn vị tách theo khoảng trắng, chồng lấp 80, top-k 3. Giới hạn trực tiếp trong service là 100–2.000, chồng lấp nhỏ hơn kích thước đoạn, top-k 1–20. Đối chứng A dùng 100/15, tối đa 2 đoạn. B dùng 350/60 và top-k theo tác vụ. Tập C có nhiều cấu hình. Dấu vết lưu chỉ số đoạn từ 0 và số ký tự. Nhãn ngữ cảnh gửi đi tăng chỉ số thêm 1. Không có ánh xạ trực tiếp sang trang PDF.
- `CoverageRetriever` áp dụng NFC, chữ thường, đặc trưng unigram và bigram, TF–IDF làm trơn và chuẩn L2. Truy vấn tách theo dấu chấm phẩy hoặc xuống dòng, tối đa 20 khía cạnh. Độ liên quan là cosine lớn nhất theo khía cạnh. Gain là mức cải thiện trung bình theo các cực đại hiện tại. Dư thừa là cosine lớn nhất với đoạn đã chọn. Hàm 0,75G + 0,25R − 0,25D khớp mã nguồn. Chỉ xét đoạn có R dương và dừng nếu không còn điểm tổng dương. Với một khía cạnh, R và gain phụ thuộc cùng độ tương đồng. Đây là trường hợp cần đối chứng MMR trước khi phát biểu về ưu thế. Bảng 4 hiện ghi rõ Bernoulli có hai đoạn, dù chỉ 550 ký tự.
- `StructuredOutputValidator` kiểm trường, nhãn, độ khó và khóa hợp lệ. `EvidenceContract` kiểm trích dẫn khớp sau chuẩn hóa NFC và khoảng trắng, yêu cầu giải thích cho bốn phương án. Đủ điều kiện hình thức vẫn có thể sai sự kiện hoặc có hai đáp án đúng. Script đối chứng ghi các kiểm tra theo câu, cần giữ riêng với hành vi từ chối toàn tác vụ của ứng dụng.
- `EvidenceProbe` có ba lượt với cùng provider: có nguồn, thiếu nguồn và có nguồn với phương án xoay vòng. Nó ẩn khóa và lời giải trong đầu vào và ánh xạ đáp án xoay về nhãn cũ. Đây là chẩn đoán hành vi. Nhật ký pilot chỉ có hai câu Audited được rà soát trong báo cáo và chưa đủ để ước lượng hiệu quả lọc.
- Script đối chứng `docx/Bao/do-doi-chung-rag.mjs` ghi usage, temperature 0,2, giới hạn đầu ra 2.400 và mã mô hình trả về. `tong-hop-rag-15.py` là nguồn tạo bảng lịch sử. So sánh điều kiện yêu cầu căn cứ phải ghi rõ prompt thay đổi và độ dài đầu ra có thể tăng do cần giải thích bốn phương án.
- Đã chạy lại 16 kiểm thử mã nguồn cho phân đoạn, CoverageRetriever, EvidenceContract và EvidenceProbe bằng Maven offline. Cả 16 đạt. Đây là bằng chứng về logic đã kiểm thử của mã nguồn local.

## Quyết định đối với bản 14 trang

| Quyết định | Nội dung |
|---|---|
| Giữ | Thiết kế sáu điều kiện, số liệu 96 lượt, đối chiếu token và chi phí, ví dụ thực về công thức, căn cứ lịch sử và phân bố vị trí đáp án. Tiếp tục giữ bố cục LNCS tiếng Việt và thông tin tác giả. |
| Sửa | Ghi khác biệt giữa số yêu cầu, đầu ra của mô hình và số mục trong ngân hàng. Phần thảo luận chỉ kết luận trực tiếp về mức giảm ngữ cảnh và chi phí trong cấu hình đo. Kết quả cấu trúc và phân tích lỗi có phạm vi khác với chất lượng chuyên môn. |
| Bổ sung | Bảng đối chiếu A/B/C/D, mẫu số cho từng chỉ số, phân biệt trích dẫn khớp và entailment, tách thời gian API khỏi xếp hàng, nêu độ bao phủ provenance và công bố báo cáo trích xuất công thức. Đánh giá mù cần đóng băng câu hỏi trước khi mở khóa. |
| Loại khỏi kết luận | Khẳng định tăng tính đúng hoặc vượt trội MMR/BM25 về chất lượng, suy rộng từ 22 câu và nhận định công bố khoa học khi chưa có nhãn độc lập. Chỉ trình bày công việc chưa hoàn thành trong phần giới hạn hoặc phụ lục kế hoạch. |

Rà soát thư mục nguồn và tham chiếu trong LaTeX cho thấy bài của Guinet và cộng sự dùng đề tổng hợp để đo năng lực hệ thống RAG. HAU EXAM có mục tiêu khác là đo khả năng dùng được của chính câu hỏi sinh ra. QGEval cung cấp tiền lệ chấm đa chiều. ViRE cung cấp lý do thực nghiệm để thêm baseline tiếng Việt theo miền. Ba công trình này không xác nhận hiệu quả thuật toán HAU EXAM. [Guinet et al.](https://proceedings.mlr.press/v235/guinet24a.html) · [QGEval](https://aclanthology.org/2024.emnlp-main.658/) · [ViRE](https://aclanthology.org/2026.findings-eacl.110/)

## Bằng chứng và bước kiểm tra còn thiếu

- [Manifest và băm nguồn](../data/dataset_manifest.json), [đối chiếu ngân hàng production](../data/production_bank_read_reconciliation.json), [chỉ mục câu hỏi](../data/question_inventory.csv), [script kiểm toán](../scripts/audit_retained_data.py).
- Muốn xác nhận tổng số bản ghi và đối chiếu từng tác vụ, cần snapshot Question DB chỉ đọc có ID câu, ID nguồn AI và trạng thái, hoặc bản export nội bộ tương đương. Phải có định danh câu mới trước khi gắn nhãn D.
- Để tính chất lượng chuyên môn theo điều kiện và chi phí trên câu ACCEPT, phải chấm mù trên các tổ hợp được ghép, lưu các trường hợp bất đồng và dùng chi phí đúng các lượt tương ứng. Không dùng tỉ lệ chấp nhận của 40 câu để nhân ra 340 hoặc áp vào A.
