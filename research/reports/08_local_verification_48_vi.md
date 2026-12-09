# V0–V5 và ảnh hưởng của việc xáo thứ tự phương án

Dùng toàn bộ 48 ứng viên ở điều kiện yêu cầu căn cứ trong thực nghiệm A. Giải mù và khóa nhãn trước khi mở đáp án gốc. Có 47 câu đủ kết luận, trong đó 38 có khóa đúng và duy nhất, 9 lỗi hoặc thiếu đáp án duy nhất. Ba đầu ra một phương án không qua kiểm tra cấu trúc. Một câu chưa đủ thông tin về cách lấy mẫu. [Nhãn và kết quả theo câu](../tables/local_verifier_v0_v5.csv)

V0 giữ tất cả. V1 kiểm cấu trúc. V2 bổ sung điều kiện trích dẫn khớp và đủ giải thích phương án. V3 bổ sung mô hình phân loại căn cứ ngữ nghĩa cho những câu qua V2. V4 yêu cầu trình giải mù có nguồn đồng ý với khóa ở cả thứ tự gốc và thứ tự xáo, sau khi quy về cùng nhãn. V5 yêu cầu đồng thời V3 và V4. Các mô-đun V3 và V4 chạy thật cục bộ bằng Qwen2.5-0.5B-Instruct Q4_K_M. Chế độ giải không nguồn được đo riêng.

| Cấu hình | Giữ trên 48 | Phát hiện lỗi / 9 | Loại câu khóa đúng, duy nhất / 38 | F1 phát hiện lỗi |
|---|---:|---:|---:|---:|
| V0 | 48 | 0 | 0 | 0,000 |
| V1 | 45 | 3 | 0 | 0,500 |
| V2 | 31 | 5 | 12 | 0,385 |
| V3 | 8 | 9 | 30 | 0,375 |
| V4 | 23 | 5 | 19 | 0,303 |
| V5 | 7 | 9 | 31 | 0,367 |

Mức chính xác của trình giải trên 44 câu đạt cấu trúc và có nhãn tham chiếu lần lượt là 16/44 khi không nguồn, 21/44 khi có nguồn theo thứ tự gốc và 24/44 sau xáo. Kết quả đổi ở 13/44 cặp khi quy về cùng nhãn. V5 có độ nhạy 9/9 nhưng độ chính xác phát hiện lỗi khoảng 22,5%. Bộ lọc loại nhiều câu có khóa tốt. Số câu còn giữ sau lọc mô tả việc sàng lọc, tuyệt đối không dùng để kết luận mô hình sinh trả câu tốt hơn.

Có 166 lượt suy luận cục bộ. Độ trễ trung vị theo lượt là 1,57 giây khi giải không nguồn, 1,02 giây khi có nguồn, 1,69 giây khi xáo và 1,73 giây khi kiểm căn cứ. Số đo chịu ảnh hưởng của bộ đệm prompt, thứ tự chạy và sức tải CPU. Chi phí nhà cung cấp của lượt này bằng 0. Chưa đo chi phí điện hay cấu hình production. Nhãn tham chiếu là đánh giá có hỗ trợ AI theo rubric chuyên môn. [Thống kê, precision và recall](../statistics/local_verifier_v0_v5.json)
