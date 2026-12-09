# Chi phí và độ trễ từ nhật ký đối chứng

Tính lại theo số token ghi nhận từ API. Tổng chi phí văn bản ước tính cho GPT-4.1 mini là **0,0804408 USD**. Mức giá lịch sử áp dụng cho một triệu token là 0,40 USD với đầu vào thường, 0,10 USD với đầu vào lưu đệm và 1,60 USD với đầu ra. Cơ sở tính là phần usage đã ghi nhận. Chưa đối chiếu hóa đơn hoặc phần token sử dụng nhưng không được ghi trong lượt lỗi. Giá này không suy ra chi phí Gemini.

| So sánh trong GPT | Mức giảm tổng cộng | Khoảng phân vị bootstrap 95% thăm dò |
|---|---:|---:|
| Token đầu vào, toàn văn sang truy hồi theo khía cạnh | 89,0% | 85,1 đến 90,7% |
| Chi phí ước tính, toàn văn sang truy hồi theo khía cạnh | 53,9% | 43,2 đến 60,4% |
| Chi phí ước tính, BM25 sang truy hồi theo khía cạnh | 2,1% | −3,2 đến 7,6% |

Lấy mẫu lại theo tám nhiệm vụ ghép cặp, 10.000 lần, seed 38671. Đây là phân tích độ nhạy trên tám nhiệm vụ quan sát. Một lần chạy mỗi điều kiện chưa cho phép tách biến thiên khi mô hình lấy mẫu lại. Khoảng so với BM25 bao gồm 0. Cần dùng thêm thiết kế ghép ngân sách để đánh giá hiệu quả của chính hàm chọn đoạn.

[Bảng theo mô hình và điều kiện](../tables/comparison_cost_and_latency.csv) ghi mean, SD, median, IQR, min, max và chi phí theo câu yêu cầu, câu trả về và câu đạt cấu trúc. Thời gian là thời gian chờ được ghi, có thể gồm thử lại. Chi phí trên câu đúng và câu ACCEPT còn thiếu đánh giá chuyên môn tương ứng với từng lượt trong A.

[Script](../scripts/analyze_retained_usage.py) · [Kết quả ghép cặp](../statistics/paired_usage_effects.json)
# Chi phí bổ sung theo chất lượng khóa

Trong 24 ứng viên GPT ở điều kiện yêu cầu căn cứ, có 21 câu có khóa đúng, duy nhất theo chấm mù hỗ trợ AI. Tổng phí sinh dựa trên token đã ghi là 0,0172116 USD, tương ứng 0,0008196 USD trên mỗi câu có khóa đúng và duy nhất. V5 chỉ giữ ba câu có khóa đúng, duy nhất trong nhóm GPT. Chia phí sinh ban đầu cho ba câu này cho 0,0057372 USD/câu. Đây là chi phí sau khi loại đầu ra, không phải chi phí để tự sửa. Mẫu bao quát một điều kiện và không dùng để ước lượng cả ngân hàng. Chi phí trên một câu được giảng viên phê duyệt vẫn chưa đo. [Dữ liệu và mẫu số](../statistics/evidence_gpt_cost_denominators.json)
