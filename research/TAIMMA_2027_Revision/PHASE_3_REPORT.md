# Phase 3 — Hoàn thiện thiết kế truy hồi

**Trạng thái: HOÀN THÀNH.** Bộ truy hồi đã được chạy trên 24 tài liệu PDF có SHA-256 khác nhau. Mỗi nhiệm vụ dùng cửa sổ 5 trang lấy quanh mốc một phần ba của tài liệu; chủ đề được xác định từ nội dung cửa sổ đã trích xuất. Đây là mẫu có chủ đích từ thư mục PTIT, chưa chứng minh được tính độc lập về nhà xuất bản/tác giả và không đại diện cho toàn bộ giáo trình tiếng Việt.

## Cấu hình đã cố định

- Phân đoạn: cửa sổ 100 từ tách bằng khoảng trắng, bước 85 từ (chồng lấp 15 từ); số đoạn phụ thuộc độ dài cửa sổ tài liệu.
- Cosine hashing: `HashingVectorizer`, 256 đặc trưng, `alternate_sign=false`.
- BM25: tách từ bằng `underthesea.word_tokenize(format="text")`, `k1=1.2`, `b=0.75`; lấy 2 đoạn đầu.
- Aspect-aware: TF–IDF; điểm `0.75G + 0.25R − 0.25D`, tối đa 2 đoạn, dừng nếu điểm cao nhất không dương.
- Dense: BGE-M3, pooling CLS và chuẩn hóa L2; xếp hạng cosine, giới hạn đầu vào encoder 512 token.
- Hybrid: Reciprocal Rank Fusion của BM25 và BGE-M3, `k=60`, lấy 2 đoạn.
- So sánh sinh có 8 điều kiện: không ngữ cảnh, toàn bộ văn bản trích xuất trong 5 trang, cosine hashing, BM25, aspect-aware, yêu cầu trích dẫn nguyên văn (dùng cùng passage với aspect-aware nhưng prompt khác), dense BGE-M3 và hybrid BM25+BGE-M3/RRF.

## Kết quả truy hồi trước khi gọi mô hình sinh

Các số dưới đây chỉ đo lượng ngữ cảnh và hành vi chọn đoạn, **không phải precision/recall hay bằng chứng passage đúng**, vì chưa có nhãn gold về đoạn liên quan.

| Điều kiện | Số đoạn trung bình | Token BGE trung bình | Trung vị | Giảm token so với toàn văn |
|---|---:|---:|---:|---:|
| cosine | 2.00 | 251.1 | 229.0 | 90.0% |\n| bm25 | 2.00 | 255.3 | 234.0 | 89.8% |\n| aspect | 1.88 | 232.3 | 234.0 | 90.8% |\n| evidence | 1.88 | 232.3 | 234.0 | 90.8% |\n| dense | 2.00 | 259.3 | 231.0 | 89.7% |\n| hybrid | 2.00 | 256.7 | 239.0 | 89.8% |\n| full | 26.88 | 2735.7 | 2758.5 | 0.0% |\n| no | 0.00 | 0.0 | 0.0 | 100.0% |\n
Aspect-aware dừng ở một đoạn ở 3/24 nhiệm vụ (trung bình 1,875). BM25 và cosine có trung bình lần lượt 255,3 và 251,1 token BGE; aspect-aware, dense và hybrid có 232,3, 259,3 và 256,7. Tokenizer BGE chỉ dùng để so độ dài ngữ cảnh nhất quán giữa các nguồn; đây không phải usage token do nhà cung cấp API ghi nhận.

## Giới hạn và cách diễn giải

- Các 24 PDF khác hash nhưng có cùng thư mục/kho PTIT; chưa xác minh đủ tác giả, nhà xuất bản, phiên bản hay quyền phân phối. Cụm nguồn ở phân tích thống kê phải được tính theo tài liệu và/hoặc lĩnh vực, không giả định 24 tài liệu độc lập hoàn toàn.
- Không có nhãn passage liên quan được kiểm chứng độc lập. Do đó Phase 3 chưa kết luận phương pháp nào truy hồi chính xác hơn.
- Evidence condition thay đổi lời nhắc yêu cầu trích nguyên văn; vì vậy so sánh condition này là hiệu ứng tổng hợp của ràng buộc prompt và context, không phải retrieval thuần.
- BGE-M3 và hybrid đã được tính ở bước truy hồi; chưa có câu hỏi sinh tương ứng để đánh giá chất lượng giáo dục cho tới khi lô Phase 5 chạy xong.
- 5-page window là mẫu nguồn cho nhiệm vụ, không phải toàn bộ sách. Các kết luận phải giới hạn trong phạm vi cửa sổ đã chọn.

## Tệp tạo ra

- `tasks.json`: nguồn, hash, trang, chủ đề và hash văn bản.
- `retrieval/T01.json` … `retrieval/T24.json`: thứ tự đoạn được chọn theo từng điều kiện.
- `retrieval_summary.json`: thống kê tổng hợp có thể tính lại.
- `retrieval_per_source.csv`: số liệu theo nguồn và phương pháp.
- `retrieve.py`: mã truy hồi.



## Khối ngân sách ngữ cảnh tương đương đã chuẩn bị

Để đáp ứng nhận xét reviewer về khác biệt độ dài ngữ cảnh, đã xây dựng thêm passage cap chung 256 token theo tokenizer GPT `o200k_base` cho năm bộ chọn hashed cosine, BM25, aspect-aware, dense và hybrid. Có 120 cặp nguồn–phương pháp; số token ngữ cảnh thực tế nằm trong 124–256 (trung vị 254), do một số phương pháp dừng sau một passage và không đủ văn bản để lấp trần. Đây là **ngân sách tối đa tương đương**, không phải số token API thực tế; prompt dùng cùng trừ condition yêu cầu trích dẫn. Khối này chưa được gửi tới mô hình sinh. Dữ liệu nằm trong `budget_matched_contexts.csv`; mã tái tạo là `budget_contexts.py`.
