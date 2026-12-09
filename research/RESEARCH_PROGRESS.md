# Tiến độ rà soát nghiên cứu

## Phase 0. Kiểm toán

Đã đối chiếu LaTeX của bản 14 trang với hai tệp đối chứng gốc, tập triển khai ban đầu và tập tổng hợp mở rộng. Đã đọc phiên bản truy hồi, trích xuất, kiểm chứng và cơ chế nhập ngân hàng trong source. Đã truy vấn phạm vi được phép trên production và ghi kết quả khớp nội dung. [Báo cáo kiểm toán](reports/00_research_audit_vi.md)

Đã xác minh 96 lượt đối chứng, 279 đầu ra A và 340 đầu ra C. B có 152 đầu ra và nằm trong C. Ngân hàng production có 403 mục AI nhìn thấy qua hai phạm vi truy cập. Số PostgreSQL toàn hệ thống và câu mới chưa xác định. Docker local không sẵn sàng khi kiểm toán.

## Phase 1. Lập phiên bản và kiểm kê

Đã đóng băng tập lịch sử bằng SHA-256 và lập chỉ mục từng câu có ID nghiên cứu, mã tác vụ, điều kiện, băm nội dung và trạng thái cấu trúc. Định danh ngân hàng được lưu riêng theo phép khớp nội dung. Tập D để trạng thái UNVERIFIED. [Manifest](data/dataset_manifest.json)

Đã trích văn bản gốc của 10 tệp để đo quy mô, gắn họ tài liệu và kiểm tra độ phủ lớp văn bản. Tệp Kỹ thuật thi công thiếu lớp văn bản trên cả 253 trang. Hai phiên bản Giải tích II phải ghép nguồn khi chia tập. [Báo cáo kiểm kê](reports/01_dataset_analysis_vi.md)

## Phase 2. Chuẩn bị đánh giá mù

Đã tạo gói 340 đầu ra C với thứ tự câu và phương án được xáo. Tệp dành cho người chấm chứa câu dẫn, phương án và phạm vi nguồn. Tệp ánh xạ có khóa và mã tác vụ được lưu riêng. Gói này dành cho lượt chấm mới. 40 phiếu lịch sử không được đổi nhãn thành đánh giá mù.

Đã mở trang chi tiết câu mới nhất nhìn thấy trên Chrome và đối chiếu thời điểm tạo qua API. Bốn bản ghi gần mốc đều khớp tập C, chưa xác nhận câu ngoài C ở phạm vi đọc được. Đã kiểm chứng chuyên môn bổ sung câu S10-016, với khóa A đủ căn cứ và chủ đề cần chỉnh. Lưu kết quả riêng như một phép kiểm có chủ đích. [Tra cứu ID production](reports/01_production_question_id_followup_vi.md)

## Phân tích offline từ nhật ký cũ

Đã tính lại chi phí và các thống kê độ trễ. Khoảng ghép cặp thăm dò cho mức giảm chi phí so với BM25 là −3,2 đến 7,6%. Dữ liệu hiện có chỉ hỗ trợ giảm rõ chi phí so với toàn văn trong phạm vi thí nghiệm. [Bảng chi phí](reports/10_archived_cost_analysis_vi.md)

## Các phase 3–16. Kết quả trong phạm vi offline

Đã rà soát 19 đầu mục gốc và thêm đối chiếu QGEval, ARES, UITeduQ. Đã cập nhật câu hỏi nghiên cứu và thiết kế ghép cặp trong giao thức mới. So sánh ablation tái hiện thứ tự đoạn ở 8/8 nhiệm vụ lịch sử. Pilot trên 10 học liệu trả 60 dòng truy hồi. Đã tính lại thống kê mô tả, khoảng bootstrap, biên tập bảng và tạo hình vector. [Báo cáo ablation](reports/06_offline_ablation_vi.md)

