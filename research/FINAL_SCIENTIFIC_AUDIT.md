# Kiểm toán khoa học cuối kỳ

**Bài báo:** Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Writing from Vietnamese Learning Materials  
**Kết luận phản biện:** Cần sửa lớn trước khi nộp. Số liệu chính tái lập được. Vấn đề lớn nhất là nguồn gốc nhãn đánh giá, độ nhạy của readiness theo phiếu và phạm vi suy luận thống kê.

## 1. Phạm vi và quyết định kiểm toán

Nguồn chính là [PDF tiếng Anh 15 trang tải từ Overleaf](<../docs/Bao/Evaluating_Retrieval_Augmented_Generation_for_Multiple_Choice_Question_Writing_from_Vietnamese_Learning_Materials__1_ (1).pdf>), SHA-256 `b89f3782732c3a60d1fccdb843f22948e521743429d2a0b86aa3f3c45ac0ddd4`. Đã đọc và render cả 15 trang. Bản PDF dựng cục bộ có SHA-256 khác, nhưng văn bản trích xuất trùng trên cả 15 trang sau khi chuẩn hóa khoảng trắng. Mã LaTeX đối chiếu là [main.tex](paper/springer_lncs_submission/main.tex). Số bảng và tài liệu tham khảo bên dưới theo PDF từ Overleaf.

Kiểm toán dùng hai nhật ký sinh đối chứng, bảng ánh xạ câu, phiếu gốc, ba phiếu trong [Kết quả](<Kết quả>), các nguồn truy hồi cục bộ, mã xử lý và bảng dẫn xuất. Không phát sinh lượt gọi sinh mới. Báo cáo và manifest tách khỏi bản thảo. Tệp PDF, LaTeX và các phiếu chỉ được đọc.

| Mã | Mức độ | Phát hiện và vị trí |
|---|---|---|
| A01 | Nghiêm trọng | Tóm tắt và §4.2 mô tả giảng viên rà soát. Xác nhận mới của tác giả nói ba giảng viên chấm riêng, nhưng bộ bàn giao hiện chứa bản Claude và bản mang tên Codex. Chưa có xác nhận theo từng tệp rằng giảng viên đã ký duyệt hoặc chấm độc lập các nhãn đó. |
| A02 | Lớn | Readiness của ba phiếu khác mạnh: 164, 215 và 119 trên 288. Kết quả BM25 31/48 thuộc phiếu dùng trong PDF. Mọi kết luận về chất lượng phải gắn với phiếu và quy tắc đã dùng. |
| A03 | Lớn | Bảng 3 đúng số học. Hai nhiệm vụ trong mỗi nhóm học liệu chia sẻ tài liệu hoặc bộ ghi chú. Khi phân tích theo bốn nhóm, khoảng readiness của aspect-aware trừ BM25 chạm 0 và p tăng từ 0.125 lên 0.250. |
| A04 | Lớn | Phiếu phát hành T148 có chữ “nhãn gốc” trong phương án bổ sung. Không thể mô tả cả bộ 709 là đã che hoàn toàn khóa. Ngoài ra, chỉ số “có kết luận đáp án” bao gồm cả kết luận không có phương án đúng. |
| A05 | Lớn | Mẫu số 18 của Bảng 5 là tập dữ kiện được xác nhận theo phiếu lịch sử và phạm vi văn bản trích xuất. Phiếu khác cho 21 và 20. Nguồn PDF hiển thị, văn bản trích xuất và đoạn gửi mô hình là ba đối tượng khác nhau. |
| A06 | Lớn | Evidence prompting thay đổi hướng dẫn và trường đầu ra bên cạnh việc dùng cùng đoạn hashed cosine. Bảng 9 chỉ đánh giá quy tắc trên 48 câu của điều kiện này. |
| A07 | Lớn | Hai tệp ngữ cảnh đúng mã băm còn ở thư mục tạm. Các script dựng bài đời trước trỏ đến vị trí phiếu đã chấm cũ hiện không còn. Hồ sơ đủ để tính lại kết quả, nhưng chưa đóng gói thành bộ tái lập bền vững và chưa có quyền phát hành toàn văn. |
| A08 | Vừa | §3.3 viết kết quả 350/60 như đặc tính chung của phân đoạn. Trung vị một đoạn và 350 đơn vị chỉ thuộc aspect-aware. Hai phương pháp khác trong kiểm tra 10 tệp có trung vị hai đoạn và 700 đơn vị. |
| A09 | Vừa | Bảng 2 gọi cột là “Correct”, trong khi đo khóa đúng và duy nhất. Bảng 9 gọi nhóm 38 câu là “Correct”, cũng theo nghĩa đúng và duy nhất. Cần đổi nhãn để phân biệt 234 khóa đúng với 226 khóa đúng và duy nhất. |
| A10 | Vừa | Câu mở đầu Bảng 4 có thể khiến người đọc hiểu mọi đầu ra đều có bốn lựa chọn hợp lệ. Bảng đang đếm nhãn khóa trước kiểm tra cấu trúc, gồm bốn đầu ra không đạt. Nghiên cứu [22] về độ nhạy khi LLM **trả lời** câu hỏi, không trực tiếp đo chiến lược của sinh viên hoặc thiên lệch khi **sinh** câu. |
| A11 | Vừa | Phần Reproducibility chưa chỉ ra độ bao phủ usage Gemini và tình trạng hóa đơn. Bảng 8 ghi phí Gemini theo free tier. Cần nói rõ đây là mức theo hồ sơ vận hành, tách số ước tính standard tier trên 46 lượt. |
| A12 | Vừa | Disclosure of Interests còn để chú thích trong LaTeX và thiếu trên PDF. Chưa xác định hội nghị đích nên chưa thể kiểm tra giới hạn trang, ẩn danh, cam kết tác giả và bộ hồ sơ nộp riêng của hội nghị. |
| A13 | Nhỏ | Thuật ngữ giữa đoạn văn, bảng và hình chưa đồng nhất. Trang 6 còn khoảng trắng đáng kể do bố trí bảng. Một số nhãn và URL nhỏ nhưng vẫn đọc được. |

