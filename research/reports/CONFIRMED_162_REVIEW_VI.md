# Báo cáo kiểm tra trước khi cập nhật bài báo · Phiếu tổng hợp 162/288

**Phạm vi.** Tác giả xác nhận ba giảng viên kiểm tra các phiếu riêng, một giảng viên tổng hợp, sau đó tác giả và cộng sự xác nhận lại. Kết quả dưới đây lấy nhãn cuối từ [Giang_vien_4_Cham_tong_hop.xlsx](<../Kết quả/Giang_vien_4_Cham_tong_hop.xlsx>), SHA-256 `6e310f9ea03486d4ea1e11b6800a17c1eec6e0f552f2c26284e99eee338fa5af`. Ba phiếu nguồn được dùng để kiểm tra việc tổng hợp và tính độ đồng thuận. Các số chất lượng của phiếu lịch sử không tham gia số liệu đề xuất cho bản thảo mới. Việc nhóm xác nhận kết quả không mặc nhiên có nghĩa chấm mù. Phiếu phát hành vẫn có ngoại lệ T148 hiển thị chữ “nhãn gốc”, và các mục chưa phân xử vẫn mang trạng thái tương ứng trong bản chốt.

**Các mẫu số.** Thí nghiệm đối chứng có 288 câu yêu cầu sinh, 279 trả về, 275 đạt cấu trúc, 271 có kết luận về tập đáp án, 247 có khóa đúng, 237 có khóa đúng và duy nhất. Phiếu gắn nhãn *Dùng ngay* cho 165 câu. Ba câu T040, T147 và T196 có khóa gốc khác phương án đã thống nhất, nên chỉ **162/288 (56,25%)** đạt Ready-to-use, tương đương **162/279 (58,06%)** trên đầu ra. Có 13 câu thực nghiệm cần xác minh, trong đó 8 chưa chốt tập đáp án. Phần vận hành phân tích riêng **430 mục**: 418 có kết luận về tập đáp án, 401 khóa đúng, 390 khóa đúng và duy nhất theo phép đo dành cho câu chọn một, 297 đạt Ready-to-use theo loại câu và 32 cần xác minh. Không cộng các chỉ số chất lượng từ hai tập để so thuật toán.

## 1. Kiểm toán thống kê · Đã tính lại

Bốn nhóm ghép cặp là lịch sử (Tân Trào và Đồng Khởi), ghi chú kỹ thuật (cache-aside và RabbitMQ), xác suất (Bayes và Bernoulli), CSDL (3NF và BCNF). Trong mỗi điều kiện, mỗi nhóm có 2 nhiệm vụ × 2 mô hình × 3 yêu cầu = 12 câu kế hoạch. Các lượt thiếu đầu ra được giữ trong mẫu số 48 khi so theo kế hoạch. Bootstrap percentile 95% duyệt 4⁴ lượt lấy mẫu nhóm có thứ tự qua trọng số multiset. Sign-flip hai phía duyệt đúng 2⁴ cấu hình dấu, dùng trị tuyệt đối của tổng chênh lệch và đếm cả trường hợp bằng thống kê quan sát. Hai cách tính đều giữ ghép cặp. Kết quả theo tám nhiệm vụ được đối chiếu bằng cùng quy tắc với 8⁸ lượt bootstrap và 2⁸ cấu hình dấu.

| Aspect-aware trừ điều kiện đối chiếu | Chỉ số | Chênh, điểm % | CI 95% bốn nhóm | p bốn nhóm | CI 95% tám nhiệm vụ | p tám nhiệm vụ |
|---|---|---:|---:|---:|---:|---:|
| Full extracted text | Đúng và duy nhất | −4,17 | [−18,75 đến 10,42] | 0,750 | [−18,75 đến 14,58] | 0,81250 |
| Full extracted text | Ready-to-use | −8,33 | [−33,33 đến 16,67] | 0,750 | [−29,17 đến 12,50] | 0,58594 |
| No retrieved context | Đúng và duy nhất | −4,17 | [−20,83 đến 14,58] | 1,000 | [−22,92 đến 16,67] | 0,875 |
| No retrieved context | Ready-to-use | 0,00 | [−20,83 đến 16,67] | 1,000 | [−16,67 đến 14,58] | 1,000 |
| BM25 | Đúng và duy nhất | −2,08 | [−6,25 đến 0,00] | 1,000 | [−14,58 đến 10,42] | 1,000 |
| BM25 | Ready-to-use | −14,58 | [−25,00 đến 0,00] | 0,250 | [−27,08 đến −2,08] | 0,125 |

