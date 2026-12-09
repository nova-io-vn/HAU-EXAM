# Kết quả nghiên cứu HAU EXAM

## Đã xác nhận

- 10 tệp được kiểm kê. Có 9 bản gốc khớp SHA-256 trong kho nhìn thấy của tài khoản giảng viên production. Với tài liệu kỹ thuật thi công, bằng chứng hiện có là lượt dùng đoạn OCR. Đã chạy lại truy hồi offline trên đủ 10 nguồn, một chủ đề mỗi nguồn, 60 kết quả.
- Snapshot ngân hàng web có 430 ID, gồm 403 AI và 27 thủ công. Đa tập chữ ký của 403 mục AI khớp với 340 đầu ra C, 60 đầu ra vận hành lặp đã ghi và 3 đầu ra ngoài học liệu. Có 11 ID trùng chữ ký giữa nhiều đầu ra nguồn nên chưa gán được một mã tác vụ cho từng ID này. D có 0 câu AI bổ sung đủ phạm vi 10 học liệu ở snapshot. Toàn bộ PostgreSQL ngoài phạm vi trình duyệt Giảng viên chưa kiểm đếm. [Kiểm kê 430 ID](reports/01_production_bank_census_430_vi.md)
- Đối chứng A có 279 đầu ra của 288 câu yêu cầu. C có 340 đầu ra của 368 câu yêu cầu. 152 câu B đã nằm trong C. Đầu ra do hệ thống trả và bản ghi ngân hàng có khóa và phạm vi khác nhau.
- Sổ có phiếu cho cả 430 ID, gồm 311 câu được chấm mù bổ sung theo rubric công khai. Trong 423 ID đã kết luận về khóa, 392 khóa đúng và 379 khóa đúng, duy nhất. Bảy ID chưa đủ căn cứ để kết luận. Mẫu số 430 chứa 424 nội dung khác nhau sau chuẩn hóa. [Báo cáo kiểm chứng toàn ngân hàng](reports/02_completed_bank_review_430_vi.md)
- Đã thu hồi 15 cặp tác vụ lặp có cùng cấu hình lưu và 120 đầu ra ở năm chủ đề kinh tế. Giải mù một câu mỗi lượt. Có 12/15 khóa đúng và duy nhất ở lượt C và 14/15 ở lượt lặp. Khoảng bootstrap theo năm chủ đề chứa 0. [Thực nghiệm lặp thu hồi](reports/05_production_repetition_pilot_vi.md)
- A có GPT 18/24 và Gemini 19/24 trích dẫn khớp ở điều kiện yêu cầu căn cứ. Chưa có tỷ lệ căn cứ ngữ nghĩa trên toàn bộ dữ liệu.
- Trên 19 đơn vị căn cứ ở tám nhiệm vụ A, BM25 giữ 13, BM25 kết hợp BGE-M3 giữ 12, theo khía cạnh giữ 10, BGE-M3 riêng và cosine véc-tơ băm đều giữ 9. So ảnh trang với văn bản trích xuất ở tám khối công thức. PDFBox giữ dạng đọc trực tiếp ở 2/8 và PyMuPDF 1/8. [Kiểm tra trích xuất](reports/07_pdf_formula_fidelity_vi.md)
- Chấm mù ghép 96 vị trí, 16 mỗi điều kiện A. Theo khía cạnh và toàn văn đều có 12/16 khóa đúng, duy nhất. Trong mẫu, 4/16 câu của theo khía cạnh dùng ngay về nội dung, so với 9/16 ở mỗi điều kiện toàn văn và BM25. [So sánh chuyên môn](reports/05_paired_quality_comparison_vi.md)
- V0–V5 chạy tự động trên 48 đầu ra A với Qwen2.5-0.5B cục bộ. Trong 47 câu có nhãn, V5 phát hiện 9/9 lỗi đồng thời loại 31/38 câu khóa đúng và duy nhất. Phán quyết giải đổi ở 13/44 cặp khi xáo vị trí. [Thử nghiệm bộ lọc](reports/08_local_verification_48_vi.md)
- Pilot sinh lặp 36 lượt với hai mô hình Qwen cục bộ cho 7 đầu ra đạt hợp đồng cấu trúc, 2 có khóa đúng duy nhất, 0 sẵn sàng dùng ngay. Giới hạn đầu ra và chỉ hai nhiệm vụ khiến kết quả chỉ có giá trị chẩn đoán. [Pilot sinh câu](reports/05_local_generation_pilot_36_vi.md)
- Tổng chi phí GPT lịch sử ước tính 0,0804408 USD. Tái sử dụng 96 lượt đã ghi. Phép chạy offline kiểm tra MMR, các biến thể ablation và hai cấu hình phân đoạn, không phát sinh phí nhà cung cấp trong lần làm việc này.

## Kết luận được đưa vào bản LNCS

Truy hồi theo khía cạnh giảm đầu vào và chi phí rõ trong so sánh toàn văn ở tập A. Khi so với BM25, khoảng bootstrap chi phí bao gồm 0. Cùng trần 150 đơn vị văn bản, các cấu hình ablation có chung trung vị proxy từ vựng. Các nhãn cấu trúc bỏ sót lỗi khóa, đa đáp án và lỗi gán sai sự kiện. Các kết luận chỉ áp dụng cho thiết kế đã đo.

Giảm đầu vào chưa đem lại mức tăng khóa đúng và duy nhất có thể xác nhận trong mẫu ghép. Kết quả bộ lọc cho thấy đánh đổi giữa việc bắt thêm lỗi và loại nhiều câu đúng. Phân biệt lỗi nguồn, lỗi tuyến tính hóa và lỗi mô hình khi giải thích các ca toán. [Ma trận kết luận – bằng chứng](reports/claim_evidence_matrix.csv)

## Tình trạng các phase

| Phạm vi | Trạng thái |
|---|---|
| 0–1 Kiểm toán và phiên bản | Hoàn thành cho snapshot 430 ID nhìn thấy qua web. D bằng 0 trong phạm vi nghiên cứu. Đếm toàn PostgreSQL BLOCKED do thiếu quyền hoặc bản xuất trực tiếp. Quyền chia sẻ còn mở. |
| 2 Kiểm chứng câu hỏi | 430/430 ID có phiếu. Khóa của bảy ID còn chưa xác định. Nhãn là đánh giá hỗ trợ AI theo rubric. |
| 3–5 Nghiên cứu liên quan, RQ và thiết kế | Có mẫu 96 vị trí A đối chiếu mù, 15 cặp lặp thu hồi và thực nghiệm lặp cục bộ. Chưa gọi lại hai API production có tính phí. |
| 6–7 Ablation và truy hồi | Hoàn thành phát lại, pilot mười nguồn, BGE-M3/RRF, ba trần token, và đối chiếu tám công thức với ảnh trang. |
| 8 Kiểm chứng | V0–V5 chạy cục bộ trên 48 câu. Đã lưu cả lỗi bỏ sót, câu đúng bị loại, token và thời gian. |
| 9–12 Thống kê, giá, lỗi, hình | Có bảng chất lượng, bảng chi phí theo mẫu số của V5 và hình vector. Chưa có chi phí trên câu qua phê duyệt của giảng viên con người. |
| 13–16 Bản thảo, tái lập và phản biện | Đã biên dịch, render PDF tiếng Việt và phản biện mô phỏng. Trạng thái Major Revision. |

[PDF LNCS tiếng Việt](paper/HAU_RAG_LNCS_VI_REVISED.pdf) · [Quy trình tái lập](README.md) · [Phản biện mô phỏng](reports/15_scientific_peer_review_vi.md)
