from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pymupdf, math
ROOT=Path(__file__).parent/'figures';ROOT.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('VN','C:/Windows/Fonts/times.ttf'))
pdfmetrics.registerFont(TTFont('VNB','C:/Windows/Fonts/timesbd.ttf'))

def wrap(t,w,size=11):
 out=[];line=''
 for word in t.split():
  test=(line+' '+word).strip()
  if pdfmetrics.stringWidth(test,'VN',size)>w and line:out.append(line);line=word
  else:line=test
 if line:out.append(line)
 return out

def box(c,x,y,w,h,text,bold=False):
 c.setFillColor(HexColor('#f4f7fa'));c.setStrokeColor(HexColor('#394b59'));c.setLineWidth(.7)
 c.roundRect(x,y,w,h,3,fill=1,stroke=1)
 lines=wrap(text,w-14);c.setFillColor(HexColor('#111111'));c.setFont('VNB' if bold else 'VN',11)
 top=y+h/2+len(lines)*6-9
 for i,line in enumerate(lines):c.drawCentredString(x+w/2,top-i*13,line)
def arrow(c,x1,y1,x2,y2):
 c.setStrokeColor(HexColor('#394b59'));c.setLineWidth(.8);c.line(x1,y1,x2,y2)
 a=math.atan2(y2-y1,x2-x1);p=c.beginPath();p.moveTo(x2,y2)
 p.lineTo(x2-5*math.cos(a-.4),y2-5*math.sin(a-.4));p.lineTo(x2-5*math.cos(a+.4),y2-5*math.sin(a+.4));p.close();c.drawPath(p,fill=1,stroke=0)
