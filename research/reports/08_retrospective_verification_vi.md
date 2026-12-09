# Hiệu lực kiểm tra hậu nghiệm

Áp dụng nhãn cấu trúc từ chính nhật ký lên cùng những câu có kết quả chấm. V1 bỏ sót 5 trong 6 trường hợp sai khóa hoặc không đạt duy nhất ở A. V1 loại một câu A đúng và duy nhất do tiêu chí cấu trúc khác. Với C, V1 bỏ sót cả 8 trường hợp sai khóa hoặc không đạt duy nhất trong 40 câu được rà soát. Đây là kết quả trên các mẫu có nhãn hiện hữu, không đại diện cho độ nhạy của hệ thống trên ngân hàng.

V2 trong A chỉ áp dụng ở điều kiện có yêu cầu căn cứ. Dữ liệu gồm 18/24 trích dẫn khớp ở GPT, 19/24 ở Gemini. Một câu có trích dẫn đúng chữ nhưng gán nhiệm vụ miền Bắc của Đại hội III cho Hội nghị 15. Mẫu có nhãn ngữ nghĩa hiện không đủ để ước lượng hiệu lực V2–V5 trên mọi điều kiện. Hành vi giải lại đã có pilot hai câu Audited. Cần dữ liệu ghép cặp và nhãn tham chiếu khi so sánh phát hiện lỗi và loại nhầm.

[Kết quả hồi cứu](../tables/retrospective_structure_filter.csv)

## Theo dõi trên mẫu mới

Đánh giá V1 trên 20 câu riêng đã giải mù. Cả 20 câu đều được giữ, trong đó ba câu có lỗi về đáp án duy nhất hoặc khả năng trả lời theo nguồn. Bộ lọc cấu trúc phát hiện 0/3 lỗi và không loại nhầm câu nào trong 17 câu có khóa đúng, duy nhất của mẫu này. V0 và V1 có cùng đầu ra trên mẫu vì không có câu lỗi cấu trúc. Phép đo mới chưa cho biết V2–V5 phát hiện bao nhiêu lỗi. [Mẫu giải mù](02_blind_round_20261202_vi.md)

## Phát lại V0–V5 trên cùng tám đầu ra có yêu cầu căn cứ

| Cấu hình offline | Giữ | Giữ nhầm trong hai câu có lỗi khóa hoặc tính duy nhất | Loại trong sáu câu có khóa đúng và duy nhất |
|---|---:|---:|---:|
| V0 · Giữ đầu ra | 8 | 2 | 0 |
| V1 · Cấu trúc | 7 | 1 | 0 |
| V2 · Cấu trúc, khớp chữ, đủ giải thích | 6 | 1 | 1 |
| V3 · V2 và trích dẫn tự chứng minh đáp án | 0 | 0 | 6 |
| V4 · V1 và đối chiếu lời giải riêng | 6 | 0 | 0 |
| V5 · V3 và V4 | 0 | 0 | 6 |

V0–V2 dùng chỉ số trong nhật ký. V3–V5 dùng nhận xét hậu nghiệm của cùng trợ lý AI và bốn phép tính lại. Chỉ tiêu đối chiếu là tính đúng và duy nhất của khóa. V3 yêu cầu trích dẫn tự chứng minh đáp án, nên cả câu toán tự đủ dữ kiện cũng có thể bị loại nếu đoạn trích chỉ xác nhận điều kiện. Từ mục tiêu kiểm trích dẫn, việc loại đó có thể hợp lệ. V4 khớp toàn bộ tám nhãn lịch sử trong mẫu, nhưng đây không phải số đo năng lực của một dịch vụ giải câu tự động hoặc của một người chấm độc lập. Chưa đo độ trễ và chi phí của V3–V5 nếu triển khai production. Chưa thực hiện V4 theo ba nhánh nguồn, không nguồn và đảo thứ tự cho toàn bộ mẫu.

[Đối chiếu theo ID](../tables/phase08_paired_filter_replay.csv) · [Nhận xét giải và căn cứ](../experiments/phase08/assisted_filter_annotations.json)
