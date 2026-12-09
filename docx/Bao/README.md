# Minh chứng chạy thử HAU EXAM

- `chay-thu-rag-local.mjs` chạy pilot ở Gateway localhost và ghi kết quả sau từng tác vụ. Kịch bản dùng cùng một nhiệm vụ tiếng Việt cho hai mô hình, bảy chế độ và một câu yêu cầu mỗi lượt.
- `ghi-minh-chung-rag.mjs` chỉ ghi màn hình khi đã có tác vụ local hoàn tất. Phiên đăng nhập được tạo trước khi bật quay video.
- Học liệu chính nằm ở thư mục `demo`. Kịch bản ghi SHA-256 của tệp đầu vào, mô hình, phương pháp, số đoạn chọn và thời gian chờ quan sát được.

Thời gian chờ được đo từ phía máy gọi và bao gồm thời gian xếp hàng, mạng và chu kỳ hỏi trạng thái. Số câu trả về phản ánh kết quả kỹ thuật. Để báo cáo hiệu quả sư phạm hay chi phí API, cần đánh giá mù của chuyên gia và số liệu sử dụng từ nhà cung cấp. Một nhiệm vụ thử chỉ xác nhận khả năng chạy của quy trình thí nghiệm.