## 2. Kiểm toán dữ liệu và phiếu

### 2.1 Dòng chảy 288 câu

| Chỉ số | Tái tính | Mẫu số và điều kiện |
|---|---:|---|
| Yêu cầu | 288 | 8 nhiệm vụ × 6 điều kiện × 2 mô hình × 3 câu |
| Trả về | 279 | 279/288, hoặc 96.88% |
| Đạt cấu trúc | 275 | 275/288 yêu cầu, 275/279 câu trả về. GPT 144/144, Gemini 131/135 câu trả về |
| Có kết luận chuyên môn về tập đáp án | 264 | 264/288 yêu cầu, 264/279 câu trả về. Tập rỗng đã kết luận là một kết luận hợp lệ |
| Khóa đúng | 234 | 234/288 yêu cầu. 234/264 nếu báo tỷ lệ có điều kiện trên câu đã phân xử được |
| Khóa đúng và duy nhất | 226 | 226/288 yêu cầu. 226/264 trên câu đã phân xử được |
| Phiếu ghi Dùng ngay | 167 | 167/279 hàng phiếu, hoặc 167/288 nếu dùng mẫu số kế hoạch |
| Ready-to-use cuối cùng | 164 | 164/288 = 56.94%. Trong đó GPT 81/144, Gemini 83/144 |

**167 → 164.** Cả ba câu bị loại đều đạt cấu trúc, câu dẫn được chấm Đủ và phiếu đề xuất Dùng ngay. Khóa gốc và phương án giải lần lượt là T040 (B → A, Gemini no-context), T147 (C → B, GPT no-context) và T196 (B → A, GPT BM25). Có thể sửa những câu này, nhưng chúng chưa dùng nguyên trạng với khóa cũ. Quy tắc tổng hợp đúng với §4.2. Trong phiếu lịch sử, 15/279 câu chưa phân xử được đáp án gồm 11 Sửa nhiều và 4 Cần xác minh. Chín yêu cầu thiếu đầu ra vắng trong 279 hàng, không phải `NA` được gán thêm.

Bốn câu không đạt cấu trúc nằm ở Gemini: một no-context, ba evidence prompting. Quy tắc lưu trong client kiểm tra câu dẫn, lời giải, MEDIUM, đủ đúng bốn nhãn A–D, nội dung phương án không rỗng, khác nhau sau NFC/chữ thường/chuẩn hóa khoảng trắng và khóa là A–D. Điều này kiểm tra khác nhau về chữ, chưa xác định tương đương ngữ nghĩa hoặc đại số.

### 2.2 Mẫu 96 lượt ban đầu và các bản phiếu

Phiếu ban đầu chọn trước một vị trí đầu ra mỗi tổ hợp. CSV có 96 vị trí, trong đó 93 có câu. Ba vị trí thiếu được nối tới đúng ba bản ghi Gemini sau.

| Mã phiếu | Dòng nhật ký PDF | Nhiệm vụ, điều kiện | Ô dự kiến | Kết quả |
|---|---:|---|---:|---|
| S47 | 44 | BCNF, BM25 | 3 | HTTP 503, không usage |
| S61 | 4 | Bayes, full extracted text | 1 | HTTP 200, mảng rỗng. Có 4,490 input và 941 output token |
| S73 | 22 | Bernoulli/binomial, aspect-aware | 1 | HTTP 503, không usage |

Ghép trên ID thực nghiệm cho 93 cặp với phiếu mở rộng. Trên 89 cặp cùng có kết luận, **84/89 khớp, 5/89 khác**: S20/T236, S39/T019, S70/T273, S90/T004, S92/T056. Trên 93 cặp, readiness cuối **86/93 khớp**, 7 khác: T028, T007, T019, T246, T204, T004, T180. Bốn cặp thiếu kết luận về đáp án vẫn có thể tham gia đối sánh readiness theo quy tắc bài báo. Đây là đối sánh hai vòng hồ sơ trên các câu giao nhau. Không có 93 người chấm, cũng không có 279 phiếu tách rời.

Đã mở đủ ba workbook hiện có và kiểm lại sau xác nhận mới của tác giả. Mỗi workbook có đủ 279 mã thí nghiệm, 430 mã ngân hàng, 48 mục căn cứ và 23 dữ kiện. Tám tab, các cột câu dẫn, thứ tự phương án, ngữ cảnh và dữ kiện gốc khớp phiếu phát hành. Tóm tắt nguồn gốc:

| Bản | Nguồn gốc được ghi trong hồ sơ | Cách dùng cho bản thảo |
|---|---|---|
| Phiếu 1 | SHA-256 trùng chính xác workbook dùng để tạo Bảng 2–3 và các thống kê công bố. Hồ sơ cũ ghi bản phiếu có hỗ trợ AI được gửi lại sau rà soát. | Giữ làm đường cơ sở khi kiểm toán bản PDF, mô tả rõ giới hạn quy trình hồ sơ chứng minh. |
| Phiếu 2 | Thuộc tính creator, lastModifiedBy và description ghi Claude Opus 5.5. SHA-256 khớp nhật ký khóa lần 4. Báo cáo đi kèm nói kết quả do AI tạo và chưa có người kiểm duyệt tại thời điểm báo cáo. | Định danh theo tệp là bản có nguồn gốc Claude. Xác nhận sau đó của giảng viên có thể bổ sung, cần bằng chứng gắn với đúng bản. |
| Phiếu 3 | Tên tệp ghi Codex. Báo cáo diễn giải việc khóa riêng trước khi ghép với phiếu 1. Tên thư mục hoặc báo cáo không đủ để xác định người thực hiện. | Định danh theo tệp là bản mang tên Codex. Phiên bản mô hình và mức sửa của người chưa xác minh. |