Đã đọc production bằng API quản trị được cấp quyền và xác nhận 109 tác vụ sinh trên danh sách, trong đó có 83 tác vụ C. Không ghi nhận tác vụ mới hơn C trong phạm vi quan sát. Đã sàng lọc 619 đầu ra và truy vết 67 đánh giá hoặc phép tính ở cấp câu. [Đối chiếu production](data/production_job_reconciliation.json) · [Kiểm chứng](reports/02_question_verification_vi.md)

Đã viết và kiểm tra bản LNCS tiếng Việt. Trạng thái sau phản biện mô phỏng là Major Revision. Các phần chưa hoàn tất gồm xác nhận định danh D, chấm mù toàn tập, baseline dense/hybrid, Pareto chi phí trên câu được duyệt và V0–V5. [Báo cáo tổng kết](RESEARCH_SUMMARY_VI.md)

## Các bước tiếp theo

Trọng tâm hiện tại là Phase 2, giải và chấm mù câu hỏi theo dữ liệu đã đóng băng. Phase 1 còn mở ở xác nhận câu ngoài tập C. Phase 13–16 đã có bản thảo LNCS tiếng Việt 17 trang và phản biện mô phỏng. [Bản thảo nghiên cứu](paper/HAU_RAG_LNCS_VI_REVISED.pdf)

## Tiếp tục Phase 2, 7 và 8 · 02/12/2026

- Phase 2 đã thêm 20 câu giải mù có đối chiếu học liệu, không trùng mẫu cũ. Có 17/20 khóa đúng và duy nhất, 9 câu dùng ngay. Trong C, 61/340 câu đã có đánh giá chuyên môn tính cả mẫu lịch sử và phép đối chiếu riêng S10-016. [Lượt giải mù](reports/02_blind_round_20261202_vi.md)
- Phase 7 đã gắn 23 đơn vị căn cứ trên tám nhiệm vụ. Với 19 đơn vị đủ căn cứ trích xuất, BM25 giữ 13/19, RRF 12/19, truy hồi theo khía cạnh 10/19 và BGE-M3 giữ 9/19. Nhãn thăm dò có hỗ trợ AI. [Kết quả Phase 7](reports/07_evidence_coverage_vi.md)
- Phase 8 kiểm tra hậu nghiệm V0 và V1 trên lượt mù. V1 bỏ sót 3/3 ca lỗi nội dung. Trên tám đầu ra A có phiếu, đã phát lại V0–V5. V3–V5 dùng nhận xét hậu nghiệm có hỗ trợ AI, chưa có triển khai ứng dụng để đo hiệu năng. [Kết quả Phase 8](reports/08_retrospective_verification_vi.md)

## Kiểm toán đầy đủ snapshot 430 ID · 02/12/2026

- Phase 0–1 đọc tất cả trang của ngân hàng và hồ sơ tác vụ ngoài C. Xác nhận 403 AI + 27 thủ công. Đa tập AI khớp 340 C + 60 đầu ra chạy lặp + 3 ngoài học liệu. D chốt 0 trong phạm vi 10 học liệu ở snapshot. Đối chiếu không áp đặt quan hệ một-một cho 11 mục trùng chữ ký. [Kiểm kê](reports/01_production_bank_census_430_vi.md)
- Phase 2 giải mù 27 câu thủ công và thêm 30 câu thuộc các cặp lặp. Ghép phiếu với snapshot, có 119/430 ID được đánh giá, 311 ID chờ xác minh. Mười câu toán thủ công đều khớp phép kiểm SymPy hoặc theo định nghĩa. [Sổ kiểm chứng](reports/02_production_bank_review_430_vi.md)
- Phase 5 thu hồi 15 cặp tác vụ với cùng thông số API đã lưu, 120 câu trả về. Phase 7 chạy chung các trần 128, 192 và 256 token cục bộ. Mẫu mở rộng qua API chưa chạy, không phát sinh phí mới. [Thực nghiệm lặp](reports/05_production_repetition_pilot_vi.md) · [Đối sánh trần token](reports/07_evidence_coverage_vi.md)
- Phase 2 đã xuất phiếu chấm mù Excel cho 311 ID còn thiếu đánh giá. Đã mở bằng Excel và kiểm tra các trang tính. Tệp khóa tách riêng. [Phiếu chấm nội bộ](evaluation/human_review_template.xlsx)
- Phase 13–16 đã biên dịch bản LNCS 18 trang, kiểm tra từng trang và cập nhật phản biện mô phỏng theo số liệu 430 ID. [PDF](paper/HAU_RAG_LNCS_VI_REVISED.pdf) · [Checklist](reports/17_submission_readiness_vi.md)

