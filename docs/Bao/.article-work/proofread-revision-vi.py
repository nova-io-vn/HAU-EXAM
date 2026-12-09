from pathlib import Path
p=Path("docs/Bao/HAU_RAG_18_Revision/Vietnamese/main.tex")
t=p.read_text(encoding="utf-8")
replacements={
"như một nhóm câu câu hỏi thành công":"vào ngân hàng câu hỏi",
"Backend yêu cầu":"Dịch vụ AI yêu cầu",
"siêu dữ liệu dự kiến":"các thông số đã cấu hình",
"chuẩn bị không ngữ cảnh loại tài liệu":"chế độ không ngữ cảnh loại nội dung tài liệu khỏi yêu cầu gửi mô hình",
"Kiểm chứng phần mềm tập trung":"Kiểm thử các thành phần phần mềm",
"Bảng~\\ref{tab:tests} báo cáo mười sáu kiểm thử tự động tập trung cho luồng nghiên cứu đã triển khai.":"Bảng~\\ref{tab:tests} tổng hợp 16 kiểm thử tự động đã đạt của luồng nghiên cứu.",
"yêu cầu tục. đáp án":"yêu cầu tục. Đáp án",
"cho thiên lệch vị trí. đáp án":"cho thiên lệch vị trí. Đáp án",
"trả lời đúng không ngữ cảnh vẫn phù hợp với kiến thức sẵn có hợp lệ":"một câu trả lời đúng khi bỏ ngữ cảnh có thể đến từ kiến thức sẵn có",
"độ nhạy vị trí; bỏ":"độ nhạy vị trí. Việc bỏ",
"nguồn với\nkhả năng tình cờ trả lời được":"nguồn với khả năng trả lời trúng khi thiếu ngữ cảnh",
"ảnh chụp mô hình riêng":"định danh mô hình ở từng lượt",
"định danh mô hình ở từng lượt cho từng lượt giải":"định danh mô hình cho từng lượt giải",
"khoảng thu thập ngắn gọn":"đợt thu thập ngắn",
"hàm hữu ích":"hàm điểm",
"có giá trị hữu ích cao hơn một chút":"có điểm cao hơn một chút",
"hai mươi ký tự":"20 ký tự",
"Truy vấn tách thành":"Truy vấn được chia thành",
}
for a,b in replacements.items(): t=t.replace(a,b)
p.write_text(t,encoding="utf-8")

