# Pilot lặp có kiểm soát trên hai mô hình cục bộ

Hai nhiệm vụ cache-aside và Bayes. Ba điều kiện gồm không ngữ cảnh, BM25 và truy hồi theo khía cạnh. Mỗi tổ hợp chạy cùng ba seed 20261202, 20261203 và 20261204. Mỗi lượt yêu cầu một câu, nhiệt độ 0,2, tối đa 256 token nội dung nguồn và 270 token đầu ra. Cùng prompt JSON và bộ kiểm cấu trúc cho hai model. Hạn mức ngữ cảnh là trần, vì một số đoạn ngắn hơn. Khóa trần trước phiên thử. Chạy trên llama.cpp b12910 và CPU Windows của máy nghiên cứu. [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) · [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF)

| Mô hình | Điều kiện | Lượt yêu cầu | Đạt cấu trúc | Khóa đúng, duy nhất | Dùng ngay |
|---|---|---:|---:|---:|---:|
| Qwen2.5-0.5B | Không ngữ cảnh | 6 | 0 | 0 | 0 |
| Qwen2.5-0.5B | BM25 | 6 | 0 | 0 | 0 |
| Qwen2.5-0.5B | Theo khía cạnh | 6 | 0 | 0 | 0 |
| Qwen3-4B | Không ngữ cảnh | 6 | 3 | 0 | 0 |
| Qwen3-4B | BM25 | 6 | 1 | 0 | 0 |
| Qwen3-4B | Theo khía cạnh | 6 | 3 | 2 | 0 |

Cả 36 lượt có phản hồi văn bản. Cắt ở giới hạn đầu ra xảy ra ở 2/18 lượt Qwen2.5-0.5B và 11/18 lượt Qwen3-4B. Qwen 0,5B nhiều lần trả danh sách phương án hoặc khóa dạng câu chữ, nên vượt qua kiểm JSON nhưng không đạt hợp đồng bốn phương án A–D và nhãn khóa. Cả bảy đầu ra hợp lệ của 4B thuộc cache-aside. Hai câu đúng, duy nhất cần sửa cách diễn đạt về TTL hoặc phân biệt mục hết hiệu lực và thao tác dọn bộ nhớ. Các câu Bayes đều rớt bộ kiểm cấu trúc trong pilot này. Giữ mọi lượt bị cắt và lỗi hợp đồng trong mẫu số. [Bảng theo mode](../tables/local_generation_editorial_quality.csv) · [Chi tiết token và độ trễ](../tables/local_generation_controls.csv)

Phép thử phát sinh 0 USD phí API, chưa tính điện hoặc thời gian. Số đo chỉ áp dụng cho cấu hình CPU, prompt và trần đầu ra đã đặt. Hai nhiệm vụ và số đầu ra hợp lệ ít chưa đủ để so sánh chất lượng chuyên môn giữa các retriever. Lượt chuẩn bị Qwen 0,5B trần tự nhiên bị ngắt sau 15 phản hồi và một lần quá hạn khi đổi sang toàn văn lịch sử. Ba lần gọi 4B khi server chưa sẵn sàng được lưu riêng. Một lượt của pilot 4B bị ngắt khi phiên điều phối khởi động lại và được chạy lại đúng seed từ checkpoint. Bảng trên có một kết quả cuối cho mỗi tổ hợp đã định. [Nhật ký lượt thử](../experiments/local_20261202/)
