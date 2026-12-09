# Phase 7. Độ bao phủ dữ kiện trong ngữ cảnh thực nghiệm

Đọc lại học liệu trích xuất dùng trong A và gắn **23 đơn vị căn cứ** cho tám nhiệm vụ. Mỗi đơn vị là một dữ kiện, điều kiện hoặc quan hệ cần phân biệt khi biên soạn. Có 19 đơn vị được xác nhận với chỉ số đoạn, hai công thức có ký hiệu hoặc thứ tự bị vỡ trong lớp văn bản PDF, hai đơn vị chưa định vị được căn cứ đầy đủ trong lát cắt học liệu. Chỉ số đoạn tính từ 0 và trùng hệ đánh số trong nhật ký API. Cả hai mô hình nhận cùng danh sách đoạn trong từng tổ hợp nhiệm vụ và điều kiện.

| Cấu hình trong A | Đơn vị đã xác nhận được giữ lại |
|---|---:|
| Không ngữ cảnh | 0/19 |
| Toàn văn trong phạm vi trích | 19/19 |
| Cosine trên véc-tơ băm | 9/19 |
| BM25 | 13/19 |
| Truy hồi theo khía cạnh | 10/19 |
| Yêu cầu căn cứ với cosine băm | 9/19 |
| BGE-M3 dày đặc, cosine | 9/19 |
| BM25 + BGE-M3, hợp nhất RRF | 12/19 |

Hai đối chứng mới chạy offline với cùng truy vấn, đoạn ứng viên và top-2. BM25 dùng cho hợp nhất RRF tái hiện đúng hai đoạn trong nhật ký ở 8/8 nhiệm vụ. BGE-M3 dùng mô hình BAAI đã lưu cục bộ, pooling CLS chuẩn hóa L2. Mã hóa 125 đoạn hoặc truy vấn khác nhau trên CPU trong khoảng 170 giây, số token lớn nhất trong một đầu vào là 206. Đây là thời gian xử lý cả lô, không phải độ trễ online. Hệ số làm trơn RRF đặt trước bằng 60. [Thẻ BGE-M3](https://huggingface.co/BAAI/bge-m3) · [Công trình RRF](https://doi.org/10.1145/1571941.1572114)

Mẫu này ghi nhận BM25 giữ được nhiều đơn vị đã gắn nhãn hơn bộ chọn theo khía cạnh. Chênh lệch 3/19 chỉ mô tả tám nhiệm vụ và các đơn vị đã chú giải. Không dùng số liệu này để ước lượng Recall@k cho mọi đoạn liên quan hoặc suy ra mức chính xác của câu hỏi. Người gắn nhãn là trợ lý AI có đọc nguồn và có biết thiết kế thí nghiệm. Cần một lượt gắn nhãn độc lập, ghép ngân sách token và kiểm tra độ đầy đủ của đoạn nhãn trước khi so sánh suy rộng.

Một đoạn hỏng công thức có thể vẫn đạt điểm từ vựng cao. Nhiệm vụ Bernoulli là ví dụ: có thể xác nhận điều kiện độc lập và xác suất thành công cố định, trong khi biểu thức số mũ và hệ số tổ hợp không giữ được thứ tự trong văn bản trích. Trường hợp này báo riêng là vấn đề trích xuất. Với câu hỏi Đồng Khởi, lát cắt nguồn có căn cứ để phân biệt Hội nghị 15 và Đại hội III nhưng chưa định vị được căn cứ đầy đủ để hỏi trực tiếp quan hệ với Bến Tre. Cần giải quyết nguồn trước khi quy trách nhiệm cho bộ truy hồi.

[Đơn vị căn cứ](../experiments/phase07/evidence_units.json) · [Kết quả từng nhiệm vụ](../tables/phase07_evidence_coverage.csv) · [Kết quả BGE-M3 và RRF](../tables/phase07_dense_hybrid.csv) · [Cấu hình chạy](../statistics/phase07_dense_hybrid.json)

## Đối sánh dưới cùng trần token

Tái sử dụng danh sách tối đa hai đoạn đã xếp hạng. Xét theo thứ tự điểm, chỉ thêm nguyên đoạn khi chuỗi nối không vượt trần 128, 192 hoặc 256 token của tokenizer BGE-M3. Trần chỉ áp cho chữ của đoạn, không tính prompt cố định hay nhãn đoạn. Không xếp hạng lại và không cắt một phần đoạn. Phương pháp có thể sử dụng ít hơn trần. So sánh này có cùng giới hạn trên, còn token thực nạp có thể khác.

| Cấu hình | 128 | 192 | 256 |
|---|---:|---:|---:|
| BM25 | 7/19 | 8/19 | 12/19 |
| Theo khía cạnh | 6/19 | 9/19 | 10/19 |
| BM25 + BGE-M3 | 7/19 | 8/19 | 12/19 |
| MMR | 7/19 | 8/19 | 13/19 |
| BGE-M3 | 6/19 | 7/19 | 9/19 |
| Cosine véc-tơ băm | 4/19 | 5/19 | 9/19 |

Thứ hạng thay đổi theo trần. Ở 192 token, theo khía cạnh giữ nhiều hơn BM25 một đơn vị và dùng trung bình 134 token so với 126,875. Ở 256 token, MMR giữ nhiều nhất trong mẫu. Số liệu yêu cầu xác nhận độc lập các neo căn cứ trước khi áp cho tập mở rộng.

[Bảng theo nhiệm vụ](../tables/phase07_fixed_budget_replay.csv) · [Hình vector](../figures/phase07_fixed_token_budget.pdf)
