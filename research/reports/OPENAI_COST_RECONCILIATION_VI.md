# Đối chiếu chi phí OpenAI của thí nghiệm sinh câu hỏi

## Kết quả

OpenAI Analytics ghi **0,18249065 USD** cho toàn bộ mức sử dụng ngày 01/12/2026 UTC. Báo cáo Usage theo phút đối chiếu khớp chính xác với nhật ký thí nghiệm ở **48 lượt GPT-4.1 mini, 50.090 token đầu vào, 37.753 token đầu ra và 0 token đầu vào cached**. Áp đơn giá cho phần usage đã đối chiếu cho kết quả **0,08044080 USD**, khoảng **44,08%** tổng chi phí ngày. Chênh lệch ngoài phạm vi thí nghiệm là **0,10204985 USD**. Báo cáo tổng hợp xác định được phần ngoài thí nghiệm, chưa phân loại chính xác phần đó theo chức năng chatbot hoặc các tác vụ khác.

| Phạm vi | Lượt gọi | Token input | Token cached | Token output | Chi phí USD |
|---|---:|---:|---:|---:|---:|
| GPT-4.1 mini trong cửa sổ thí nghiệm | 48 | 50.090 | 0 | 37.753 | 0,08044080 |
| GPT-4.1 mini ngoài cửa sổ, cùng ngày | 54 | 88.856 | 2.048 | 41.901 | 0,10196960 |
| GPT-5.4 mini ngoài cửa sổ, cùng ngày | 2 | 47 | 0 | 10 | 0,00008025 |
| Tổng ngày theo cost export | 104 | 138.993 | 2.048 | 79.664 | 0,18249065 |

Ba dòng đầu tính từ usage theo đơn giá. Dòng tổng khớp cost export đến toàn bộ chữ số thập phân đã hiển thị. Cùng một mã dự án và mã khóa trong CSV được dùng cho tất cả 102 lượt GPT-4.1 mini của ngày. Việc lọc theo khóa đơn thuần không tách được công việc nghiên cứu. Báo cáo này không đưa các mã đó vào dữ liệu công bố. [Đơn giá GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini) và [đơn giá GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini).

## Đối chiếu theo phút

Nhật ký hai đợt chạy bao phủ **02:59:26.976–03:07:43.021 UTC**, tức khoảng **09:59:27–10:07:43 giờ Việt Nam** ngày 01/12/2026. CSV của nhà cung cấp ghi theo ô một phút. Lấy chín ô giao với cửa sổ hai nhật ký, theo đúng snapshot GPT và nhóm dịch vụ tiêu chuẩn. Trong cửa sổ này số lượt, số token và cache khớp với nhật ký khi cộng gộp. Dữ liệu theo phút không có mã lượt gọi để nối từng hàng trực tiếp.

| Bắt đầu ô UTC | Lượt | Input | Output | Cached |
|---|---:|---:|---:|---:|
| 02:59 | 4 | 7.055 | 2.679 | 0 |
| 03:00 | 6 | 8.180 | 4.682 | 0 |
| 03:01 | 6 | 2.932 | 4.583 | 0 |
| 03:02 | 7 | 3.028 | 5.136 | 0 |
| 03:03 | 7 | 6.782 | 5.966 | 0 |
| 03:04 | 6 | 6.497 | 5.781 | 0 |
| 03:05 | 6 | 7.870 | 4.440 | 0 |
| 03:06 | 5 | 7.110 | 3.301 | 0 |
| 03:07 | 1 | 636 | 1.185 | 0 |
| **Tổng** | **48** | **50.090** | **37.753** | **0** |

Đối chiếu mới giải quyết câu hỏi cache cho **48 lượt GPT** ở mức tổng hợp: export của nhà cung cấp ghi rõ 0 cached input trong chín ô và 2.048 cached input ở phần khác của cùng ngày. Cửa sổ này không có lượt GPT-5.4 mini. Hai lượt Gemini thiếu usage và phạm vi giá Gemini giữ theo báo cáo kiểm tra trước, vì nguồn xuất lần này thuộc OpenAI.

## Cách viết đề xuất trong bài

> For GPT-4.1 mini, the provider's one-minute usage export matched the 48 experimental calls in aggregate, with 50,090 input tokens, 37,753 output tokens, and no cached input tokens. At the standard rates, the estimated generation cost attributable to these calls was USD 0.080441. The provider reports costs at daily granularity, so the estimate was based on the matched experimental usage rather than the account's daily spend.

Mức chi ngày được nhà cung cấp ghi nhận. Số chi của thí nghiệm được tính từ usage đã đối chiếu đến từng phút và khớp nhật ký theo tổng số lượt, tổng token và cache. Giữ từ “estimated” hoặc cách diễn đạt tương đương vì cost export không chia tiền đến từng lượt. Tổng chi ngày không cần đưa vào bản công bố vì bao gồm các hoạt động ngoài thí nghiệm. Đây cũng không phải chứng từ giao dịch ngân hàng hoặc số tiền nạp tín dụng.

## Truy vết

Hai CSV gốc nằm trong thư mục Downloads của người dùng và được giữ ngoài gói công bố.

| Tệp | SHA-256 |
|---|---|
| completions_usage_2026-12-01_2026-12-01.csv | f4e06c40635a6ac2a47964f74ee339f625dd0a7c7ef7ae3b1db7d44c2003ce8a |
| cost_2026-12-01_2026-12-03.csv | 400246ca8d72c094f1a4793b3f0217ffe782a6362b2f3a9b7d174699ababd900 |

Nhật ký thí nghiệm: [đợt 1](../../docx/Bao/ket-qua-doi-chung-rag.json) và [đợt 2](../../docx/Bao/ket-qua-doi-chung-rag-pdf.json). Chỉ đối chiếu dữ liệu qua CSV và trang OpenAI đã đăng nhập. Các lượt tính toán không sử dụng giá trị API key và không phát sinh lượt gọi sinh mới. PDF và LaTeX giữ nguyên trong khi chờ tác giả xem báo cáo.