**Tác giả xác nhận mới rằng ba giảng viên chấm ba phiếu riêng.** Không có workbook mới khác mã băm xuất hiện khi kiểm tra lại thư mục. Xác nhận đó được ghi nhận như lời tác giả. Nó có thể mô tả việc giảng viên rà soát/chấm sau khi xuất bản AI, nhưng hồ sơ chưa xác định ai chấm tệp nào, vào giai đoạn nào, có nhìn nhãn trước không và có đổi nhãn nào không. Trước khi viết “independent instructor ratings” hoặc “three human raters”, cần bản xác nhận theo từng SHA-256, chuyên môn đánh giá, lịch sử nhìn nhãn/khóa và phiếu kết quả cuối. Một lượt chấm riêng cũng có thể nhìn sẵn nhãn, nên không suy ra được chấm mù. T148 là ngoại lệ đã quan sát trong phiếu gốc: trường phương án bổ sung có chữ “nhãn gốc” và giá trị 0,026. Chưa chứng minh ngoại lệ này đã chi phối lời giải.

| Phiếu | Thí nghiệm có kết luận / khóa đúng / đúng duy nhất | Nhãn Dùng ngay → Ready-to-use | Ngân hàng có kết luận / khóa đúng / đúng duy nhất | Nhãn Dùng ngay → Ready-to-use |
|---|---:|---:|---:|---:|
| 1 | 264 / 234 / 226 | 167 → 164 | 420 / 397 / 387 | 299 → 296 |
| 2 | 276 / 255 / 241 | 218 → 215 | 427 / 417 / 409 | 347 → 342 |
| 3 | 278 / 246 / 233 | 123 → 119 | 421 / 398 / 376 | 277 → 276 |

Cohen’s κ dưới đây là độ khớp giữa **các bản phiếu**, dùng tập phương án đúng làm một nhãn phân loại. Cột tập đáp án loại cặp có NA hoặc trống. Cột readiness nhị phân giữ toàn bộ bản ghi đã trả về theo quy tắc bài báo.

| Nhóm | Cặp | Tập đáp án, số khớp / số so được (κ) | Ready-to-use cuối, số khớp / số câu (κ) |
|---|---|---:|---:|
| Thí nghiệm | 1–2 | 248/264 (0.910) | 216/279 (0.501) |
| Thí nghiệm | 1–3 | 249/264 (0.916) | 228/279 (0.644) |
| Thí nghiệm | 2–3 | 256/275 (0.897) | 181/279 (0.349) |
| Ngân hàng | 1–2 | 399/420 (0.916) | 330/430 (0.402) |
| Ngân hàng | 1–3 | 397/416 (0.927) | 380/430 (0.740) |
| Ngân hàng | 2–3 | 390/421 (0.879) | 312/430 (0.341) |

| Ready-to-use /48 | Không ngữ cảnh | Toàn văn | Hashed cosine | BM25 | Theo khía cạnh | Evidence prompting |
|---|---:|---:|---:|---:|---:|---:|
| Phiếu 1 | 26 | 27 | 29 | 31 | 24 | 27 |
| Phiếu 2 | 35 | 36 | 38 | 37 | 35 | 34 |
| Phiếu 3 | 18 | 24 | 21 | 18 | 17 | 21 |

Readiness dao động nhiều hơn kết luận đáp án. BM25 có số câu cao hơn aspect-aware trong cả ba bản, nhưng chênh quan sát là 7, 2 và 1 câu. Phương pháp có số readiness cao nhất đổi theo phiếu. Chưa có cơ sở đổi mặc định phiếu 1 bằng đa số nhãn từ ba bản này. Nếu có phiếu người chấm đã xác nhận, cần lập quy tắc hợp nhất trước khi tính lại bảng, kèm báo cáo phiên bản và mức khác biệt.

Bằng chứng: [CSV 96 vị trí](evaluation/bank430/paired_quality_a_96.csv), [bản đối sánh 709 của phiếu 2](<Kết quả/Giang viên 2/Bao_cao_doi_chung_709.md>), [bản đối sánh 709 của phiếu 3](<Kết quả/Giảng viên 3/Bao_cao_doi_chung_709.md>), [kết quả lịch sử có SHA-256](statistics/returned_review_709.json).

## 3. Kiểm toán thống kê và RQ

### 3.1 Bảng 2–3 và phân tích độ nhạy

Bảng 2 tái lập toàn bộ tổng hợp theo điều kiện và CI đối với phiếu 1. Các vector cấp nhiệm vụ cộng cả hai mô hình, mỗi nhiệm vụ tối đa sáu câu trên mỗi điều kiện. Bootstrap percentile ghép cặp lấy lại tám nhiệm vụ có hoàn lại. Mỗi multiset được cân theo số thứ tự tương ứng, tổng trọng số 8^8. Sign-flip hai phía dùng thống kê trị tuyệt đối của tổng chênh lệch, tính cả trường hợp bằng quan sát và duyệt 2^8 cấu hình. Phép kiểm định yêu cầu các dấu đủ điều kiện trao đổi dưới giả thuyết không. Tất cả p-value trong PDF là thăm dò, chưa hiệu chỉnh đa kiểm định.

Bốn nhóm nguồn: lịch sử (Tân Trào, Đồng Khởi), ghi chú kỹ thuật (cache-aside, RabbitMQ), xác suất (Bayes, Bernoulli), CSDL (3NF, BCNF). Độ nhạy cấp nguồn cộng hai nhiệm vụ mỗi nhóm trước khi lấy mẫu lại hoặc lật dấu. Mỗi nhóm có 12 câu kế hoạch trên mỗi điều kiện. Bốn nhóm tương ứng 4^4 lần lấy mẫu có thứ tự và 2^4 cấu hình dấu. Mức độc lập giữa bốn nhóm vẫn là giả định. Với bốn nhóm, p hai phía nhỏ nhất trong trường hợp thuận lợi là 0.125.

