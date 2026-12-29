from phase5_prepare_next_tasks import run
import phase5_prepare_next_tasks as queue
queue.choices = [
 (1,'RAG379-XLTN','Xử lý tiếng nói',2,'Phân tích tín hiệu tiếng nói','Ảnh hưởng chiều dài cửa sổ lên lược đồ phổ tiếng nói',50,'speech'),
 (2,'RAG379-XDHTN','Xây dựng các hệ thống nhúng',2,'Các thành phần phần cứng của hệ thống nhúng','Vai trò bộ nhớ đệm trong hệ thống nhúng',94,'embedded_systems'),
 (4,'RAG379-UDDPT','Ứng dụng đa phương tiện trong kinh doanh',1,'Tổng quan về đa phương tiện','Các thành phần và ứng dụng của đa phương tiện',11,'multimedia'),
 (5,'RAG379-PTDL','Ứng dụng công cụ phân tích dữ liệu',1,'Dữ liệu và thống kê','Vai trò của phân tích định lượng trong kinh doanh',17,'analytics'),
 (6,'RAG379-TTNB','Truyền thông nội bộ trong tổ chức',2,'Phương tiện và tình huống truyền thông','Lựa chọn kênh truyền thông theo tình huống công việc',72,'communication'),
 (9,'RAG379-TTUD','Thuật toán và ứng dụng',1,'Giới thiệu chung về thuật toán và ứng dụng','Độ phức tạp thời gian và ký hiệu O lớn',11,'computer_science'),
 (10,'RAG379-CNTTNS','Ứng dụng công nghệ thông tin và năng suất',1,'Công nghệ thông tin và năng suất','Mối liên hệ giữa ứng dụng công nghệ thông tin và năng suất kinh tế',59,'information_systems'),
 (13,'PTIT379-T13','Kho dữ liệu và khai phá dữ liệu',2,'Kho dữ liệu','Các loại mô hình kho dữ liệu và vai trò của OLAP',93,'data_management'),
 (15,'PTIT379-T04','Marketing qua phương tiện truyền thông xã hội',1,'Nền tảng của marketing qua phương tiện truyền thông xã hội','Đặc điểm nhận biết cộng đồng trực tuyến',46,'marketing'),
 (16,'RAG379-MKTCN','Marketing công nghiệp',4,'Kênh phân phối trong thị trường công nghiệp','Cấu trúc kênh phân phối có hoặc không có trung gian',138,'marketing'),
 (21,'PTIT379-T24','Đảm bảo chất lượng phần mềm',3,'Các hoạt động rà soát','Định nghĩa và mục tiêu của rà soát phần mềm',44,'software_quality'),
 (22,'RAG379-PTTHS','Công nghệ phát thanh truyền hình số',2,'Số hóa tín hiệu truyền hình','Vai trò của tần số lấy mẫu trong số hóa tín hiệu video',56,'multimedia'),
 (26,'RAG379-DTS','Điện tử số',2,'Mạch logic tổ hợp','So sánh bộ bán cộng, bộ cộng đầy đủ và bộ cộng song song',76,'electronics'),
 (27,'RAG379-DDKD','Đạo đức kinh doanh và văn hóa doanh nghiệp',1,'Một số vấn đề chung về đạo đức kinh doanh','Chuẩn mực đạo đức và vai trò của chúng trong kinh doanh',8,'business_ethics'),
 (29,'RAG379-BGHTN','Hệ thống nhúng',3,'Hệ điều hành thời gian thực dùng cho các hệ thống nhúng','Lập lịch theo chu kỳ và kích hoạt tác vụ thời gian thực',73,'embedded_systems'),
 (30,'RAG379-GTKD','Giao tiếp trong kinh doanh',2,'Giao tiếp nhóm và tạo lập quan hệ trong kinh doanh','Vai trò của lắng nghe trong giải quyết mâu thuẫn kinh doanh',46,'communication'),
 (31,'RAG379-GDTC','Giáo dục thể chất 1',1,'Lý luận chung về công tác giáo dục thể chất','Sự khác nhau giữa khối lượng và cường độ vận động',14,'physical_education'),
 (32,'RAG379-ATWEB','An toàn ứng dụng web và cơ sở dữ liệu',1,'Tổng quan về bảo mật ứng dụng web','Trách nhiệm bảo vệ ở lớp máy chủ và lớp ứng dụng',24,'defensive_security'),
 (34,'RAG379-TTDT','Thanh toán điện tử',2,'Hệ thống thanh toán điện tử','Phân biệt thẻ tín dụng và thẻ ghi nợ trong thanh toán',30,'payment_systems'),
]
if __name__=='__main__':run()