def save(name,draw,h=300):
 c=canvas.Canvas(str(ROOT/(name+'.pdf')),pagesize=(480,h));draw(c);c.save()
 d=pymupdf.open(ROOT/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(ROOT/(name+'.png'))

def arch(c):
 box(c,125,298,230,35,'React Web / React Native Expo',True);arrow(c,240,298,240,282)
 box(c,125,247,230,35,'Gateway: JWT, CORS, định tuyến',True)
 box(c,8,247,100,35,'Eureka: discovery');arrow(c,108,264,125,264)
 for i,t in enumerate(['Auth','User','Question','Exam','AI','Notification']):
  x=8+i*79;box(c,x,174,73,44,t,True);arrow(c,240,247,x+36,218)
 box(c,8,103,464,39,'RabbitMQ: sự kiện và job AI; REST: truy vấn đồng bộ')
 for i in range(6):arrow(c,44+i*79,174,44+i*79,142)
 box(c,8,38,464,40,'PostgreSQL theo service; Redis tạm/cache; storage theo module')
 arrow(c,240,103,240,78)
 c.setFont('VN',10);c.drawCentredString(240,14,'8 Spring services; consumer AI nằm trong AI Service; không truy cập DB chéo.')
save('architecture',arch,345)

def flow(name,steps,note):
 h=len(steps)*66+34
 def draw(c):
  for i,t in enumerate(steps):
   y=h-58-i*66;box(c,50,y,380,42,t)
   if i<len(steps)-1:arrow(c,240,y,240,y-24)
  c.setFont('VN',9.5)
  for j,line in enumerate(wrap(note,450,9.5)):c.drawCentredString(240,15-j*11,line)
 save(name,draw,h)

flow('rabbit',['Producer phát Event Envelope có eventId','Exchange định tuyến theo routing key','Queue bền vững giữ message','Consumer xử lý nghiệp vụ, ACK sau thành công','Lỗi có thể retry → retry queue; hết giới hạn → DLQ'],'ACK không thay thế idempotency; không suy ra exactly-once.')
flow('auth',['Mã giảng viên và mật khẩu → Gateway → Auth','Auth kiểm tra BCrypt và trạng thái ACTIVE','Auth cấp access JWT và refresh token','Client gọi API kèm Bearer; service kiểm JWT và scope'],'User sở hữu hồ sơ/role/khoa; Auth sở hữu credential và token.')
flow('redis',['Ứng dụng cần dữ liệu tạm hoặc cache','Đọc theo khóa và TTL phù hợp','Có dữ liệu → trả kết quả; không có → đọc nguồn thật','Cập nhật cache hoặc hết TTL; DB vẫn là nguồn sự thật'],'Không dùng Redis thay database nghiệp vụ hoặc lưu secret trong hình minh họa.')
flow('providers',['AI Job và chế độ ngữ cảnh được xác định','Chuẩn bị văn bản và prompt có cấu trúc','Runtime resolver chọn provider/model đã cấu hình','Adapter GPT hoặc Gemini gọi API và kiểm định kết quả'],'Không có Mistral OCR trong đường trích xuất hiện tại.')
flow('question',['Giảng viên tạo câu hỏi DRAFT đúng môn và quyền','Gửi duyệt → PENDING_REVIEW','SUBJECT_ADMIN cùng khoa kiểm tra nội dung','APPROVED / NEED_REVISION / REJECTED','Lưu lịch sử → phát sự kiện → thông báo chủ câu hỏi'],'AI không tự duyệt; lưu trữ là trạng thái riêng và khôi phục có kiểm tra quyền.')
flow('catalog',['SUBJECT_ADMIN chọn môn trong phạm vi khoa','Tạo chương theo chuỗi thứ tự 1…N','Tạo chủ đề và đơn vị kiến thức đúng cấp cha','Backend kiểm tra quan hệ và ràng buộc database'],'Không lấy việc ẩn nút trên giao diện làm bằng chứng phân quyền.')
flow('notification',['Domain service phát sự kiện qua RabbitMQ','Notification xác định người nhận và loại thông báo','Lưu thông báo trong database Notification','Gửi /user/queue/notifications qua WebSocket','Client nhận realtime; REST đối chiếu sau kết nối lại'],'Email được chuyển qua Notification; trạng thái thất bại không được giả thành thành công.')
flow('exam',['SUBJECT_ADMIN chọn môn và ma trận được phép','Exam gọi Question API lấy ứng viên APPROVED','Kiểm tra đủ câu theo quy tắc và độ khó','Chọn câu, xáo trộn theo cấu hình, lưu phiên bản','Xuất PDF từ dữ liệu bộ đề đã lưu'],'Không dùng AI để thay thế thuật toán chọn câu đã duyệt; không tổ chức thi trực tuyến.')
flow('extract',['Chủ tài liệu tải tệp đúng MIME và kích thước','AI lưu metadata và storage key, kiểm tra quyền','PDFBox / Apache POI / bộ đọc văn bản trích nội dung','Chuẩn bị ngữ cảnh hoặc bản nháp cấu trúc học liệu','Người dùng kiểm tra và xác nhận theo hợp đồng API'],'PDF chỉ có ảnh có thể yêu cầu OCR; chưa tự khẳng định mọi bản quét đều được hỗ trợ.')
flow('generation',['Yêu cầu tạo sinh → AI tạo job và trả jobId','ai.generation.requested → ai.generation.queue','Consumer chuẩn bị ngữ cảnh và gọi GPT/Gemini','Kiểm định JSON, lựa chọn, bằng chứng khi được yêu cầu','Lưu kết quả → phát sự kiện hoàn tất → nhập câu nháp'],'Retry và lỗi provider phải được ghi nhận; bản nháp vẫn cần xét duyệt chuyên môn.')
flow('coverage',['SUBJECT_ADMIN chọn môn được phép','Lấy cấu trúc môn → chương → chủ đề → đơn vị kiến thức','Đếm câu APPROVED theo đơn vị kiến thức và độ khó','Độ phủ = số đơn vị có câu APPROVED / tổng đơn vị','Hiển thị phần còn thiếu; chỉ tiêu độ khó báo cáo riêng'],'Không đánh đồng độ phủ số lượng với tính đúng nội dung hoặc hiệu quả giáo dục.')

def roles(c):
 box(c,140,285,200,40,'HAU Exam: ba vai trò',True)
 entries=[('SYSTEM_ADMIN','Tài khoản, khoa, vai trò, cấu hình, giám sát'),('SUBJECT_ADMIN','Danh mục, review, phân công, độ phủ và bộ đề theo khoa'),('USER','Học liệu, câu hỏi của mình, AI, gửi duyệt và công việc')]
 for i,(role,desc) in enumerate(entries):
  y=200-i*78;box(c,5,y,145,46,role,True);box(c,170,y,305,46,desc);arrow(c,150,y+23,170,y+23)
 c.setFont('VN',10);c.drawCentredString(240,20,'Backend kiểm tra vai trò, quyền sở hữu và phạm vi khoa theo từng nghiệp vụ.')
save('roles',roles,340)
def usecase(name,actor,actions):
 def draw(c):
  c.setStrokeColor(HexColor('#394b59'));c.setFillColor(HexColor('#ffffff'));c.rect(145,25,325,235,fill=0,stroke=1)
  c.setFillColor(HexColor('#111111'))
  c.setFont('VNB',11);c.drawCentredString(307,242,'HAU Exam')
  c.circle(65,175,12,fill=0,stroke=1);c.line(65,163,65,122);c.line(43,148,87,148);c.line(65,122,43,96);c.line(65,122,87,96)
  c.setFont('VN',10)
  for i,line in enumerate(wrap(actor,130,10)):c.drawCentredString(65,80-i*12,line)
  for i,action in enumerate(actions):
   y=202-i*67;c.ellipse(176,y-22,438,y+22,fill=0,stroke=1)
   lines=wrap(action,235,11);c.setFont('VN',11)
   for j,line in enumerate(lines):c.drawCentredString(307,y+(len(lines)-1)*6-j*12-4,line)
   c.line(87,145,176,y)
 save(name,draw,280)
usecase('uc_auth','Người dùng theo ba vai trò',['Đăng nhập bằng mã giảng viên','Làm mới phiên','Đăng xuất'])
usecase('uc_question','USER / SUBJECT_ADMIN theo quyền',['Tạo và chỉnh sửa câu hỏi','Gửi duyệt và xem trạng thái','Lưu trữ / khôi phục theo rule'])
usecase('uc_catalog','SUBJECT_ADMIN theo khoa',['Quản lý môn và chương','Quản lý chủ đề / đơn vị kiến thức','Kiểm tra cấu trúc và thứ tự'])
usecase('uc_notification','Người nhận đã xác thực',['Xem thông báo của mình','Đánh dấu đã đọc','Nhận cập nhật realtime'])
usecase('uc_exam','SUBJECT_ADMIN theo khoa',['Quản lý ma trận và mẫu','Sinh phiên bản từ câu APPROVED','Xem và xuất bộ đề PDF'])
usecase('uc_extract','Chủ học liệu được phép',['Tải tài liệu','Xem trạng thái và nội dung trích','Kiểm tra kết quả trước xác nhận'])
usecase('uc_coverage','SUBJECT_ADMIN theo khoa',['Chọn môn được phép','Xem độ phủ và chỉ tiêu độ khó','Xem đơn vị kiến thức còn thiếu'])
print('figures',len(list(ROOT.glob('*.png'))))