| So sánh: aspect-aware trừ | Chỉ số | Chênh, điểm % | CI 95% tám nhiệm vụ | p tám nhiệm vụ | CI 95% bốn nhóm nguồn | p bốn nhóm |
|---|---|---:|---:|---:|---:|---:|
| Full extracted text | Đúng duy nhất | −2.08 | [−16.67, 14.58] | 1.000 | [−18.75, 16.67] | 1.000 |
| Full extracted text | Ready | −6.25 | [−22.92, 10.42] | 0.65625 | [−25.00, 14.58] | 0.750 |
| No retrieved context | Đúng duy nhất | −4.17 | [−18.75, 10.42] | 0.81250 | [−18.75, 10.42] | 0.750 |
| No retrieved context | Ready | −4.17 | [−22.92, 12.50] | 0.875 | [−29.17, 12.50] | 1.000 |
| BM25 | Đúng duy nhất | −2.08 | [−14.58, 12.50] | 1.000 | [−6.25, 0.00] | 1.000 |
| BM25 | Ready | −14.58 | [−27.08, −2.08] | 0.125 | [−25.00, 0.00] | 0.250 |

Khoảng bootstrap và phép lật dấu có phân phối quy chiếu khác nhau. Khoảng cấp nhiệm vụ nằm dưới 0 cùng với p = 0.125 có thể cùng xuất hiện. Không diễn giải đó là lợi thế có ý nghĩa thống kê. Với BM25, vector chênh readiness ở bốn nhóm là −3, −3, +1, −2 câu. Đề nghị giữ 31/48 so với 24/48 như con số mô tả và ghi trường hợp độ nhạy theo nhóm nguồn ngay cạnh Bảng 3. Sửa tiêu đề cột Bảng 2 thành “Correct and unique” và dùng “95% CI” thay cho “95%”. Giữ xác suất kiểm định đủ chữ số hoặc quy ước làm tròn nhất quán.

**Mẫu số ghép cặp.** Tập đầy đủ hai phía theo đơn vị nhiệm vụ × mô hình gồm 16 cặp kế hoạch. No retrieved context so với aspect-aware bỏ Gemini/Bernoulli, còn 15 × 3 = 45. Hai bên đúng duy nhất 36/45, ready 25/45 và 24/45. BM25 so với aspect-aware bỏ Gemini/Bernoulli và Gemini/BCNF, còn 14 × 3 = 42. Hai bên đúng duy nhất 34/42, ready 29/42 và 24/42. Toàn văn so với aspect-aware cũng còn 42, nhưng bỏ Gemini/Bayes và Gemini/Bernoulli. Ready 26/42 và 22/42. Đây là độ nhạy trên các lượt hoàn tất ở cả hai phía, không ghép từng vị trí sinh như một câu tương đương và không thay mẫu số kế hoạch 48. Việc bỏ lượt lỗi có thể thay đổi tập nhiệm vụ được đại diện.

### 3.2 Mức độ bảo vệ được từng RQ

- **RQ1, độ giữ dữ kiện.** Bảng 5 cho thấy thứ hạng phụ thuộc ngân sách. Trong 18 dữ kiện xác nhận trên phiếu 1, aspect-aware có 9 so với BM25 8 ở 192 token. Ở 256 token, MMR 13, BM25 12, aspect-aware 10. Không áp trần token chung, BM25 13, MMR 14 và aspect-aware 10. So sánh mô tả trên tám truy vấn của cùng pool, không ngoại suy khả năng tìm bằng chứng trong corpus mở.
- **RQ2, chất lượng.** Full, no-context và aspect-aware có các khoảng bất định lớn. Các kết quả 36/45 và 36/45 không chứng minh tương đương. Hai điều kiện vẫn chia sẻ chủ đề và prompt viết câu, nên tri thức đã học là giải thích khả dĩ chưa được thiết kế kiểm chứng. Cache-aside, 3NF và RabbitMQ là ba nhiệm vụ BM25 giữ nhiều dữ kiện hơn, đồng thời đóng góp 5/7 câu ready tăng ở phiếu 1. Mức đo căn cứ ở cấp nhiệm vụ, độ dài ngữ cảnh khác nhau, một lượt sinh mỗi tổ hợp và readiness nhạy theo phiếu. Chưa đủ cơ sở gán chênh lệch cho việc thiếu chính một đoạn.
- **RQ3, token và chi phí.** Các phép tính §§4.3, 5.5 tái lập. Cắt token so với toàn văn là kết quả rõ ở sáu nhiệm vụ có dữ liệu ghép đủ. Lợi ích chi phí trên mỗi câu hữu dụng phụ thuộc mẫu số readiness. BM25 rẻ hơn theo chỉ số này cho GPT trong phiếu 1, dù tổng chi phí cao hơn nhẹ. Không so sánh giá hai mô hình bằng $0 free tier.
- **RQ4, căn cứ và sàng lọc.** So khớp trích dẫn hỗ trợ truy vết. Một trích dẫn khớp vẫn có thể mâu thuẫn hoặc chỉ liên quan. Với năm lỗi đã phân xử, quy tắc không có bằng chứng cải thiện so với chuẩn ngẫu nhiên dùng cùng số lượng loại. Phạm vi là evidence prompting, không phải toàn bộ 288 yêu cầu.

## 4. Kiểm toán truy hồi, căn cứ và công thức