## Chốt lượt chấm và mở rộng thực nghiệm · 02/12/2026

- Phase 2 giải mù 311 ID còn lại theo rubric công khai. Tất cả 430 ID có phiếu. Có 423 kết luận về khóa, gồm 392 khóa đúng và 379 đúng, duy nhất. Phiếu xáo và khóa đối chiếu được lưu riêng theo từng giai đoạn. [Báo cáo 430 ID](reports/02_completed_bank_review_430_vi.md)
- Phase 5 và 9 bổ sung phép chấm ghép 96 vị trí đối chứng A, 16 vị trí mỗi điều kiện. Thiếu ba đầu ra, giữ nguyên mẫu số. Chấm theo khía cạnh có 12/16 khóa đúng, duy nhất, ngang toàn văn; mức dùng ngay về nội dung 4/16, thấp hơn toàn văn và BM25. [Kết quả sáu điều kiện](reports/05_paired_quality_comparison_vi.md)
- Phase 7 so sánh ảnh trang với dạng chữ trên 8 khối công thức. Ở mẫu chẩn đoán, PDFBox cho 2 khối đọc trực tiếp và PyMuPDF cho 1. [Kiểm tra trích xuất](reports/07_pdf_formula_fidelity_vi.md)
- Phase 8 chạy thật trình giải và kiểm căn cứ cục bộ trên 48 câu A. Trong 47 câu có nhãn, V5 phát hiện 9 lỗi đồng thời loại mất 31 câu có khóa đúng và duy nhất. [Bảng V0–V5](reports/08_local_verification_48_vi.md)
- Phase 5 hoàn tất 36 lượt sinh lặp trên hai mô hình Qwen với trần 256 token nguồn. Có 7 đầu ra đạt cấu trúc, 2 đúng và duy nhất, chưa có câu dùng ngay sau chấm. [Pilot](reports/05_local_generation_pilot_36_vi.md)
- Phase 13–16 đã biên dịch bản LNCS 19 trang, tái tạo 25 mục trích dẫn BibTeX và kiểm ảnh từng trang. Phiếu Excel 311 mục đã được mở bằng Excel và so đối chiếu từng dòng khóa với dữ liệu xuất. [PDF](paper/HAU_RAG_LNCS_VI_REVISED.pdf) · [Phiếu đã chấm](evaluation/HAU_EXAM_Phieu_cham_AI_311_20261202.xlsx)

## Bản tổng hợp tiếng Việt hiện hành

- Viết lại bài quanh bốn câu hỏi nghiên cứu. Các bảng dùng 96 lượt đối chứng và toàn bộ 83 tác vụ của mười học liệu để tính số trả về, số đạt cấu trúc và phân bố khóa trên 619 đầu ra. Bảng chất lượng giữ mẫu số theo từng thiết kế đánh giá.
- Tính lại chi phí từ dữ liệu token đối chứng. Bổ sung mức phí trên câu đúng và duy nhất của điều kiện yêu cầu căn cứ.
- Biên dịch bản LNCS 11 trang và kiểm tra hình hiển thị từng trang, trích dẫn, công thức và các số liệu chính. [PDF hiện hành](paper/HAU_RAG_LNCS_VI_REVISED.pdf) · [Bảng A–D theo điều kiện](tables/manuscript_answer_positions.csv)

### Bản chỉnh theo góp ý về lập luận và hình

- Đặt so sánh chi phí và chấm mù ở đầu phần kết quả. Viết lại tóm tắt và kết luận theo cùng các tiêu chí. Giải thích riêng ảnh hưởng của giả thiết, độ rõ của câu dẫn và sai số khi lọc câu.
- Thêm bốn hình vector về chi phí và chất lượng, phân bố đáp án, dữ kiện truy hồi theo trần token và hiệu quả kiểm chứng. Kết luận chỉ trình bày phát hiện khoa học. Đã biên dịch và kiểm tra 13 trang PDF.