| Điều kiện | Đúng và duy nhất /48 | Ready-to-use /48 | CI 95% bốn nhóm của Ready-to-use |
|---|---:|---:|---:|
| No retrieved context | 40 | 24 | 37,50% đến 62,50% |
| Full extracted text | 40 | 28 | 35,42% đến 81,25% |
| Hashed cosine | 41 | 29 | 45,83% đến 81,25% |
| BM25 | 39 | 31 | 41,67% đến 87,50% |
| Aspect-aware retrieval | 38 | 24 | 33,33% đến 62,50% |
| Evidence prompting | 39 | 26 | 20,83% đến 87,50% |

Theo mô hình, GPT **79/144** và Gemini **83/144** đạt Ready-to-use. Phân tích cặp có đầu ra đủ ở cả hai phía: BM25–aspect-aware có 42 câu mỗi phía, đúng duy nhất 36–36 và Ready-to-use 29–24. No retrieved context–aspect-aware có 45 câu mỗi phía, đúng duy nhất 37–38 và Ready-to-use 23–24. Full extracted text–aspect-aware có 42 câu mỗi phía, đúng duy nhất 37–35 và Ready-to-use 27–22. Các nhóm complete-case có mẫu số riêng và không thay thế phân tích kế hoạch.

Bốn nhóm là số cụm nhỏ. Các p-value là thăm dò, chưa hiệu chỉnh nhiều so sánh. Sign-flip giả định dấu của các chênh lệch nhóm có thể hoán đổi dưới giả thuyết không. BM25 có **31/48 so với 24/48** trên tập này. Phân tích theo nguồn không chứng minh ưu thế chung. Hai điều kiện no retrieved context và aspect-aware cùng **24/48 Ready-to-use** cũng chưa đủ để kết luận tương đương. Ba phiếu nguồn đồng thuận tuyệt đối về tập đáp án ở **625/709 câu**, còn về Ready-to-use nhị phân sau kiểm tra điều kiện thì **469/709**. Có thể báo sự khác biệt này để giải thích giá trị của bước tổng hợp.

## 2. Kiểm tra Retrieval · Đã đối chiếu mã, ngữ cảnh và prompt

| Thành phần | Cấu hình đề xuất ghi vào bài |
|---|---|
| Chia đoạn | Đối chứng dùng 100 đơn vị phân tách theo khoảng trắng, chồng lấp 15, bước 85, tối đa 2 đoạn. Trần 128/192/256 dùng tokenizer BGE-M3 của cùng snapshot và đếm phần văn bản ghép, không tính source tags hay special tokens. |
| Hashed cosine | Chữ thường Locale.ROOT, phân tách ngoài nhóm chữ/số, đếm unigram vào 256 chiều bằng Java String.hashCode và floorMod, chuẩn hóa L2, xếp theo cosine. Giải hòa bằng chỉ số đoạn. |
| BM25 | NFC, chữ thường, token chữ/số, từ truy vấn duy nhất, k₁ = 1,2, b = 0,75, IDF log(1 + …) tính trên các đoạn của nguồn đang xét. |
| Aspect-aware TF–IDF | NFC giữ dấu, unigram và bigram liền kề. TF = 1 + ln(tf), IDF = 1 + ln((N+1)/(df+1)), chuẩn hóa L2. Tách tối đa 20 khía cạnh bằng dấu chấm phẩy hoặc xuống dòng. Hàm tiện ích 0,75G + 0,25R − 0,25D. Chỉ chọn khi R và U dương. Cache-aside và RabbitMQ dừng sau một đoạn. |
| MMR | λ = 0,8 trên biểu diễn TF–IDF, so sánh truy hồi, giới hạn tối đa 2 đoạn. |
| BGE-M3 và RRF | BAAI/bge-m3 snapshot `5617a9f61b028005a4858fdac845db406aefb181`, dùng vector dense CLS chuẩn hóa L2, xếp hạng cosine. RRF hợp nhất thứ hạng BM25 và dense với k = 60, rank bắt đầu từ 1. Hai baseline này chỉ đánh giá truy hồi. |
| Prompt và mô hình | Cùng nhiệm vụ, cấp MEDIUM, 3 câu/lượt, nhiệt độ 0,2, giới hạn đầu ra 2.400 token. Yêu cầu toán thêm dữ kiện và công thức. Evidence prompting dùng đúng đoạn của hashed cosine, thêm trích dẫn và lập luận cho bốn phương án. Snapshot GPT được báo là `gpt-4.1-mini-2025-04-14`, Gemini báo `gemini-3.1-flash-lite` với thinkingBudget = 0. |