| Thành phần | Đối chiếu với hồ sơ | Điểm nên bổ sung |
|---|---|---|
| Hashed cosine | count vector 256 chiều, lowercase Locale.ROOT, phân tách theo ký tự ngoài nhóm chữ/số, Java String.hashCode với floorMod, chuẩn hóa L2. | “Units” trong §3.2 nên nói rõ tokenizer của vector khác bước phân đoạn theo khoảng trắng. NFC được dùng ở BM25/aspect-aware, không nên gán chung cho hashed cosine. |
| BM25 | NFC, lowercase, token chữ/số, từ truy vấn duy nhất, IDF log(1 + …), k1 = 1.2, b = 0.75, xếp hòa theo chỉ số đoạn. | Ghi corpus IDF là các đoạn trong phạm vi học liệu của nhiệm vụ. |
| Aspect-aware | NFC giữ dấu, unigram/bigram, TF log và IDF làm trơn, L2, tối đa 20 khía cạnh, tách tại dấu chấm phẩy ASCII/toàn chiều hoặc xuống dòng. R > 0, U > 0, chọn tối đa k, xử lý hòa theo thứ tự văn bản. | Phương trình (1)–(2) và ví dụ U = 0.35 đúng. Nêu tham số 0.75/0.25/0.25 là cấu hình thử, không tuyên bố tối ưu. Hai truy vấn cache-aside và RabbitMQ kết thúc sau một đoạn. |
| MMR | λ = 0.8, toàn truy vấn, biểu diễn TF–IDF cùng họ đặc trưng với aspect-aware, đánh giá chỉ trên truy hồi. | Ghi cách chọn ứng viên và chặn ở tối đa hai đoạn. |
| BGE-M3 | BAAI/bge-m3 snapshot 5617a9f61b028005a4858fdac845db406aefb181, pooling CLS chuẩn hóa, Transformers 4.57.6, PyTorch 2.13.0+cpu. | Đánh giá vector dense, không phải đầy đủ ba chế độ của BGE-M3. Chưa chạy sinh với cấu hình này. |
| RRF | Hai thứ hạng BM25 và dense, rank bắt đầu từ 1, k = 60, tổng hai nghịch đảo, hòa theo chỉ số đoạn. | Thêm k = 60 và không gộp với điều kiện sinh. |
| Cắt đoạn và trần token | Đối chứng dùng 100/15, top-k 2. Replay 128/192/256 dùng cùng tokenizer BGE-M3 trên đoạn ghép, không special tokens và không chèn source tags. Replay chỉ xét hai đoạn đã xếp, bỏ qua đoạn không vừa và có thể giữ đoạn xếp sau. | Phân biệt trần của encoder với token prompt từ API, và replay top-2 với tối ưu truy hồi dưới ngân sách. Ghi rõ 350/60 và 500/80 thuộc phạm vi riêng. |

Nhật ký đối chứng có 96 tổ hợp và 48 cấu hình task × condition. Hai bản cấu hình trong bộ nhớ tạm khớp SHA-256 đã lưu ở metadata BGE-M3. Trường trace trong cả 96 lượt khớp tệp cấu hình tương ứng. Tám cặp hashed cosine/evidence có cùng văn bản ngữ cảnh. Prompt chung yêu cầu ba câu, mức MEDIUM, bốn phương án và giải thích bằng tiếng Việt. Nhiệm vụ toán thêm yêu cầu có dữ kiện và công thức. Evidence thêm yêu cầu trích dẫn và lập luận từng phương án. Gemini dùng thinkingBudget 0, cả hai dùng nhiệt độ 0.2 và giới hạn 2,400 token. No retrieved context vẫn nhận chủ đề và các yêu cầu đầu ra. Full extracted text là toàn phần trích xuất **đã chuẩn bị**, với xác suất chỉ trang PDF 8–11 và CSDL trang 103–111. Không gọi các đoạn đó là toàn bộ giáo trình.

**23 reference facts.** Phiếu 1 đánh dấu 18 Có, 4 Một phần (D14, D17, D22, D23), 1 Không tìm thấy (D05). D14/D17 đọc được khi nhìn ảnh PDF nhưng mất bố cục trong bản trích chữ. D22 chỉ xác nhận một thành phần ở BCNF. D23 có phần đầy đủ ngoài trang 103–111. D05 không thấy quan hệ cụ thể trong DOCX chỉ định, dù giáo trình lịch sử bổ sung có thông tin liên quan. “Supported” nên gắn với đúng phiên bản và phạm vi trích xuất dùng cho thí nghiệm. “Partially Supported” là nguồn có một phần nội dung, hoặc văn bản khả dụng cho truy hồi thiếu phần cần thiết. “Not Found” là không thấy trong phạm vi đã tra. Quy tắc giữ dữ kiện là có **ít nhất một** chỉ số đoạn cùng mã neo, có thể chưa chứng minh đủ một chuỗi căn cứ nhiều đoạn. Code không đo chất lượng đáp án trực tiếp. Phiếu 2 có 21/1/1 và phiếu 3 có 20/2/1 theo thứ tự Có/Một phần/Không tìm thấy. Cố định phiên bản nhãn trước khi tính lại Bảng 5. Có thể nêu 13/23 cho BM25 như tỷ lệ trên toàn bộ danh mục tham chiếu, bên cạnh 13/18 trên tập hỗ trợ đủ.

**Bảng 9.** Trong 48 câu evidence, kiểm tra lại bằng đoạn văn gốc đã gửi: 37 có trích dẫn khớp theo chuẩn hóa NFC, khoảng trắng và chữ thường, với tối thiểu 20 ký tự. 42 câu có lập luận không rỗng cho cả bốn lựa chọn. Quy tắc kết hợp cấu trúc, trích dẫn và bốn lập luận giữ 31/48, khớp cờ lưu trong nhật ký. Trong 37 câu khớp chữ, theo phiếu 1 có 17 hỗ trợ khóa, 1 bác bỏ, 19 chưa đủ để kết luận. GPT có 18 khớp và 8 hỗ trợ. Gemini có 19 khớp và 9 hỗ trợ. Năm câu không phân xử được đáp án T034, T035, T036, T071, T209 vẫn nằm trong mẫu số giữ 48. Bốn câu Cần xác minh, T209 Sửa nhiều. Phân tích lỗi dùng 43 câu còn lại, gồm 38 đúng và duy nhất và 5 lỗi. Sàng lọc loại 2/5 lỗi và 12/38 câu đúng. Ba câu NA còn lại cũng bị loại, nên tổng loại 17/48. Chỉ 14/43 tham gia so ngẫu nhiên. Kỳ vọng ngẫu nhiên 14/43 = 32.56% cho mỗi nhóm. Kiểm tra bổ sung với lấy mẫu không hoàn lại cho xác suất bắt ít nhất 2 trong 5 lỗi khi loại ngẫu nhiên 14/43 là 0.5312. Đây là chuẩn tham khảo có điều kiện, không chứng minh hai cách tương đương. Cần gọi cột “Random” là tỷ lệ loại ngẫu nhiên kỳ vọng trên 43 câu và nói rõ 38 câu tốt là đúng và duy nhất, chưa đồng nghĩa sẵn sàng dùng. Mọi khái quát sang các kiểu kiểm chứng khác cần bằng chứng riêng.

