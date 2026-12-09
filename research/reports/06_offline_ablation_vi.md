# Ablation truy hồi offline

Tám nhiệm vụ A được chạy lại với bảy cấu hình và hai trọng số phạt bổ sung. Phương pháp đầy đủ khớp thứ tự đoạn lịch sử ở 8/8 nhiệm vụ. MMR dùng truy vấn nguyên văn, cosine cùng biểu diễn TF–IDF, lambda 0,8. Thí nghiệm dùng ngân sách tự nhiên và trần chung 150 đơn vị. Trần chung không yêu cầu dùng hết ngân sách và không đồng nhất token của nhà cung cấp.

Ở ngân sách tự nhiên, cấu hình đầy đủ có trung vị bao phủ từ vựng 0,147 và dư thừa giữa đoạn 0,056. Bỏ phạt dư thừa cho các giá trị 0,152 và 0,174. Ở trần chung, trung vị proxy của các cấu hình bằng nhau tại khoảng 0,140. Không dùng các nhiệm vụ này để chọn trọng số rồi báo cáo như kiểm thử ngoại mẫu.

Chạy thêm pilot một chủ đề cho mỗi học liệu, gồm đủ 10 tệp, hai kích thước và ba phương pháp. 60 kết quả được lưu. S09 dùng đoạn OCR lưu trước đó. Ở 350/60, proxy trung vị của phương pháp đầy đủ và MMR đều 0,152. Phương pháp đầy đủ giữ trung vị 350 đơn vị, MMR giữ 700. Phép đo chỉ phản ánh tín hiệu từ vựng và lượng ngữ cảnh. Chưa có nhãn căn cứ tham chiếu để tính Precision@k, Recall@k, MRR, nDCG hoặc kết luận về chất lượng câu hỏi.

[Bảng ablation](../tables/offline_ablation.csv) · [Kết quả 10 nguồn](../tables/ten_sources_local_retrieval.csv)