Cấu hình 350/60 trên mười học liệu là phân tích phân đoạn bổ sung. Trung vị một đoạn và 350 đơn vị thuộc phương pháp theo khía cạnh ở phân tích đó. Mặc định 500/80 của dịch vụ thuộc ngữ cảnh triển khai. Không dùng các giá trị này thay thông số đối chứng 100/15. Về BGE-M3, chỉ mô tả chế độ đã dùng trong phép thử. [Bài BGE-M3 tại ACL Anthology](https://aclanthology.org/2024.findings-acl.137/) và [model card](https://huggingface.co/BAAI/bge-m3).

**Kết quả truy hồi theo phiếu mới.** Phiếu chốt có 19 dữ kiện *Có*, 3 *Một phần*, 1 *Không tìm thấy*. Với mẫu số 19 và không áp trần token chung, hashed cosine giữ 9, BM25 giữ 13, aspect-aware giữ 10, MMR giữ 14, BGE-M3 giữ 9 và RRF giữ 12. Với trần 192, aspect-aware giữ 9 so với BM25 giữ 8. Với trần 256, MMR giữ 13, BM25 giữ 12 và aspect-aware giữ 10. D22 là mục chuyển từ *Một phần* sang *Có*. Trang PDF 109–110 xác nhận NV_ĐĐ ở BCNF và phép nối sinh bộ giả nhưng chưa xác nhận rõ NV_DA1 cũng ở BCNF. Giữ nhãn đã xác nhận trong phép tính chính. Nếu xem D22 là *Một phần* ở phép kiểm độ nhạy, mẫu số là 18. Các tử số của sáu bộ chọn vẫn giữ nguyên ở cả ba trần và điều kiện không trần. Chỉ full extracted text đổi từ 19 sang 18.

**Căn cứ và sàng lọc.** Chương trình kiểm lại theo đoạn đã gửi xác nhận 37/48 trích dẫn khớp chữ và bộ lọc giữ 31/48 câu. Trong 37 trích dẫn khớp, phiếu tổng hợp ghi 20 hỗ trợ khóa, 2 bác bỏ, 14 không đủ và 1 chưa phân xử. Có 45/48 câu evidence có kết luận tập đáp án. Trong 45 câu, 39 đúng duy nhất và 6 có lỗi. Quy tắc loại 2/6 lỗi và loại nhầm 12/39 câu đúng duy nhất. Chuẩn tham khảo ngẫu nhiên cùng số loại là 14/45, khoảng 31,11% cho mỗi nhóm. Chưa có cơ sở kết luận sàng lọc có hiệu quả vượt chuẩn này.

## 3. Chi phí API · Tính lại được, chưa có chứng từ đối chiếu

| Nhà cung cấp | Có usage | Input | Output | Cached ghi trong log | Kết quả tính |
|---|---:|---:|---:|---:|---:|
| GPT | 48/48 | 50.090 | 37.753 | 0 | **0,0804408 USD** theo giá GPT-4.1 mini, làm tròn 0,080441 USD |
| Gemini | 46/48 | 49.259 | 43.085 | 0 | **0,07694225 USD** nếu áp giá standard tier cho 46 log hiện có |

GPT áp giá 0,40 / 0,10 / 1,60 USD trên một triệu token input thường / cached input / output. Gemini áp 0,25 / 0,025 / 1,50 USD trên một triệu token text input / cached text / output gồm thinking nếu có. Client điền 0 khi trường cached không xuất hiện, nên archived data không phân biệt giá trị 0 do API trả với trường bị thiếu. Hai lượt Gemini thiếu usage là BCNF–BM25 và Bernoulli–aspect-aware, cả hai HTTP 503. Lượt Bayes–full extracted text trả rỗng nhưng có 4.490 input và 941 output, vẫn tính vào usage. [Giá GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini), [OpenAI Prompt Caching](https://developers.openai.com/api/docs/guides/prompt-caching), [giá Gemini 3.1 Flash-Lite](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite).

Chưa tìm thấy hóa đơn hoặc báo cáo thanh toán gắn với 96 lượt. Nếu tài khoản Gemini thực hiện các lượt đó trong free tier theo hồ sơ dự án, 0 USD là khoản áp theo điều kiện lịch sử do tác giả cung cấp. 0,07694225 USD là ước tính phản thực trên usage ghi được, chưa phải khoản đã trả. Tương tự, 0,0804408 USD là phép ước tính theo đơn giá, chưa đối chứng hóa đơn OpenAI.

Trên sáu nhiệm vụ có cả đầu ra và usage ở hai điều kiện cho cả hai mô hình, aspect-aware giảm input **88,75% GPT** và **89,53% Gemini** so với toàn văn trích xuất. Trên tám nhiệm vụ của GPT có usage, chi phí ước tính giảm **53,95%**, CI bootstrap cấp nhiệm vụ 42,95% đến 60,44%. Phép tính GPT tổng dùng **79 câu Ready-to-use**, ra **0,00101824 USD/câu**. Theo điều kiện, BM25 là **0,00070776 USD/câu**, aspect-aware là **0,00079948 USD/câu**. Đây là chi phí sinh trên số câu đạt điều kiện, chưa tính công rà soát, lưu trữ và hạ tầng.

## 4. Tái lập · Đã đóng gói và chạy thử độc lập

[README gói tái lập](../reproducibility_162/README.md) chỉ rõ lệnh chạy, mẫu số và ranh giới giữa nhãn cuối với cờ cơ học lịch sử. [Manifest](../reproducibility_162/manifest.json) chứa SHA-256 của 45 tệp. [Kết quả JSON](../reproducibility_162/results_confirmed_162.json) chứa số liệu theo điều kiện, CI, p-value, các mã đang xác minh, token, chi phí và độ nhạy D22. Gói chứa bản chụp các phiếu, prompt đã dựng lại từ client, hai JSON ngữ cảnh, hai JSON nhật ký API đã chuẩn hóa, mã tính và các bảng truy hồi làm đầu vào.

Đã kiểm mã băm của 45 tệp và chạy Python từ thư mục gói với đường dẫn TEMP giả, không đọc ngữ cảnh bên ngoài gói. JSON tính được khớp toàn bộ với JSON bàn giao. Phép chạy chưa tái lập trực tiếp đáp án của các API từ mô hình, và không yêu cầu lần gọi mới. Các giới hạn còn lại gồm response envelopes đầy đủ, xác thực thanh toán, trạng thái cache thô, commit gốc lúc sinh và quyền công bố nội dung chấm/ngữ cảnh. Gói chứa đoạn học liệu và khóa đáp án, dành cho lưu nội bộ. Có thể công bố bảng tổng hợp, cấu hình đã lược bỏ nội dung có hạn chế và mã tính sau khi tác giả rà quyền.

## 5. Nguồn tài liệu · Đã xác minh theo mức bằng chứng

| Tài liệu | Kết quả và cách xử lý |
|---|---|
| [8] UITeduQ | Danh mục trường xác nhận tên bài, bốn tác giả, năm 2024 và ISBN 978-604-489-446-1. Chưa tìm thấy bản toàn văn hoặc DOI từ nguồn chính thức. Dùng để ghi nhận tiền lệ về sinh MCQ tiếng Việt bằng LLM/RAG. [Danh mục UIT](https://khcn.uit.edu.vn/cbkhcn/loaibai/baibao/3?page=4). |
| [15] Lịch sử Đảng | Công cụ web chưa mở được Google Docs để xác nhận khả năng truy cập và phiên bản đang trực tuyến. Bản DOCX người dùng để ở Phiếu trùng SHA-256 với bản nguồn lưu khi chuẩn bị thí nghiệm. Trích dẫn nên ghi bản theo chủ đề Tân Trào/Đồng Khởi, định danh tệp và điều kiện truy cập. [Liên kết học liệu do tác giả cung cấp](https://docs.google.com/document/d/1HCNvzdHVpwAbIV0CBTaBh2jXPLzxP97A/edit). |
| [20] và [21] | Giá và đối tượng tính tiền khớp tài liệu chính thức. Link Google cũ chuyển hướng sang AI Studio. Bổ sung ngày đối chiếu giá vì nội dung trang giá thay đổi. [OpenAI](https://developers.openai.com/api/docs/models/gpt-4.1-mini) và [Google AI Studio](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite). |
| [23] Bùi Xuân Diệu | Tệp 173 trang dùng trong bài có bìa **2017**, cập nhật 28/8/2017 và ghi *lưu hành nội bộ*. URL trên website khoa mở ra bản **2009, 115 trang**. Ghi đúng bản 2017 với tên tài liệu và vị trí định lý, không thay URL 2009 cho bản 2017. [Bản 2009 trên trang trường](https://fami.hust.edu.vn/wp-content/uploads/Giai-tich-22.pdf). |

Danh mục nội bộ ghi quyền phân phối chưa xác minh cho cả mười tệp. Điều kiện gói nội bộ áp dụng cả DOCX lịch sử, các bản giáo trình in và các đoạn trích trong prompt. Các quyền cần xác nhận trước khi chia sẻ bao gồm phân phối lại toàn văn, đăng đoạn trích kèm prompt và cung cấp workbook chi tiết có nội dung câu hỏi hoặc thông tin người đánh giá.

## 6. Nội dung và hình thức · Đề xuất để tác giả duyệt

- **Phương pháp đánh giá.** Thay phần mô tả nguồn nhãn lịch sử bằng quy trình đã được tác giả xác nhận. Có thể diễn đạt: “Three instructors reviewed the items separately. A fourth instructor consolidated the three assessments using a two-of-three agreement rule. The research team verified the consolidated records, retaining an unresolved label when a decision could not be established.” Phân biệt nhãn *recommended for immediate use* với Ready-to-use còn đòi cấu trúc, đáp án đúng và duy nhất với câu chọn một, và dữ kiện đầy đủ. Nêu ngoại lệ T148 khi mô tả việc che thông tin.
- **Tóm tắt và kết quả.** Dẫn mạch 288 yêu cầu, 279 trả về và 162 đạt Ready-to-use. Cập nhật đồng bộ số 271/247/237 trong phần chất lượng, các bảng theo điều kiện, 37/20 ở phần căn cứ và mẫu số 45 của sàng lọc. Bỏ so sánh hai vòng dựa trên phiếu cũ khỏi kết luận chất lượng chính. Giữ 430 mục trong phần vận hành.
- **Related Work.** [8] là tiền lệ cùng bài toán. [9] tập trung vào CLO/Bloom, BM25 và chấm chéo LLM trên một học phần. [10] đo truy hồi tiếng Việt đa miền phục vụ QA. Phần riêng có thể bảo vệ của bài này là đo đồng thời độ giữ bằng chứng, chất lượng item và chi phí dưới cùng thiết kế nhiệm vụ, sau đó đối chiếu đánh giá của giảng viên. Chưa đủ bằng chứng để tuyên bố mới tuyệt đối hoặc tốt hơn toàn diện. [Bài [9] tại JSHOU](https://jshou.edu.vn/houjs/article/view/1437) và [bài [10] tại ACL Anthology](https://aclanthology.org/2026.findings-eacl.110/).
- **Discussion và Conclusion.** Phát biểu BM25 hơn aspect-aware bảy câu trong mẫu, chi phí trên câu đạt thấp hơn với GPT, và kết quả phụ thuộc mục tiêu. Hai phương pháp giữ số dữ kiện khác nhau ở một số nhiệm vụ nhưng chưa chứng minh nguyên nhân của từng lỗi. Kết thúc bằng câu tác giả đã chỉ định: “The available evidence is insufficient to establish a general advantage for any particular passage selector.”
- **Thuật ngữ.** Dùng nhất quán *No retrieved context*, *Full extracted text*, *Aspect-aware retrieval*, *Quotation-based evidence screening* và *Correct and unique*. Giữ *Evidence prompting* cho điều kiện sinh. Dùng *full extracted text* để chỉ phạm vi văn bản trích xuất đã chuẩn bị, không gán là nguyên giáo trình.
- **LNCS và khai báo.** Mẫu nội bộ 2.25 đã đối chiếu trong kiểm toán trước. Khi được duyệt, biên dịch bản mới để kiểm lề, bảng, thể hiện công thức, page count, caption và liên kết. Cần tác giả xác nhận Disclosure of Interests, tài trợ nếu có, mức AI hỗ trợ phương pháp và biên tập, và điều kiện truy cập dữ liệu. Hội nghị đích chưa được chỉ định, nên giới hạn trang và chính sách ẩn danh vẫn cần đối chiếu riêng. [Hướng dẫn LNCS](https://link.springer.com/series/558/information-for-authors-and-editors) và [hướng dẫn Springer Nature về AI](https://group.springernature.com/gp/group/ai/ai-guidance-for-researchers-editors-reviewers).

**Trạng thái bàn giao.** Đã tạo số liệu và gói đối chiếu mới. Mã băm của PDF tải từ Overleaf, bản PDF dựng cục bộ và main.tex giữ nguyên từ lần kiểm toán trước. Chưa cập nhật bản thảo, chờ tác giả duyệt nội dung báo cáo.