**Các trường hợp chuyên môn.** Tính lại ví dụ nhị thức 10 × 0.9³ × 0.1² = 0.0729, và tổ hợp 7 chọn 5 bằng 7 chọn 2. Phản ví dụ f(x,y) = |y| với b > a phù hợp vì tích phân bằng (b−a)|y| và không khả vi tại y = 0. Điều kiện đạo hàm riêng liên tục trên miền chữ nhật là một điều kiện đủ trong ví dụ sửa. Chẩn đoán công thức chỉ gồm tám khối được chọn từ ba tài liệu, PDFBox 2/8 đọc trực tiếp, PyMuPDF 1/8. Không suy tỷ lệ lỗi toàn bộ PDF, kết luận bộ trích nào vượt trội, hay quy trực tiếp lỗi câu giải tích cho phần mềm trích xuất. Ví dụ sự kiện Đồng Khởi cần giữ sai gán chủ thể dù đoạn khớp. Các trường hợp 3NF và RabbitMQ hỗ trợ mô tả cơ chế có thể gây lỗi, không thay thế cho gán lỗi nhân quả từng câu.

Bằng chứng: [bảng replay ngân sách](tables/phase07_fixed_budget_replay.csv), [metadata dense](statistics/phase07_dense_hybrid.json), [dữ kiện tham chiếu](experiments/phase07/evidence_units.json), [probe công thức](statistics/pdf_formula_probe.json), [kiểm tra sàng lọc](scripts/replay_evidence_filters.py).

## 5. Token, chi phí và khả năng tái lập

**GPT.** 48/48 lượt có usage. Tổng input 50,090, output 37,753, cached input ghi 0 trong dữ liệu lưu. Client đặt 0 khi API không trả trường cached, nên bản ghi chuẩn hóa không phân biệt được 0 thực với trường vắng. Không tìm thấy các usage envelope gốc để kiểm riêng trạng thái trường. Theo đơn giá công bố $0.40 input, $0.10 cached input, $1.60 output trên một triệu token, chi phí tính lại là $0.0804408, làm tròn $0.080441. Tỷ lệ giảm tổng full → aspect-aware 53.9455%, CI bootstrap cấp nhiệm vụ [42.9540%, 60.4365%]. Giá/câu GPT theo phiếu 1 lần lượt là $0.0006904, $0.0017359, $0.0008898, $0.0007078, $0.0007995, $0.0011474 cho sáu điều kiện, và $0.0009931 gộp. [Tài liệu giá GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini).

**Gemini.** 46/48 lượt có usage. Tổng input 49,259, output 43,085, cached ghi 0 theo cùng quy ước mặc định. Hai lượt thiếu là HTTP 503 ở Gemini/Bernoulli/aspect-aware và Gemini/BCNF/BM25. Lượt Gemini/Bayes/toàn văn trả mảng rỗng nhưng có usage và được tính trong bảng token. Giá standard tier hiện công bố $0.25 input, $0.025 cached text và $1.50 output gồm thinking trên một triệu token. Áp vào 46 log đã ghi, ước tính phản thực là $0.07694225 trên số log này. Chưa quy ra chi phí trên đủ 48 lượt. Khoản trả free tier $0 theo hồ sơ sử dụng và mức giá công bố, chưa đối chiếu hóa đơn/tài khoản. Không gọi $0.07694225 là số tiền đã trả. [Bảng giá Gemini 3.1 Flash-Lite](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite).

**Ghép log input.** Sáu nhiệm vụ giao nhau có đầu ra và usage ở hai điều kiện của cả hai mô hình: cache-aside, 3NF, BCNF, Đồng Khởi, Tân Trào, RabbitMQ. GPT 23,964 → 2,695, giảm 88.754%. Gemini 24,064 → 2,520, giảm 89.528%. Tổng tám lượt GPT cho phần chi phí và sáu lượt ghép cho phần input không phải cùng tập. Một số token trả về có thể gồm metadata/định dạng prompt khác mô hình. Bảng 7 tái lập đúng và nên ghi rõ 8/8 hoặc 7/8 theo ô có dữ liệu. Evidence có output nhiều hơn hashed cosine, nhưng thay đổi cả prompt và schema nên không tách được chi phí riêng của trích dẫn.

**Dữ liệu vận hành.** Kiểm lại 10 tệp, 83 job, 368 yêu cầu và 340 đầu ra. GPT 264/280 trả về, 263/264 đạt quy tắc vận hành. S07-010 là trường hợp hai phương án trùng sau chuẩn hóa chữ hoa/thường. Gemini 76/88 trả về, **76/76** đạt theo cùng quy tắc vận hành. Con số 75/76 được nêu để kiểm tra không tái lập theo quy tắc và nhật ký của PDF hiện tại. Quy tắc vận hành không đòi MEDIUM và explanation như kiểm tra đối chứng. Kiểm kê 430 mục ngân hàng, 424 nội dung khác biệt chuẩn hóa và ghép multiset 340 + 60 + 3 + 27 là thống kê tồn kho theo hồ sơ, không chứng minh quan hệ một-một với đúng job. Để nguyên giới hạn phạm vi tài khoản quan sát và không đưa 430 vào mẫu số thực nghiệm.