### Đối chiếu GPT và Gemini theo cùng điều kiện

- Tính chất lượng riêng cho từng mô hình từ 96 phiếu và tính mức giảm token trên sáu nhiệm vụ có đủ đầu ra của cả hai mô hình ở hai điều kiện. Đưa kết quả vào tóm tắt, bảng và hình so sánh.
- Thay mã bộ lọc bằng tên của sáu thao tác. Kiểm tra lại điều kiện giữ câu và mẫu số, làm rõ phép giải lại được đối chiếu với phiếu tham chiếu. Biên dịch và rà soát bản PDF 14 trang.

### Token và cách trình bày biểu đồ

- Đối chiếu tổng token theo từng điều kiện với nhật ký API. Báo cáo riêng số token đầu vào, đầu ra và lượt có số liệu của GPT và Gemini. Hai lượt Gemini thiếu số liệu sử dụng được ghi rõ.
- Giải thích nhãn A–D bằng ví dụ từ thực nghiệm. Thêm biểu đồ token, đặt nhãn số ngoài thanh và kiểm tra chồng lấp khi kết xuất. Biên dịch và rà soát bản PDF 15 trang.

### Thiết kế so sánh và nguồn Lịch sử Đảng

- Hình A–D chỉ dùng 279 câu trả về trong thí nghiệm. Các số đếm của 340 câu sinh trên HAU EXAM được báo cáo ở mục quan sát riêng.
- Đối chiếu văn bản bản Google Docs với DOCX đầu vào sau chuẩn hóa. Hai văn bản khớp. Đã cập nhật BibTeX, biên dịch và kiểm tra liên kết trong PDF 15 trang.

### Bộ câu hỏi gửi giảng viên

- Chuẩn bị một phiếu Excel gồm toàn bộ 279 câu thí nghiệm và 430 mục ngân hàng. Giữ trống các trường đánh giá của giảng viên. Bổ sung 48 dòng đối chiếu trích dẫn liên kết theo mã câu và 23 dữ kiện rà soát nguồn.
- Đối chiếu từng câu với dữ liệu gốc, mở workbook trong Excel và xem bố cục tám trang tính. Bảng ghép đáp án và điều kiện thử nghiệm ở thư mục nội bộ. [Bộ gửi giảng viên](Kiem_chung_giang_vien/)

### Cập nhật bản LNCS theo phiếu rà soát chuyên môn

- Tác giả xác nhận giảng viên chuyên môn đã rà soát toàn bộ phiếu. Tệp trả về trùng checksum với bản xuất đánh giá có hỗ trợ AI và lưu một bộ nhãn tổng hợp. Trong 89 câu có kết luận trên cả phiếu trả về và phiếu đánh giá trước đó, 84 tập phương án đúng khớp và 5 khác. Kappa 0,918 đo mức khớp giữa hai bộ phiếu. Số liệu trong bài dùng nhãn phiếu trả về.
- Tính lại kết quả trên 279 câu thí nghiệm và 430 mục ngân hàng. Bảng 1 bổ sung khoảng bootstrap theo nhiệm vụ và văn bản báo cáo phép hoán vị ghép cặp. Bảng 5 sử dụng 18 dữ kiện đủ căn cứ và kèm mẫu số 23. Bảng 8 và Hình 5 giữ kiểm tra cấu trúc, đối chiếu trích dẫn và mốc lọc ngẫu nhiên. Các thử nghiệm dùng Qwen chỉ còn trong hồ sơ lịch sử.
- Tính lại bảng và đồ thị từ [phiếu tổng hợp](statistics/returned_review_709.json) bằng [script phân tích](scripts/analyze_returned_review.py), [script dựng bài](scripts/build_revised_paper.py) và [script vẽ hình](scripts/plot_manuscript_figures.py).