**Tái lập và giấy phép.** [Manifest SHA-256](REPRODUCIBILITY_MANIFEST.json) ghi 112 mục, gồm prompt và cấu hình, JSON ứng viên/usage/trace, workbook và ánh xạ riêng, các bảng, code, model ID và tệp nguồn đi kèm. [Script kiểm toán](scripts/check_final_scientific_audit.py) đọc dữ liệu và in kết quả. Cần Python và openpyxl, có thể đặt biến HAU_AUDIT_CONTEXT_DIR để chỉ vị trí hai bản ngữ cảnh đã băm. Các file dựng bài cũ trỏ vào research/outputs/kiem_chung_709. Vị trí hiện tại ở Kết quả/Giảng viên 1, đã kiểm theo hash. Đề nghị sửa tham số đường dẫn của quy trình dựng sau khi tác giả duyệt, thay vì xem bản dựng hiện tại là một gói hoàn toàn tự chứa. Lưu an toàn hai context JSON và các nguồn phụ thuộc khỏi thư mục tạm. Archive có ứng viên đã parse, usage chuẩn hóa, phiên bản do provider báo và trace. Chưa có toàn bộ response envelopes, chứng từ thanh toán, commit thực thi gốc và khóa dependency hoàn chỉnh. Git HEAD trong manifest là trạng thái kiểm toán. Không suy đoán đó là commit chạy mô hình.

Cả 10 học liệu có trạng thái quyền phân phối chưa xác minh. Tệp Giải tích II 2017 ghi lưu hành nội bộ. DOCX lịch sử có bản cục bộ, chưa xác nhận chủ quyền hoặc quyền phát hành. Link công khai chỉ chứng minh khả năng truy cập nếu mở được. Đề nghị cung cấp metadata, mã băm, mã tính và thống kê tổng hợp theo điều khoản cho phép. Giữ nguyên kiểm soát truy cập toàn văn, đoạn trích, đầu ra tái hiện nội dung học liệu và nhãn có thể nhận diện người chấm. Tác giả xác nhận quyền dữ liệu và đồng ý/đạo đức theo quy định hội nghị trước khi công bố hồ sơ.

## 6. Tài liệu tham khảo, văn phong và hình thức

| Mục | Kết quả |
|---|---|
| [8] UITeduQ | Hồ sơ UIT xác nhận tên, bốn tác giả, năm 2024 và ISBN 978-604-489-446-1. Trang danh mục còn ghi ngày nhập hồ sơ 2025, không đổi năm xuất bản sang 2025. Chưa xác minh DOI, số trang và toàn văn. Giữ câu giới hạn mức tiếp cận. [Danh mục công bố UIT](https://khcn.uit.edu.vn/cbkhcn/loaibai/baibao/3?page=4). |
| [9] Ngọ Văn Sơn và cộng sự | Tạp chí xác nhận DOI 10.59266/houjs.2026.1437, tên tác giả, BM25, CLO/Bloom, chấm chéo LLaMA-3.3-70B và Qwen3-32B, và thử nghiệm 40 câu trong một học phần. Khoảng trống hợp lý của bài đang xét là so sáu điều kiện dưới cùng nhiệm vụ và xét đồng thời căn cứ, khóa đúng duy nhất, readiness và token/chi phí. Không tuyên bố lần đầu dùng BM25/RAG hoặc lần đầu có đánh giá. [Trang bài trên JSHOU](https://jshou.edu.vn/houjs/article/view/1437). |
| [10] Nguyen và Quan | DOI 10.18653/v1/2026.findings-eacl.110 và trang 2098–2119 khớp ACL. Nghiên cứu đánh giá truy hồi tiếng Việt đa miền phục vụ QA, khác với đo chất lượng câu trắc nghiệm và chi phí trên câu hữu dụng. Đóng góp ở thiết kế đo lường thực nghiệm, không phải chứng minh truy hồi mới vượt trội. [ACL Anthology](https://aclanthology.org/2026.findings-eacl.110/). |
| [15] Lịch sử Đảng | PDF và LaTeX cùng chứa Google Docs URL. Trình tra cứu web không xác nhận truy cập được. Bản DOCX dùng trong kiểm toán được định danh bằng mã băm. Thêm phiên bản/phạm vi đoạn Tân Trào, Đồng Khởi và cách yêu cầu truy cập. Không cấp DOI giả hoặc coi giáo trình 2019 là cùng nguồn. |
| [20] OpenAI | URL chính thức, mức $0.40/$0.10/$1.60 khớp. Ghi ngày đối chiếu đơn giá cho nguồn web động. Link trực tiếp ở §5. |
| [21] Google | URL cũ tự chuyển hướng đến Google AI Studio. Có mục đúng model, phân biệt free/standard tier. Nên cập nhật URL đích và ngày tra cứu. Link trực tiếp ở §5. |
| [23] Bùi Xuân Diệu | Bìa tệp dùng trong nghiên cứu xác nhận ấn bản nội bộ 2017 của Viện Toán ứng dụng và Tin học, ĐHBK Hà Nội. Bìa PDF ở URL Giai-tich-22 của trường ghi năm 2009. Hai ấn bản cần được dẫn riêng. Cần ghi trang/mục của định lý minh họa và nơi liên hệ bản 2017. [Ấn bản 2009 trên trang trường](https://fami.hust.edu.vn/wp-content/uploads/Giai-tich-22.pdf). |

**Vị trí đáp án.** Tái tính Bảng 4 từ khóa trả về trước xáo trộn: GPT A/B/C/D = 105/35/3/1 trên 144, Gemini = 43/65/27/0 trên 135. GPT A = 72.92%, Gemini B = 48.15%. Giữ kết quả như mô tả hai cấu hình. Nêu bốn đầu ra Gemini không đạt vẫn được đếm vì có nhãn khóa. Nguồn [22] chứng minh LLM trả lời nhạy với thứ tự phương án trong thiết kế của họ. Không dùng riêng nguồn đó để khẳng định sinh viên tận dụng được quy luật hoặc khả năng xáo trộn làm tăng chất lượng câu. [ACL Anthology, nghiên cứu thứ tự phương án](https://aclanthology.org/2024.findings-naacl.130/).

**LNCS.** File llncs.cls trùng SHA-256 mẫu cục bộ, version mẫu 2.25. PDF một cột, font kiểu Times và math NewTX hiển thị, trang cỡ Letter trùng mẫu cục bộ. Bảng 2–4 trên trang 7, Bảng 7 trên trang 9, Bảng 8–9 trên trang 10. Bảng có caption phía trên và hình có caption phía dưới. Không thấy tràn lề/chồng nhãn trên các trang đã render. Các công thức (1)–(3) hiển thị, mũ của Ĉ có trên ảnh render dù bộ trích text biểu diễn khác. Hình 1–3 có Description trong mã. Hình 3 dùng hai thang ngang và ghi rõ điều đó trong caption. Khoảng trắng cuối trang 6 khá rộng và phần tài liệu tham khảo có URL ngắt dòng. Cần kiểm lại khi biên dịch bản sửa. Chữ/hàng bảng dày ở trang 7 nhưng không tràn vùng nội dung. PDF dùng running heads và đánh số trang do lớp hiện tại giống mẫu cục bộ. Kiểm yêu cầu bản nộp hoặc camera-ready cụ thể trước khi chỉnh, nhất là nơi yêu cầu bỏ số trang và tiêu đề chạy.

Thứ tự tác giả, hai đơn vị, dấu * cạnh Trung Tran, ba email mỗi email một dòng và dòng Corresponding Author đều có trong PDF. Kiểm quyền tương ứng và ORCID với tác giả. Bổ sung Disclosure of Interests do tác giả xác nhận, Funding/Acknowledgments khi có, AI-assistance disclosure theo chính sách nơi nộp, và xác minh điều kiện đạo đức/dữ liệu chấm. Chưa có quy định hội nghị để kết luận 15 trang đạt giới hạn hoặc chế độ ẩn danh phù hợp. [Springer LNCS cho tác giả và biên tập viên](https://link.springer.com/series/558/information-for-authors-and-editors).

## 7. Thứ tự sửa sau khi tác giả phê duyệt

1. **Chốt nguồn gốc ba phiếu.** Gắn xác nhận tác giả/giảng viên với mã băm từng bản. Ghi cách dùng Claude/Codex, thời điểm giảng viên kiểm tra, mức sửa nhãn, và ai xem khóa/nhãn trước. Nếu chưa có hồ sơ, mô tả đúng phiếu lịch sử và trình bày hai phiếu còn lại như đối chứng nhãn. Sửa tóm tắt, §4.2 và hạn chế. Nêu rõ ngoại lệ T148. Giữ bảng chênh readiness theo phiếu thay vì làm phẳng bất đồng.
2. **Chốt thống kê và tập đánh giá.** Giữ 288, 144, 48, 24. Giữ 45/42 ở phân tích ghép cặp có điều kiện, 43 ở phân tích sai của bộ lọc. Bổ sung cụm nhóm nguồn, ghi giả định và nêu tính thăm dò. Sửa nhãn Bảng 2 và 9. Ghi rõ “Có kết luận về tập đáp án” bao gồm trường hợp không có phương án đúng.
3. **Sửa mô tả truy hồi, căn cứ và chi phí.** Thêm tokenizer/IDF của phương pháp, RRF k = 60, snapshot, điều kiện trần, scope ba cấu hình phân đoạn và quy tắc phân loại dữ kiện. Nêu khác biệt giữa match, support và rule. Báo cáo $0 free tier theo hồ sơ và standard-tier trên 46 log, với tình trạng thiếu chỉ số cached gốc. Không trộn dữ liệu sản xuất vào đối chứng 288.
4. **Sửa diễn đạt, tài liệu và kết luận.** Chuẩn hóa `No retrieved context`, `Full extracted text`, `Aspect-aware retrieval` và `Quotation-based evidence screening` đồng bộ trong văn bản, bảng và hình. Tách [9] về CLO/Bloom, [10] về benchmark IR, [8] về tiền lệ MCQ tiếng Việt. Làm rõ [15], [23]. Thu hẹp diễn giải [22] và diagnostic công thức. Đề xuất thay nguyên câu cuối Conclusion bằng: **“The available evidence is insufficient to establish a general advantage for any particular passage selector.”**
5. **Hoàn thiện gói tái lập và hình thức.** Đưa manifest và ngữ cảnh tạm vào kho có kiểm soát, xác nhận quyền chia sẻ từng nguồn, chốt khai báo, rồi mới biên dịch bản mới, so số trang, lề, bảng/hình và nội dung với PDF đã duyệt.

**Nội dung nên giữ:** tiêu đề, thiết kế tám nhiệm vụ/sáu điều kiện/hai mô hình, số liệu kế hoạch 288 và các lỗi API, định nghĩa readiness tổng hợp, tách kiểm tra chuyên môn khỏi cấu trúc, số liệu Bảng 4 và Bảng 7–8 trên đúng phiếu, nguyên tắc không xếp hạng thuật toán toàn cục, phân biệt truy hồi với sinh câu, và các ví dụ lỗi chuyên môn kiểm chứng được. Giữ bố cục LNCS gốc, tên tác giả và thông tin liên hệ đã thống nhất.

**Chưa đủ để xác minh:** provenance người chấm gắn với từng tệp, quyền công bố toàn văn, hóa đơn thực tế và trường cached trong bản provider gốc, commit/môi trường thực thi lịch sử chính xác, nguồn [15] qua liên kết công khai, URL đúng ấn bản 2017 của [23] và thủ tục hội nghị đích. Chưa áp dụng bất kỳ đề xuất nào vào PDF hoặc LaTeX. Chờ tác giả phê duyệt.
