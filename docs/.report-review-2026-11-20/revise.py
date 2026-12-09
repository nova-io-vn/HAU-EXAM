from pathlib import Path
import re,json,copy
from docx import Document
from docx.shared import Cm,Pt,RGBColor,Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).parent;REPO=ROOT.parents[1]
SRC=ROOT/'2255010017_Đinh Quốc Bảo_2027_BAN_GOC.docx'
OUT=REPO/'docs/2255010017_Đinh Quốc Bảo_2027_DA_CHINH_SUA.docx'
d=Document(SRC);ps=list(d.paragraphs);ts=list(d.tables)
for _style in ['FigureCaption','TableCaption']:
 if _style not in d.styles:d.styles.add_style(_style,1)
if 'FrontHeading' not in d.styles:d.styles.add_style('FrontHeading',1)
changes=[]
def setp(i,text):
 p=ps[i];old=p.text
 for e in list(p._p):
  if e.tag!=qn('w:pPr'):p._p.remove(e)
 p.add_run(text);changes.append((i,old,text))
def para(text='',style='Normal'):
 p=d.add_paragraph(text,style);return p
def heading(text,level=2):return para(text,f'Heading {level}')
def tbl(headers,rows,widths=None):
 t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 widths=widths or [16/len(headers)]*len(headers)
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for j,x in enumerate(headers):t.rows[0].cells[j].text=str(x)
 for row in rows:
  cells=t.add_row().cells
  for j,x in enumerate(row):cells[j].text=str(x)
 return t
def replace_table(i,headers,rows,widths=None):
 old=ts[i]._tbl;t=tbl(headers,rows,widths);old.addprevious(t._tbl);old.getparent().remove(old)
def replace_range(first,last,fn):
 # Retain all elements outside the original paragraph-bound range.
 start=ps[first]._p;end=ps[last]._p;body=start.getparent();nodes=[];n=start
 while n is not end:nxt=n.getnext();nodes.append(n);n=nxt
 before=set(body);fn();new=[e for e in list(body) if e not in before and e.tag!=qn('w:sectPr')]
 for e in new:start.addprevious(e)
 for e in nodes:body.remove(e)
def field(p,instr,label=''):
 r=OxmlElement('w:r');b=OxmlElement('w:fldChar');b.set(qn('w:fldCharType'),'begin');r.append(b);p._p.append(r)
 r=OxmlElement('w:r');t=OxmlElement('w:instrText');t.set(qn('xml:space'),'preserve');t.text=instr;r.append(t);p._p.append(r)
 r=OxmlElement('w:r');s=OxmlElement('w:fldChar');s.set(qn('w:fldCharType'),'separate');r.append(s);p._p.append(r)
 p.add_run(label)
 r=OxmlElement('w:r');e=OxmlElement('w:fldChar');e.set(qn('w:fldCharType'),'end');r.append(e);p._p.append(r)

mapping={
75:'Điểm nhấn của đề tài là xử lý bất đồng bộ bằng RabbitMQ, hỗ trợ tạo sinh câu hỏi từ học liệu bằng OpenAI GPT và Google Gemini, đồng thời bảo vệ dữ liệu theo vai trò và phạm vi khoa. Nội dung tài liệu được trích xuất bằng bộ đọc phù hợp định dạng; kết quả AI được kiểm định và vẫn phải qua xét duyệt chuyên môn. Hệ thống có chức năng quản lý độ bao phủ, ma trận và bộ đề nhưng không tổ chức thi trực tuyến.',
223:'Mục tiêu tổng quát là xây dựng hệ thống hỗ trợ tạo sinh, quản lý và xét duyệt ngân hàng câu hỏi trắc nghiệm theo kiến trúc Microservices. RabbitMQ phục vụ tác vụ nền và sự kiện; AI hỗ trợ biên soạn; các cơ chế xác thực, phân quyền và kiểm tra dữ liệu giảm rủi ro trong vận hành. Hệ thống hỗ trợ ma trận và bộ đề từ câu hỏi đã duyệt, không thực hiện tổ chức thi hoặc chấm bài trực tuyến.',
227:'Tích hợp RabbitMQ để xử lý job AI và sự kiện bất đồng bộ, giúp HTTP tiếp nhận tác vụ không phải chờ toàn bộ lượt gọi provider. Khả năng chịu tải và độ trễ thực tế cần được đo, không được suy từ việc có message broker.',
228:'Đóng gói bằng Docker và sử dụng workflow GitHub Actions hiện có; địa chỉ web được cung cấp là https://exam.nova.io.vn/. Trạng thái vận hành phải được kiểm chứng theo thời điểm.',
231:'Thống kê độ bao phủ theo đơn vị kiến thức có ít nhất một câu APPROVED và báo cáo chỉ tiêu độ khó riêng. Thống kê số lượng không tự chứng minh nội dung câu hỏi đúng hoặc có giá trị sư phạm.',
234:'Trích xuất văn bản PDF bằng Apache PDFBox, tài liệu Word/Excel/PowerPoint bằng Apache POI và bộ đọc văn bản phù hợp. PDF không có lớp chữ có thể bị trả DOCUMENT_REQUIRES_OCR; không mặc định mọi bản quét được đọc đầy đủ.',
235:'Gọi GPT hoặc Gemini qua adapter theo cấu hình runtime để sinh đầu ra có cấu trúc. Kiểm định lựa chọn, đáp án và bằng chứng theo chế độ trước khi chuyển kết quả vào luồng câu hỏi nháp.',
237:'Xác thực nội bộ tại Auth Service bằng mã giảng viên, mật khẩu băm BCrypt, access JWT và refresh token. User Service là nguồn dữ liệu hồ sơ, vai trò và khoa; service nghiệp vụ kiểm tra quyền và phạm vi dữ liệu.',
241:'Nghiên cứu tích hợp GPT/Gemini và chuẩn bị ngữ cảnh từ học liệu tiếng Việt, phân biệt trích xuất tài liệu với tạo sinh nội dung.',
243:'Nghiên cứu Spring Security, JWT, RBAC và phạm vi khoa; kiểm tra đầu vào, mã hóa đầu ra phù hợp ngữ cảnh và các nguy cơ bảo mật ứng dụng web.',
249:'AI hỗ trợ tạo sinh câu hỏi từ nội dung được trích xuất. Tính đúng, độ khó dự kiến và phương án nhiễu vẫn cần chuyên gia xét duyệt; không mô tả đầu ra model là kết quả đã bảo đảm chất lượng.',
255:'Áp dụng xác thực JWT, quản lý vòng đời refresh token, phân quyền theo vai trò và khoa; bảo vệ truy vấn, nội dung hiển thị, upload và cấu hình tích hợp theo từng lớp.',
256:'Duy trì Docker Compose cho môi trường phát triển và các workflow triển khai hiện có. Không đồng nhất nội dung cấu hình với bằng chứng một lần triển khai đã thành công.',
265:'Tìm hiểu GPT/Gemini, truy hồi và ràng buộc đầu ra; đối chiếu mã nguồn trích xuất PDFBox/POI và cơ chế kiểm định kết quả.',
266:'Đối chiếu Spring Security, JWT và các biện pháp bảo vệ với implementation, không thay xác thực nội bộ bằng một nhà cung cấp danh tính khác.',
273:'Kiểm thử có lưu log theo môi trường và thời điểm; phân biệt kiểm thử đơn vị, tích hợp, tải và E2E. Kiểm tra thất bại cũng được lưu để đánh giá giới hạn hệ thống.',
275:'Về kỹ thuật, đề tài hiện thực hóa sự phối hợp giữa REST, RabbitMQ, Redis và WebSocket trong hệ thống quản lý ngân hàng câu hỏi có workflow chuyên môn. Việc tách quyền tạo sinh khỏi quyền xét duyệt và lưu vết xử lý giúp kiểm tra nguồn gốc kết quả. Hiệu quả về chất lượng câu hỏi hoặc hiệu năng cần được xác định bằng thực nghiệm có đối chứng, không suy từ lựa chọn công nghệ.',
277:'Hỗ trợ giảng viên quản lý học liệu và biên soạn câu hỏi từ nguồn được phép sử dụng; chất lượng trích xuất phụ thuộc định dạng, lớp chữ và cấu trúc tài liệu.',
278:'Cung cấp thống kê phần kiến thức còn thiếu câu hỏi đã duyệt, hỗ trợ quản trị viên chuyên môn lập phân công; không đánh đồng độ bao phủ số lượng với bảo đảm chất lượng mọi bộ đề.',
279:'Hướng tới giảm thao tác thủ công bằng quy trình tạo sinh và sự kiện nền; mức tiết kiệm thời gian và khả năng xử lý đồng thời chưa được công bố khi thiếu phép đo thực tế.',
280:'Tăng khả năng kiểm soát truy cập và truy vết thao tác bằng ràng buộc backend, lịch sử xét duyệt và quản lý cấu hình an toàn. Các biện pháp này không phải cam kết an toàn tuyệt đối.',
331:'1.4.6. Redis và dữ liệu tạm',332:'Redis là kho dữ liệu trong bộ nhớ được sử dụng cho OTP, giới hạn truy cập, hiện diện và cache theo chức năng của từng service. Dữ liệu có TTL; PostgreSQL vẫn là nguồn sự thật cho dữ liệu nghiệp vụ.',333:'Hình 1.7. Vai trò của Redis trong luồng đọc dữ liệu',334:'Cache có thể được đọc trước database, làm mới hoặc loại bỏ khi thay đổi. TTL và chính sách cache phải phù hợp loại dữ liệu; không cache vô hạn hoặc lấy cache thay quyết định quyền nghiệp vụ.',335:'Dữ liệu hiện diện chỉ phản ánh phiên còn hiệu lực, không phải thống kê toàn bộ lịch sử truy cập. Số người trực tuyến cần phân biệt người dùng với số tab hoặc kết nối.',336:'Không lưu mật khẩu, khóa ký hoặc cấu hình bí mật trong dữ liệu trả về client. Các khóa tạm được tổ chức theo phạm vi chức năng và vòng đời cụ thể.',337:'Việc dùng Redis giúp tách dữ liệu tạm khỏi dữ liệu bền vững; kết quả hiệu năng cần được đo dưới tải thực tế.',
339:'1.4.7. Google Gemini trong tích hợp tạo sinh',341:'Google Gemini được tích hợp qua adapter của AI Service. Provider và model đang dùng được resolver xác định từ cấu hình runtime; chỉ có adapter không đồng nghĩa provider đang sẵn sàng ở mọi môi trường.',342:'Yêu cầu tạo sinh định nghĩa số câu, nội dung nguồn, phân loại kiến thức và các điều kiện đầu ra. Hệ thống kiểm tra JSON và quy tắc câu hỏi trước khi coi job thành công.',343:'Model không có thẩm quyền phê duyệt câu hỏi. Kết quả được lưu dưới dạng ứng viên và tiếp tục workflow chuyên môn tại Question Service.',
344:'1.4.8. OpenAI GPT và cấu hình model',345:'Hình 1.9. Luồng chọn provider và model tại AI Service',346:'OpenAI GPT là provider tạo sinh thứ hai bên cạnh Gemini. Các adapter nằm sau port của ứng dụng, giúp controller và domain không phụ thuộc trực tiếp giao thức gọi API bên ngoài.',347:'Cấu hình model được lưu theo cơ chế hiện có và được sử dụng bởi runtime resolver. Cần kiểm chứng bằng job thực tế khi thay model; không suy model hoạt động chỉ từ giá trị dropdown. API key không được hiển thị trong báo cáo hoặc frontend.',
349:'1.5.1. Xác thực nội bộ và vòng đời tài khoản',350:'Hình 1.10. Luồng xác thực và kiểm tra quyền trong HAU Exam',351:'Auth Service quản lý credential, BCrypt, JWT, refresh token và OTP đặt lại mật khẩu. Tài khoản đăng ký mới ở trạng thái PENDING_APPROVAL và chỉ đăng nhập khi được kích hoạt theo quy trình duyệt.',352:'User Service quản lý hồ sơ, vai trò, khoa và trạng thái nghiệp vụ. Các thay đổi được đồng bộ sang projection bảo mật của Auth qua luồng sự kiện; không truy cập database chéo service.',353:'Client đăng nhập bằng mã giảng viên và mật khẩu. Sau xác thực, client sử dụng access JWT để gọi API; refresh token phục vụ làm mới phiên theo quy tắc của Auth.',354:'Quên mật khẩu dùng OTP có TTL trong Redis và gửi email qua sự kiện tới Notification. Không diễn giải chức năng đặt lại mật khẩu thành xác thực hai yếu tố cho mọi lần đăng nhập.',355:'Gateway kiểm JWT và định tuyến; service nghiệp vụ tiếp tục xác thực và kiểm tra quyền sở hữu, role, faculty. Không sử dụng Keycloak hoặc luồng đăng nhập OAuth2 Authorization Code/PKCE trong kiến trúc hiện tại.',
357:'JWT (JSON Web Token) mang các claim dưới dạng JSON được mã hóa biểu diễn Base64url và ký để kiểm tra tính toàn vẹn. JWT có chữ ký không đồng nghĩa payload được mã hóa bí mật; tránh đưa mật khẩu, OTP hoặc secret vào token.',358:'JWT thường gồm header, payload và signature. Chữ ký được tạo theo thuật toán và khóa cấu hình; bên nhận kiểm tra chữ ký và các claim thời gian, issuer/audience nếu áp dụng. Client gửi token qua Authorization: Bearer.',362:'Thu hồi trước hạn và làm mới phiên cần cơ chế bổ sung phù hợp. Không xem việc xóa token phía giao diện là bằng chứng token đó đã bị vô hiệu hóa ở backend.',
367:'HAU Exam dùng đúng ba role SYSTEM_ADMIN, SUBJECT_ADMIN và USER; kết hợp quyền sở hữu và phạm vi khoa ở service nghiệp vụ. Không xây permission matrix động hoặc role STUDENT cho luồng làm bài trực tuyến.',
405:'Validation kiểm tra định dạng, kiểu, độ dài và business rule. Chống SQL Injection dựa trên truy vấn tham số hóa; chống XSS cần xử lý nội dung HTML và encode đầu ra đúng ngữ cảnh. Không dùng thao tác xóa mọi ký tự đặc biệt để thay thế các cơ chế này.',
411:'Chính sách cùng nguồn giới hạn việc script đọc phản hồi cross-origin; không ngăn mọi loại request đi tới server. CORS không phải cơ chế xác thực hoặc thay thế kiểm tra quyền ở backend.',
428:'SYSTEM_ADMIN quản lý tài khoản, role, khoa, cấu hình và giám sát. Vai trò này không được mặc định có quyền xét duyệt chuyên môn hoặc quản lý mọi ngân hàng câu hỏi; thẩm quyền đó thuộc SUBJECT_ADMIN trong phạm vi khoa.',437:'Danh mục khoa do User Service sở hữu; môn học và cấu trúc kiến thức do Question Service sở hữu, với kiểm tra phạm vi chuyên môn.',
453:'Đăng nhập bằng lecturerCode và mật khẩu qua Auth Service. Auth kiểm credential và trạng thái, cấp access JWT cùng refresh token theo contract; không chuyển hướng tới Keycloak.',457:'Quên mật khẩu: OTP có TTL và quy trình xác minh/đặt lại mật khẩu. Không khẳng định có MFA cho tài khoản quản trị nếu chưa có implementation tương ứng.',459:'Quản lý khoa tại User Service và môn học trong Question Service. Không mô tả một module ngành học độc lập khi chưa có contract dữ liệu tương ứng.',461:'Cấu trúc phân cấp là môn học → chương → chủ đề → đơn vị kiến thức. Quan hệ cha con và thứ tự được kiểm tra ở backend.',468:'Phân loại câu hỏi theo môn, chương, chủ đề, đơn vị kiến thức, độ khó, nguồn và trạng thái. Không giả định có module tag tùy ý nếu chưa được triển khai.',470:'Tải học liệu theo định dạng và giới hạn của backend. PDFBox/POI trích xuất nội dung; kết quả có thể thiếu công thức, bảng hoặc thứ tự đọc và cần kiểm tra.',471:'PDF được đọc bằng PDFBox; Word, Excel, PowerPoint dùng Apache POI. Tài liệu PDF không có lớp chữ có thể cần OCR ngoài đường trích xuất hiện tại.',472:'GPT/Gemini nhận prompt và ngữ cảnh để sinh đối tượng câu hỏi. Backend kiểm định cấu trúc và rule; chuyên gia quyết định tính đúng và độ phù hợp.',480:'Độ bao phủ kiến thức bằng số đơn vị kiến thức có ít nhất một câu APPROVED chia tổng đơn vị kiến thức của môn. Khi tổng bằng không phải xử lý rõ trạng thái, không tự kết luận đủ kiến thức.',481:'Số câu và chỉ tiêu dễ/trung bình/khó được báo cáo riêng theo cấu trúc. Câu nháp, chờ duyệt hoặc lưu trữ không được tính như câu APPROVED đang sử dụng.',482:'Giao diện hiển thị phần kiến thức còn thiếu và phân bố câu hỏi từ dữ liệu backend. Không khẳng định có loại biểu đồ hoặc xuất báo cáo chưa được xác minh.',
489:'Thời gian phản hồi API cần được đo theo endpoint, tải, cấu hình môi trường và phân vị. Mốc dưới 2 giây là mục tiêu tham khảo, không phải kết quả đo đã đạt.',490:'Job AI được tiếp nhận bất đồng bộ; việc dùng hàng đợi không bảo đảm mọi endpoint đều non-blocking hoặc không tranh chấp tài nguyên.',491:'Chưa có kết quả tải 100 người dùng đồng thời để công bố. Cần quy định kịch bản, thời gian thử, cấu hình và tỷ lệ lỗi trước đánh giá.',492:'Thời gian tạo sinh phụ thuộc tài liệu, model, số câu, retry và quota provider. Không cam kết mọi tài liệu hoàn tất dưới 5 phút khi chưa có phép đo.',494:'Auth lưu password_hash BCrypt, không lưu mật khẩu dạng rõ. Spring Security kiểm JWT; không có Keycloak/PKCE hoặc yêu cầu mọi mật khẩu được ủy thác ra IdP ngoài.',495:'Gateway kiểm JWT ở cổng vào; service nghiệp vụ kiểm tra lại và áp dụng rule theo dữ liệu. Gateway không có database nghiệp vụ hoặc quyết định quyền sở hữu câu hỏi.',497:'Bảo vệ XSS bằng xử lý nội dung rich text và encode hiển thị; CORS chỉ cho origin phù hợp cấu hình. Cấu hình CSRF phải gắn với cơ chế gửi credential; không tuyên bố bật CSRF token khi security chain thực tế vô hiệu hóa CSRF.',498:'HTTPS bảo vệ giao tiếp ngoài khi triển khai phù hợp. Không khẳng định tất cả REST nội bộ hoặc message broker đều đã dùng TLS/mTLS nếu chưa được cấu hình và kiểm chứng.',
534:'Bảo vệ theo chiều sâu gồm Gateway, Spring Security tại service, validation và authorization trong application/domain. JWT được cấp bởi Auth; JWKS đến từ Auth theo cấu hình, không từ Keycloak. Không có API Gateway truy cập database hoặc gánh business logic.',537:'Repository có Docker Compose cho local và workflow build/push image lên GHCR, deploy tới K3s qua self-hosted runner. Cấu hình hiện có không được trình bày thành bằng chứng mọi lần push đều vượt test hoặc có cổng duyệt production.',539:'AI Service sở hữu tài liệu, job, adapter và consumer. Không tách AI Worker deployable hoặc File Service. Question giữ taxonomy, quyền sở hữu câu hỏi và xét duyệt theo khoa.',540:'Trích xuất dùng PDFBox/POI; chuẩn bị ngữ cảnh và adapter GPT/Gemini phục vụ tạo sinh. Hệ thống lưu kết quả có cấu trúc và metadata; chưa có phép đo để khẳng định chất lượng đầu ra ổn định với mọi học liệu.',
543:'Kiến trúc gồm đúng tám Spring services: Eureka, Gateway, Auth, User, Question, Exam, AI, Notification. Trong đó Eureka/Gateway là hạ tầng ứng dụng; sáu service còn lại sở hữu các phần nghiệp vụ và database theo phạm vi trách nhiệm.',545:'React/Vite là giao diện web chính cho ba role. Địa chỉ triển khai được cung cấp là https://exam.nova.io.vn/. Không có role sinh viên làm bài trong phạm vi hiện tại.',546:'Mobile React Native/Expo sử dụng cùng API qua Gateway và có điều hướng theo role. Chức năng và mức ổn định trên Android/iOS cần kiểm tra trên thiết bị, không suy ngang bằng web từ cấu trúc thư mục.',548:'Gateway kiểm chữ ký và claim JWT bằng cấu hình JWKS của Auth, áp dụng CORS và các cơ chế bảo vệ cổng vào. Quyền chuyên môn vẫn được kiểm tra tại service sở hữu domain.',549:'API sử dụng prefix /api/v1, chẳng hạn /api/v1/auth, /api/v1/users và /api/v1/questions. Service nội bộ dùng discovery/direct REST theo contract, không vòng qua Gateway cho mọi lời gọi.',550:'Gateway hỗ trợ rate limit, correlation ID và logging an toàn theo cấu hình. Không có bảng api_logs nghiệp vụ tại Gateway; tránh mô tả mọi XSS đều được xử lý bằng một bộ lọc tại cổng vào.',551:'Sáu service nghiệp vụ phối hợp qua REST và sự kiện, cùng Eureka/Gateway tạo thành tám Spring services:',552:'Auth Service sở hữu credential, BCrypt, access JWT, refresh token, OTP và projection bảo mật cần thiết. Nó không sở hữu đầy đủ hồ sơ, avatar hoặc danh mục khoa.',553:'User Service sở hữu hồ sơ, lecturerCode, fullName, khoa, vai trò và trạng thái. Các role chính thức là SYSTEM_ADMIN, SUBJECT_ADMIN, USER; thay đổi hồ sơ/quyền được đồng bộ bằng contract hiện có.',554:'Question Service quản lý môn, chương, chủ đề, đơn vị kiến thức, câu hỏi, lựa chọn, phân công, coverage và lịch sử xét duyệt. AI job được tạo ở AI Service, không tại Question.',555:'AI Service quản lý học liệu, trích xuất, truy hồi/ngữ cảnh, GPT/Gemini, kết quả và bản ghi xử lý. Dữ liệu bền vững của module nằm trong PostgreSQL; storage giữ tệp và database giữ metadata.',556:'Consumer xử lý job nằm trong infrastructure/rabbitmq của AI Service. Consumer nhận event, kiểm tra xử lý trùng, cập nhật job và thực hiện luồng AI; không triển khai AI Worker service riêng.',558:'Exam Service quản lý ma trận, mẫu, đề và phiên bản; lấy ứng viên từ Question qua API và chỉ dùng câu đủ điều kiện APPROVED. Lưu trữ tệp được đóng gói trong module/service hiện có, không tạo File Service.',559:'Ví dụ topology thực tế của AI: ai.exchange, routing key ai.generation.requested, queue ai.generation.queue, retry queue ai.generation.retry.queue và DLQ ai.generation.dlq. Phân biệt publisher confirm với consumer ACK; idempotency vẫn cần khi redelivery.',561:'PostgreSQL có thể dùng chung một server development nhưng tách database logic theo Auth, User, Question, Exam, AI và Notification. Quan hệ nội bộ có foreign key; ID xuyên service là logical reference.',562:'Redis phục vụ dữ liệu tạm/cache. Tệp và ảnh được xử lý bởi adapter storage của module tương ứng, có quy ước Cloudinary/local theo cấu hình. Không có MongoDB, MinIO bắt buộc hoặc File Service trong kiến trúc được chốt.',
567:'RabbitMQ dùng cho sự kiện và tác vụ nền; REST vẫn dùng cho query/command cần kết quả ngay. Phát sự kiện giảm sự phụ thuộc về thời điểm xử lý nhưng không tự loại bỏ mọi liên kết hoặc mọi failure mode của hệ phân tán.',
571:'Xác thực do Auth Service quản lý; User là nguồn dữ liệu hồ sơ/quyền/khoa; Gateway và các resource service kiểm token, còn application/domain kiểm rule theo dữ liệu.',572:'Client gửi lecturerCode và mật khẩu tới endpoint đăng nhập. Sau khi kiểm BCrypt và trạng thái, Auth trả phiên theo contract. Không có chuyển hướng đăng nhập qua IdP ngoài.',574:'Access JWT dùng cho API; refresh token dùng cho làm mới theo chính sách của Auth. Trạng thái token và projection quyền cần đồng bộ; không suy rằng JWT luôn không cần bất kỳ dữ liệu server nào.',575:'Ba role SYSTEM_ADMIN, SUBJECT_ADMIN và USER được xử lý theo RBAC cùng faculty scope. Thông tin nhận từ client phải được đối chiếu danh tính đã xác thực.',577:'SYSTEM_ADMIN quản lý tài khoản, khoa, cấu hình và giám sát; không xét duyệt chuyên môn.',578:'SUBJECT_ADMIN xét duyệt câu hỏi và quản lý nội dung trong khoa được phân công; không có quyền mặc định với khoa khác.',579:'USER tạo và quản lý nội dung của mình, nhận phân công, sử dụng AI và gửi duyệt; không có luồng sinh viên làm bài trực tuyến.',580:'HTTPS được sử dụng ở cổng truy cập triển khai khi có chứng chỉ phù hợp. Bảo vệ các kết nối nội bộ là hạng mục phải kiểm tra theo cấu hình thực tế, không mặc nhiên có mTLS.',587:'REST nội bộ sử dụng xác thực theo contract từng endpoint (JWT hoặc internal service token theo cấu hình). Không in giá trị token, khóa mã hóa hoặc mật khẩu trong log và báo cáo.',596:'Bảo vệ xác thực bằng Auth/Spring Security, JWT, BCrypt, role và khoa; đồng thời kiểm tra quyền tại backend, không chỉ giao diện.',
}
for i,t in mapping.items():setp(i,t)
extra={
76:'Giải pháp sử dụng GPT/Gemini cho tạo sinh, các bộ trích xuất PDFBox/POI cho học liệu và Question Service cho quản lý nội dung. Tính đúng và chất lượng sư phạm được xem xét qua quy trình chuyên môn, không mặc định được bảo đảm bởi model hoặc tỷ lệ bao phủ.',
221:'Xuất phát từ các nhu cầu quản lý trên, em thực hiện đề tài về RabbitMQ, AI và lập trình an toàn trong HAU Exam. Phạm vi triển khai và các kết quả kiểm thử được trình bày riêng; những tác động về hiệu năng hoặc chất lượng chưa được đo không được xem là kết quả đã đạt.',
338:'Redis chỉ phục vụ dữ liệu có thể tái tạo và có vòng đời phù hợp. PostgreSQL theo service giữ dữ liệu bền vững; việc lựa chọn cache cần đối chiếu tải đọc và cơ chế làm mới thực tế.',
340:'Hình 1.8. Luồng tích hợp provider tạo sinh',
502:'Tính sẵn sàng là yêu cầu vận hành cần có giám sát và lịch sử đo. Báo cáo chưa có dữ liệu uptime đủ để xác nhận mức 99%; backup và khôi phục cũng phải có kiểm tra thực tế.',
503:'Lỗi có thể thử lại được đưa qua cơ chế retry có giới hạn và độ trễ; hết giới hạn chuyển DLQ. Queue durable, ACK và idempotency xử lý những failure mode khác nhau, không tự bảo đảm không mất/trùng trong mọi sự cố. [2]',
504:'Transaction bảo vệ tính nhất quán trong một database theo ranh giới xử lý. Giữa các service, sự kiện tạo ra đồng bộ theo thời gian và cần idempotency; không có một ACID transaction toàn cục cho toàn bộ hệ thống.',
527:'Hệ thống chia trách nhiệm thành tám Spring services: Eureka, Gateway, Auth, User, Question, Exam, AI và Notification. Sáu service nghiệp vụ sở hữu dữ liệu riêng; Eureka và Gateway không có database nghiệp vụ. REST và sự kiện là hợp đồng phối hợp, không phải truy cập chéo database. [1]',
531:'AI Service tiếp nhận yêu cầu, tạo job, phát message và trả định danh để client theo dõi. Consumer nằm trong AI Service nhận message và xử lý nền. Tải thực tế còn phụ thuộc provider, cấu hình concurrency, tài nguyên và queue backlog; không khẳng định hệ thống không thể bị nghẽn.',
466:'Lưu trữ chuyển câu hỏi sang ARCHIVED theo quyền và state machine, không hard delete ngân hàng đã duyệt. Khôi phục sử dụng trạng thái trước lưu trữ và vẫn phải được backend cho phép.',
474:'Kết quả AI được kiểm định và chuyển theo event contract thành câu nháp. Người dùng kiểm tra nội dung, chỉnh sửa và gửi duyệt theo trạng thái; không giả định mọi lô đều có bước chọn thủ công trước khi nhập.',
478:'NEED_REVISION yêu cầu người biên soạn chỉnh sửa và gửi lại theo rule; REJECTED là quyết định riêng. Lý do và lịch sử chuyển trạng thái được lưu, không gộp mọi kết quả không duyệt thành một hành động.',
485:'Thông báo có thể đi qua in-app, WebSocket hoặc email theo loại sự kiện và cấu hình. Không giả định mọi sự kiện đều gửi email; SMTP cần được xác minh độc lập với việc lưu thông báo.',
507:'Khi cần, tăng instance hoặc consumer concurrency của AI Service, kèm kiểm soát tài nguyên và quota provider. Không có AI Worker service riêng; mở rộng cần đo tác động tới database, broker và chi phí.',
509:'Hàng đợi giữ backlog và phân phối công việc theo cấu hình consumer. Tài nguyên broker vẫn hữu hạn; consumer có thể chạy đồng thời và không có bảo đảm thứ tự toàn cục cho mọi nghiệp vụ.',
512:'Workflow hiện có build/push image và deploy K3s theo trigger được khai báo. Sự tồn tại của workflow không chứng minh một commit cụ thể đã test hoặc triển khai thành công; cần kiểm tra kết quả từng run.',
514:'Ghi log có correlation ID để truy vết; không in password, JWT, OTP hoặc API key. Hệ thống log tập trung đầy đủ là hạng mục cần xác minh, không tự suy từ việc dùng SLF4J/Logback.',
517:'Mục tiêu hỗ trợ web và mobile Android/iOS theo API chung. Cần nghiệm thu responsive và thiết bị riêng trước khi kết luận trải nghiệm tương đương hoặc hoàn toàn ổn định.',
521:'2.1.5. Tổng hợp use case và tác nhân',
523:'Hình 2.1. Sơ đồ tác nhân và phạm vi chức năng',
611:'Mô tả: người dùng thuộc ba vai trò đăng nhập bằng mã giảng viên, làm mới phiên và đăng xuất theo contract của Auth. Đăng ký mới vẫn phải qua quy trình chờ duyệt.',
613:'Bảng 2.12. Kịch bản use case đăng xuất',
621:'Mô tả: giảng viên quản lý câu hỏi của mình và gửi duyệt; quản trị viên chuyên môn xử lý trong phạm vi khoa. Lưu trữ và khôi phục tuân thủ trạng thái, không đồng nghĩa hard delete.',
627:'',
631:'Mô tả: SUBJECT_ADMIN quản lý môn và cấu trúc kiến thức trong phạm vi được phép; backend kiểm tra code, quan hệ cha con và thứ tự.',
641:'Mô tả: người nhận đọc thông báo của mình, đánh dấu đã đọc và nhận realtime. Chức năng phát thông báo hệ thống hoặc broadcast có kiểm tra role và phạm vi riêng.',
651:'Mô tả: SUBJECT_ADMIN quản lý ma trận, mẫu, phiên bản đề và export trong khoa. Không có chức năng sinh viên làm bài hoặc chấm điểm trực tuyến.',
658:'Hình 2.14. Use case xử lý học liệu',
659:'Mô tả: người có quyền tải và kiểm tra học liệu; backend trích xuất theo định dạng. Không mặc định mọi tệp đề hoặc bản quét đều được biến đổi chính xác thành câu hỏi.',
660:'Bảng 2.16. Kịch bản xử lý học liệu',
664:'Hình 2.15. Luồng trích xuất và kiểm tra học liệu',
669:'Mô tả: Exam Service chọn từ ngân hàng câu hỏi APPROVED theo ma trận, kiểm tra đủ nguồn câu và tạo phiên bản. Luồng này không gọi AI để thay thuật toán chọn câu.',
679:'Mô tả: SUBJECT_ADMIN xem độ phủ theo đơn vị kiến thức có câu APPROVED và chỉ tiêu độ khó. Không diễn giải chỉ số này là bằng chứng nội dung mọi câu hỏi đều đúng.',
}
for i,t in extra.items():setp(i,t)

# Replace obsolete front lists with real Word fields, not stale page numbers.
def front():
 heading('MỤC LỤC',1);para('@@HAU_TOC@@')
 heading('DANH MỤC VIẾT TẮT',1)
 tbl(['Ký hiệu','Tên đầy đủ','Ý nghĩa trong hệ thống'],[
 ('AI','Artificial Intelligence','Hỗ trợ xử lý học liệu và tạo sinh'),('API','Application Programming Interface','Hợp đồng giao tiếp'),('JWT','JSON Web Token','Token có chữ ký, không mặc định mã hóa payload'),('RBAC','Role-Based Access Control','Phân quyền theo vai trò'),('RAG','Retrieval-Augmented Generation','Tạo sinh tăng cường truy hồi'),('TTL','Time To Live','Thời hạn dữ liệu tạm/cache'),('DLQ','Dead Letter Queue','Hàng đợi message xử lý thất bại'),('STOMP','Simple Text Oriented Messaging Protocol','Giao thức thông điệp realtime')],[2,6.2,7.8])
 heading('DANH MỤC HÌNH ẢNH',1);para('@@HAU_FIGURES@@')
 heading('DANH MỤC BẢNG BIỂU',1);para('@@HAU_TABLES@@')
replace_range(82,213,front)

replace_table(4,['Đối tượng','Role','Trách nhiệm'],[
 ('Quản trị hệ thống','SYSTEM_ADMIN','Tài khoản, khoa, role, cấu hình và giám sát; không xét duyệt chuyên môn'),('Quản trị viên chuyên môn','SUBJECT_ADMIN','Nội dung, review, phân công, coverage và bộ đề trong khoa'),('Giảng viên','USER','Học liệu, câu hỏi của mình, AI, gửi duyệt và nhận công việc')],[4,4,8])
replace_table(5,['Đối tượng','Nhu cầu chính','Ưu tiên'],[
 ('SYSTEM_ADMIN','Quản trị tài khoản/khoa và cấu hình an toàn','Cao'),('SUBJECT_ADMIN','Kiểm soát chuyên môn, phân công và độ bao phủ','Cao'),('USER','Biên soạn, học liệu, nhận việc và theo dõi kết quả','Cao')],[4,9,3])
replace_table(6,['Nhóm chức năng','Vai trò/phạm vi'],[
 ('Xác thực và hồ sơ','Ba role theo contract tài khoản'),('Quản lý khoa/tài khoản','SYSTEM_ADMIN'),('Danh mục kiến thức và phân công','SUBJECT_ADMIN theo khoa'),('Câu hỏi và AI','USER/SUBJECT_ADMIN theo quyền sở hữu và môn được phép'),('Xét duyệt và coverage','SUBJECT_ADMIN theo khoa'),('Ma trận, bộ đề và export','SUBJECT_ADMIN theo khoa'),('Thông báo, chat và Kute','Ba role theo scope chức năng')],[6,10])
replace_table(7,['Nhóm yêu cầu','Tiêu chí cần kiểm chứng'],[
 ('Hiệu năng','Đo độ trễ theo endpoint, tải, phân vị và tỷ lệ lỗi; chưa công bố mốc 100 concurrent hoặc 1000 msg/s'),('Bảo mật','JWT, role/khoa, validation, truy vấn tham số hóa, xử lý HTML và upload'),('Độ tin cậy','Idempotency, retry hữu hạn, DLQ, khôi phục sau kết nối lại; không suy ra zero-loss/exactly-once'),('Bảo trì','Tách layer, migration mới, correlation ID và log an toàn'),('Đa nền tảng','Web và mobile theo contract; kiểm tra thiết bị/responsive riêng')],[4,12])
replace_table(8,['Nhóm use case','Mô tả'],[
 ('Đăng ký và phiên','Chờ duyệt, login bằng mã giảng viên, refresh, logout, OTP đặt lại mật khẩu'),('Quản trị hệ thống','Khoa, tài khoản, gán role, cấu hình tích hợp và giám sát job'),('Danh mục kiến thức','Môn → chương → chủ đề → đơn vị kiến thức; kiểm tra cha con và thứ tự'),('Ngân hàng câu hỏi','Câu hỏi/lựa chọn/ảnh; tạo, sửa, lọc, gửi duyệt, lưu trữ và khôi phục'),('Xét duyệt','APPROVED / NEED_REVISION / REJECTED theo khoa và lưu lịch sử'),('Phân công','Chỉ tiêu tổng/độ khó, hạn, scope và tiến độ dựa trên câu được duyệt'),('Học liệu và AI','Trích xuất, job bất đồng bộ, truy hồi/ngữ cảnh, model và kết quả'),('Coverage và đề','Thống kê phần kiến thức có câu đã duyệt; lập ma trận, sinh phiên bản và export'),('Thông báo và hỗ trợ','Sự kiện, in-app/WebSocket/email, chat, broadcast, typing, Telegram theo cấu hình')],[4,12])
replace_table(9,['Mục tiêu','Giải pháp hiện tại'],[
 ('Ranh giới trách nhiệm','8 Spring services; 6 database nghiệp vụ, Gateway/Eureka không có DB nghiệp vụ'),('Bất đồng bộ','RabbitMQ; consumer AI trong AI Service; ACK/retry/DLQ theo topology'),('Bảo vệ dữ liệu','Auth/JWT/BCrypt; User làm nguồn quyền/khoa; backend kiểm domain scope'),('Lưu trữ và tệp','PostgreSQL + Flyway; storage qua adapter theo module'),('Vận hành','Docker Compose local; workflow GHCR/K3s theo repository'),('AI','PDFBox/POI, GPT/Gemini, chuẩn bị ngữ cảnh và kiểm định kết quả')],[4,12])
replace_table(10,['Thành phần','Trách nhiệm'],[
 ('Web / Mobile','React/Vite; React Native/Expo; client qua Gateway'),('Eureka','Discovery'),('Gateway','JWT, route, CORS, rate limit/correlation theo cấu hình'),('Auth','Credential, BCrypt, JWT, refresh, OTP'),('User','Hồ sơ, khoa, role và các cấu hình do User sở hữu'),('Question','Taxonomy, câu hỏi, review, phân công và coverage'),('Exam','Ma trận, mẫu, đề, phiên bản và PDF'),('AI','Tài liệu, extraction, provider, RAG, job và Kute'),('Notification','Sự kiện thông báo, email, WebSocket, chat, Telegram và contact'),('Hạ tầng','PostgreSQL, Redis và RabbitMQ; storage theo service')],[4,12])
replace_table(11,['Luồng','Producer → Consumer','Nội dung'],[
 ('Tạo job AI','AI API → consumer cùng AI Service','ai.exchange / ai.generation.requested / ai.generation.queue'),('Retry và DLQ AI','AI consumer → retry/DLQ','ai.generation.retry.queue; ai.generation.dlq theo cấu hình'),('Hoàn tất tạo sinh','AI → Question','Kết quả có cấu trúc qua contract sự kiện hiện có'),('Review và phân công','Question → Notification','Kết quả duyệt/yêu cầu sửa và giao việc'),('Đăng ký và quyền','Auth/User → service liên quan','Hồ sơ và projection bảo mật theo event contract'),('OTP reset','Auth → Notification','Email OTP; Redis do Auth quản lý TTL'),('Realtime','Notification → client','STOMP là kênh server–client, không thay RabbitMQ giữa service')],[3.7,4.6,7.7])
replace_table(12,['Chức năng','Giảng viên','Quản trị chuyên môn','Quản trị hệ thống'],[
 ('Đăng nhập, hồ sơ','Cá nhân','Cá nhân','Cá nhân'),('Tài khoản, role, khoa','Không','Không','Có'),('Môn và cấu trúc kiến thức','Đọc theo quyền','Quản lý theo khoa','Không mặc định quyền chuyên môn'),('Câu hỏi','Của mình/được phép','Theo khoa và rule','Không mặc định quyền chuyên môn'),('Gửi duyệt','Của mình','Theo rule','Không'),('Phê duyệt, yêu cầu sửa','Không','Theo khoa','Không'),('Phân công và coverage','Nhận việc','Theo khoa','Không'),('Ma trận, đề, PDF','Không','Theo khoa','Không'),('Học liệu, AI','Theo quyền','Theo quyền','Giám sát/cấu hình'),('Thông báo và chat','Theo scope','Theo scope','Theo scope'),('Broadcast','Không','USER trong khoa','Nhóm do backend xác định'),('Cấu hình tích hợp','Không','Không','Có')],[5.4,3.2,3.6,3.8])

cases={
13:('Đăng nhập','Ba role','Credential ACTIVE, chưa cần có phiên đăng nhập.','Nhập lecturerCode và mật khẩu; Auth kiểm BCrypt/trạng thái; trả phiên theo contract.','Sai credential hoặc trạng thái không cho phép → phản hồi an toàn; không cấp token.'),
14:('Đăng xuất','Ba role','Có phiên và refresh token theo contract.','Client gọi Auth/logout; backend xử lý vòng đời refresh token; client kết thúc phiên.','Không coi chỉ xóa token phía client là thu hồi backend.'),
15:('Quản lý câu hỏi','USER / SUBJECT_ADMIN theo scope','Có môn và quyền sở hữu/phạm vi phù hợp.','Tạo câu/lựa chọn; backend kiểm taxonomy, độ khó và đáp án; lưu DRAFT; sửa/gửi duyệt theo state machine.','Trái khoa, sai quan hệ hoặc chuyển trạng thái không hợp lệ → từ chối, không ghi thành công.'),
16:('Quản lý môn và cấu trúc','SUBJECT_ADMIN','Môn thuộc phạm vi cho phép.','Tạo/cập nhật danh mục; kiểm tra code, cha con, thứ tự chương; ghi dữ liệu theo transaction.','Trùng thứ tự hoặc taxonomy khác môn → lỗi kiểm định/conflict theo contract.'),
17:('Xem thông báo','Ba role','Có danh tính xác thực và thông báo của người nhận.','Đọc danh sách, đánh dấu đã đọc; WebSocket cập nhật khi có sự kiện, REST đối chiếu sau reconnect.','Không có quyền đọc/sửa thông báo của người khác; không mô tả USER tự tạo mọi thông báo hệ thống.'),
18:('Quản lý ma trận và bộ đề','SUBJECT_ADMIN','Có quyền theo khoa và ma trận hợp lệ.','Thiết lập quy tắc theo môn/độ khó; kiểm tra nguồn câu APPROVED; tạo đề và phiên bản; export theo contract.','Thiếu câu hoặc sai scope → từ chối với thông tin an toàn; không truy vấn DB Question trực tiếp.'),
19:('Xử lý học liệu','USER / SUBJECT_ADMIN theo quyền','Tệp đúng định dạng/kích thước, người dùng được phép.','Lưu metadata/storage key; PDFBox/POI trích văn bản; chuẩn bị ngữ cảnh hoặc bản nháp cấu trúc để người dùng kiểm tra.','PDF không có lớp chữ có thể yêu cầu OCR; không giả định trích mọi đề/PDF thành câu hỏi chính xác.'),
20:('Sinh bộ đề từ ngân hàng','SUBJECT_ADMIN','Đủ câu APPROVED đáp ứng quy tắc ma trận.','Exam gọi Question API, kiểm tra đủ nguồn câu, chọn và xáo theo cấu hình, lưu phiên bản và xuất PDF.','Không gọi AI để thay thuật toán lấy câu đã duyệt; câu ARCHIVED không là ứng viên hoạt động.'),
21:('Kiểm tra độ bao phủ','SUBJECT_ADMIN','Môn thuộc scope và có cấu trúc kiến thức.','Đếm knowledge item có câu APPROVED / tổng item; thống kê yêu cầu độ khó riêng; trả phần còn thiếu.','Không đồng nhất coverage với tính đúng câu hỏi; không giả định có export khi chưa xác minh.')
}
for i,(name,actor,pre,main,err) in cases.items():
 replace_table(i,['Mục','Nội dung'],[('Tên use case',name),('Tác nhân',actor),('Tiền điều kiện',pre),('Luồng chính',main),('Ngoại lệ và giới hạn',err),('Hậu điều kiện','Dữ liệu/trạng thái chỉ thay đổi khi backend xử lý thành công; quyền được kiểm tra tại service.')],[3.5,12.5])

# Schema is derived from repository migrations rather than old invented tables.
def splitcols(s):
 out=[];level=0;quote=False;start=0
 for i,c in enumerate(s):
  if c=="'":quote=not quote
  if not quote:
   if c=='(':level+=1
   elif c==')':level-=1
   elif c==',' and level==0:out.append(s[start:i].strip());start=i+1
 out.append(s[start:].strip());return out
schema={};migration_names={}
for service in ['auth-service','user-service','question-service','exam-service','ai-service','notification-service']:
 tables={};files=sorted((REPO/service/'src/main/resources/db/migration').glob('V*.sql'),key=lambda p:int(re.match('V(\d+)',p.name).group(1)))
 migration_names[service]=[f.name for f in files]
 for f in files:
  sql=re.sub(r'--[^\n]*','',f.read_text(encoding='utf-8-sig'))
  for m in re.finditer(r'CREATE\s+TABLE\s+(?:IF NOT EXISTS\s+)?(\w+)\s*\(',sql,re.I):
   pos=m.end();level=1;i=pos
   while i<len(sql) and level:
    if sql[i]=='(':level+=1
    elif sql[i]==')':level-=1
    i+=1
   cols={}
   for v in splitcols(sql[pos:i-1]):
    cm=re.match(r'(\w+)\s+(.+)',v,re.S)
    if cm and cm.group(1).upper() not in ['CONSTRAINT','PRIMARY','UNIQUE','CHECK','FOREIGN']:cols[cm.group(1)]=re.sub(r'\s+',' ',cm.group(2))
   tables[m.group(1)]=cols
  for m in re.finditer(r'ALTER\s+TABLE\s+(\w+)\s+ADD\s+COLUMN\s+(?:IF NOT EXISTS\s+)?(\w+)\s+([^;]+)',sql,re.I):
   if m.group(1) in tables:tables[m.group(1)][m.group(2)]=re.sub(r'\s+',' ',m.group(3))
 schema[service]=tables
(ROOT/'schema_snapshot.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2),encoding='utf8')

def database_section():
 heading('2.4. Thiết kế cơ sở dữ liệu',2)
 para('Phần này mô tả các bảng thực có trong chuỗi migration của sáu service sở hữu dữ liệu. Eureka và Gateway không có database nghiệp vụ. Các ID xuyên service là tham chiếu logic; không tạo foreign key từ Question sang User hoặc từ Exam sang Question.')
 para('Migration là nguồn định nghĩa schema; một số bảng hạ tầng như processed_events xuất hiện độc lập trong nhiều database. Danh sách dưới đây không phải ERD của một database dùng chung. Không có File Service, AI Worker Database hoặc collection MongoDB trong triển khai được chốt.')
 tbl(['Service','Database logic','Nhóm dữ liệu'],[(s.replace('-service','').title(),s.replace('-service','')+'_db',', '.join(t.keys())) for s,t in schema.items()],[2,2.3,11.7])
 detail={'auth-service':['auth_accounts','refresh_tokens'], 'user-service':['user_profiles','faculties'], 'question-service':['subjects','chapters','topics','knowledge_items','questions','question_options','question_review_history','question_assignments'], 'exam-service':['exam_matrices','exam_matrix_rules','exam_versions'], 'ai-service':['documents','ai_jobs','ai_results','ai_generation_traces'], 'notification-service':['notifications','contact_requests','email_settings','support_conversations','support_messages']}
 for k,(service,tables) in enumerate(schema.items(),1):
  heading(f'2.4.{k}. {service.replace("-service", "").title()} Service',3)
  texts={
  'auth-service':'Credential tách khỏi hồ sơ. password_hash lưu băm BCrypt; refresh token phải được bảo vệ theo implementation. Không ghi mật khẩu hoặc token thật trong mô tả schema.',
  'user-service':'User là nguồn sự thật của fullName, lecturerCode, role, faculty và trạng thái. faculty_id là logical reference; danh mục khoa do User sở hữu. Các cấu hình Cloudinary/branding thuộc module quản trị hiện tại.',
  'question-service':'Taxonomy là subject → chapter → topic → knowledge item. Question giữ assignment_id và creator; history ghi hành động, trạng thái trước/sau, nhận xét và thời gian. archived_from_status giữ trạng thái trước lưu trữ để khôi phục theo rule.',
  'exam-service':'Ma trận và quy tắc mô tả yêu cầu chọn câu. Đề và phiên bản lưu kết quả lựa chọn/xáo theo contract. Question ID là tham chiếu logic; dữ liệu ứng viên được lấy qua API, không dùng FK sang Question DB.',
  'ai-service':'documents giữ metadata và storage_key thay binary. ai_jobs/ai_results mô tả tác vụ và JSON đã kiểm định; ai_generation_traces lưu provider/model, ngữ cảnh và đoạn truy hồi, không lưu API key hoặc vector thô trong trường nghiên cứu.',
  'notification-service':'Thông báo, liên hệ, cài đặt email, chat và Telegram thuộc Notification. Trả lời liên hệ phải lấy email từ bản ghi Contact và ghi nhận kết quả gửi đúng semantics; không coi thao tác lưu nội dung là SMTP đã chấp nhận.'}
  para(texts[service])
  para('Nguồn schema: '+service+'/src/main/resources/db/migration, từ '+migration_names[service][0]+' đến '+migration_names[service][-1]+'.')
  for name in detail[service]:
   if name not in tables:continue
   para('Bảng '+name, 'TableCaption')
   rows=[]
   for col,definition in tables[name].items():
    definition=definition.split(' ADD CONSTRAINT')[0]
    rows.append((col,definition))
   tbl(['Cột','Kiểu và ràng buộc khai báo'],rows,[5.1,10.9])
  if service=='question-service':para('Ví dụ invariant: easy + medium + hard bằng required_question_count; đối tượng được giao và taxonomy phải hợp lệ trong môn. Hoàn thành dựa trên câu APPROVED thỏa yêu cầu, không chỉ bản nháp được tạo.')
 para('Các mô tả cột trên là lược trích từ migration; phần cấu hình, chỉ mục và ràng buộc CHECK đầy đủ cần đối chiếu tệp SQL tương ứng. Không tự chạy SQL hoặc reset dữ liệu để tạo minh chứng báo cáo.')
replace_range(684,805,database_section)

# Expand the original implementation placeholders with repository-grounded text.
implementations={
809:('3.2.1. Đăng ký và duyệt tài khoản','Client gửi thông tin đăng ký; Auth tạo credential chờ duyệt và User quản lý hồ sơ theo sự kiện. Quản trị hệ thống duyệt theo workflow; sau khi trạng thái được đồng bộ, tài khoản ACTIVE mới có thể đăng nhập. Cần kiểm tra cả trường hợp chưa duyệt, bị khóa và lỗi đồng bộ.'),
810:('3.2.2. Đăng nhập và quản lý phiên','Biểu mẫu dùng mã giảng viên và mật khẩu. Auth kiểm credential, cấp access JWT/refresh token; các yêu cầu tiếp theo qua Gateway và service. Luồng refresh/logout/change-password thuộc Auth, không đưa thông tin credential vào User profile API.'),
811:('3.2.3. Dashboard theo vai trò','Dashboard hiển thị dữ liệu backend theo role. Quản trị hệ thống xem hiện diện, người dùng/khoa và tài khoản chờ duyệt; đã bỏ thẻ tổng câu hỏi không phù hợp. Chi tiết online dùng danh tính/ảnh thật qua tra cứu theo lô, không lấy số tab làm số người.'),
812:('3.2.4. Vòng đời và yêu cầu chỉnh sửa câu hỏi','Câu hỏi có DRAFT, PENDING_REVIEW, APPROVED, NEED_REVISION, REJECTED và ARCHIVED. Transition được domain kiểm tra. Lịch sử lưu người thao tác, hành động, trạng thái trước/sau, lý do và thời điểm; giao diện giải tên actor qua directory.'),
813:('3.2.5. Danh mục khoa và kiến thức','User sở hữu khoa; Question sở hữu môn/chương/chủ đề/đơn vị kiến thức. Quyền và quan hệ cha con được backend kiểm tra. Chuỗi chương cần 1…N, kết hợp transaction và ràng buộc uniqueness, không chỉ validation phía giao diện.'),
814:('3.2.6. Người dùng và quản trị viên chuyên môn','Quản trị hệ thống duyệt, khóa/mở, gán vai trò và khoa theo contract. Trang chi tiết khoa có gán/đổi SUBJECT_ADMIN. Tên, ảnh, mã giảng viên và email hiển thị từ User, không dùng UUID làm tên thông thường.'),
815:('3.2.7. Phân quyền nghiệp vụ','Role giới hạn chức năng; faculty và quyền sở hữu giới hạn bản ghi. Review khác khoa phải bị từ chối, ngay cả khi người gọi tạo HTTP request trực tiếp. SYSTEM_ADMIN không được hiểu là tự có quyền duyệt chuyên môn.'),
816:('3.2.8. Thông báo và liên hệ','Sự kiện tạo phân công và kết quả xét duyệt được Notification xử lý để lưu in-app và cập nhật WebSocket theo người nhận. Email kiểm tra và Contact Reply dùng cấu hình email hiện có; cần log SMTP xác nhận riêng trước khi kết luận gửi thành công.'),
817:('3.2.9. Trợ lý Kute','AI Service chứa hội thoại trợ lý, học liệu/knowledge và cấu hình model. Cần kiểm tra quyền tài liệu, trạng thái chunk và hành vi khi provider không sẵn sàng. Câu trả lời phải thể hiện giới hạn khi thiếu dữ liệu, không dùng fallback chung để giả thành công.'),
818:('3.2.10. Học liệu và trích xuất','DocumentExtractorStrategies lựa chọn PDFBox, POI hoặc bộ đọc văn bản theo MIME/phần mở rộng. File lưu qua storage adapter, database giữ metadata. Cần kiểm tra văn bản trích xuất, công thức, bảng và tài liệu quét trước khi dùng cho AI.'),
819:('3.2.11. Tạo sinh và truy hồi bằng chứng','GenerationContextService chuẩn bị nguồn và các chế độ ngữ cảnh. Đường tạo sinh có cửa sổ theo khoảng trắng với overlap; default 500/80 và top-k 3 theo implementation. Không mô tả mọi đường chunk tài liệu/Kute đều dùng cùng thuật toán. CoverageRetriever, EvidenceContract và EvidenceProbe bổ sung lựa chọn/kiểm định theo chế độ.'),
820:('3.2.12. Xét duyệt câu hỏi AI','Kết quả AI được kiểm định trước khi nhập dưới dạng câu nháp. SUBJECT_ADMIN cùng khoa kiểm nội dung, đáp án và lý do trước duyệt. EvidenceContract kiểm trích dẫn hiện diện và cấu trúc giải thích; nó chưa chứng minh ngữ nghĩa suy ra đáp án hoặc hiệu quả phương án nhiễu.'),
821:('3.2.13. Phân công và độ bao phủ','QuestionAssignmentService kiểm scope, taxonomy và yêu cầu độ khó. Giao diện công việc cho USER hiển thị môn, người giao, hạn, số đã tạo/đã duyệt và trạng thái. CoverageService tính knowledge coverage theo câu APPROVED và báo chỉ tiêu độ khó riêng; luồng giao việc đến cập nhật hoàn thành vẫn cần E2E có dữ liệu thực.'),
823:('3.3.1. Đăng nhập và điều hướng theo vai trò','Mobile dùng Expo Router, React Native và cùng API contract. Các màn hình phải lấy danh tính xác thực để chọn điều hướng, nhưng backend vẫn là nơi thực thi authorization. Chưa kết luận ổn định Android/iOS từ việc web build thành công.'),
824:('3.3.2. Thông báo và cập nhật dữ liệu','Ứng dụng có phần thông báo và tích hợp realtime. Cần nghiệm thu phiên đăng nhập, reconnect, số chưa đọc và đối chiếu REST trên thiết bị; trạng thái push nền phụ thuộc cấu hình và quyền hệ điều hành.'),
825:('3.3.3. Hồ sơ và nhận diện hiển thị','Dữ liệu profile do User cung cấp. Bộ màu chung đã khai báo primary xanh HAU #134D8B; cần rà toàn màn hình để tránh màu cũ còn hardcode. Thiết lập giao diện không được làm yếu cơ chế bảo vệ token.'),
826:('3.3.4. Câu hỏi và công việc được giao','Có các màn hình câu hỏi, tạo/sửa, review và assignment. Cần kiểm tra upload, bàn phím, cuộn, thông báo lỗi và thao tác theo vai trò trên thiết bị thật hoặc giả lập trước nghiệm thu.'),
827:('3.3.5. Kute và API dùng chung','Trợ lý sử dụng cùng backend AI theo contract, không tạo business rule riêng tại client. Khi provider lỗi hoặc tài liệu chưa sẵn sàng, giao diện cần báo trạng thái thực và cho phép thử lại phù hợp.')
}
for i,(title,text) in implementations.items():
 setp(i,title);p=para(text);ps[i]._p.addnext(p._p)
setp(828,'3.4. Kiểm thử và triển khai hệ thống');ps[828].style='Heading 2'

def verification():
 heading('3.4.1. Kết quả kiểm thử đã lưu',3)
 para('Báo cáo phân biệt kết quả có log với kịch bản cần chạy. Không giữ các mô tả cũ “12 test bảo mật đều đạt”, throughput 500–1000 msg/s hoặc zero-loss khi chưa có artifact kiểm chứng. Không chạy lại Docker hay deploy chỉ để biên tập tài liệu.')
 rows=[]
 import xml.etree.ElementTree as ET
 for s in ['auth-service','user-service','question-service','exam-service','ai-service','notification-service']:
  files=list((REPO/s/'target/surefire-reports').glob('TEST-*.xml'));n=f=e=k=0
  for file in files:
   r=ET.parse(file).getroot();n+=int(r.get('tests',0));f+=int(r.get('failures',0));e+=int(r.get('errors',0));k+=int(r.get('skipped',0))
  rows.append((s,str(n),str(f),str(e),str(k)))
 para('Bảng kết quả Surefire còn lưu trong workspace. Các tệp có thể đến từ nhiều lần chạy; không cộng thành một lần root reactor hoặc nghiệm thu runtime mới.')
 tbl(['Service','Tests','Fail','Error','Skip'],rows,[7,2.3,2.3,2.3,2.3])
 para('Lần kiểm thử AI tập trung ngày 15/11/2026 có 16/16 test thành công: chuẩn bị ngữ cảnh 5, coverage 4, evidence 5, probe 2. Log: docs/Bao/.article-work/compact-evidence-tests.log. Đây là test phần mềm dùng fixture, không phải số liệu chất lượng GPT/Gemini trên corpus thực.')
 heading('3.4.2. Kịch bản hồi quy và an toàn',3)
 tbl(['Kịch bản','Kết quả cần chứng minh','Trạng thái báo cáo'],[
 ('Đăng ký/phiên','Chờ duyệt, ACTIVE, refresh/logout đúng vòng đời','Cần chạy lại trên bản hiện tại'),('Review và khoa','Cùng khoa được phép; khác khoa bị từ chối','Cần E2E ghi request/status'),('Phân công','11/10 bị từ chối; 1+5+4=10 hợp lệ; progress theo APPROVED','Có rule/test; cần chuỗi runtime'),('Archive/Exam','Archive xem được, restore đúng state; không chọn câu lưu trữ','Có implementation; cần hồi quy'),('Chat/realtime','Tin đầu tiên, ảnh, broadcast đúng scope, không trùng và reconnect','Cần nghiệm thu thực tế'),('Email/model/chunk','SMTP accepted; model dùng thật; trạng thái chunk hợp lệ không 500','Cần bằng chứng tích hợp'),('Mobile','Ba role, màu xanh, phiên, upload và layout trên thiết bị','Chưa nghiệm thu đầy đủ')],[4,7.2,4.8])
 para('Với CSRF, security chain hiện có vô hiệu hóa CSRF cho API stateless; refresh gửi theo JSON contract. Không kết luận an toàn CSRF tuyệt đối: thay đổi sang cookie tự động đính kèm credential cần đánh giá lại. CORS không ngăn client ngoài trình duyệt và không thay authentication.')
 heading('3.4.3. Kế hoạch đo RabbitMQ',3)
 para('Thiết kế phép đo cần ghi cấu hình máy, broker, queue, consumer concurrency/prefetch, payload, thời gian chạy và tỷ lệ lỗi. Chạy các mức tải tăng dần, đo publish/consume throughput, độ trễ đầu-cuối, backlog và retry/DLQ. Khi consumer ngắt kết nối, đối chiếu eventId trước/sau để phát hiện lặp hoặc mất; không suy ra exactly-once chỉ từ ACK.')
 para('Chưa có log tải xác nhận các ngưỡng 100, 500 hoặc 1000 message/giây trong đợt biên tập. Các ngưỡng nếu được dùng sau này phải là đầu vào kịch bản và được so với số đo thực, không phải kết quả mô phỏng được ghi là đã đạt.')
 heading('3.4.4. Docker Compose và cấu hình triển khai',3)
 para('docker-compose.yml định nghĩa web, PostgreSQL, Redis, RabbitMQ và tám Spring services: tổng cộng 12 service Compose. Có volume theo dữ liệu hiện có và healthcheck; file cấu hình không đồng nghĩa 12 container đang healthy tại thời điểm đọc báo cáo. Không xóa volume hoặc đưa secret vào tài liệu.')
 heading('3.4.5. Workflow CI/CD trong repository',3)
 para('backend-services-ci.yml phát hiện service thay đổi, build/push image GHCR theo SHA/latest và deploy tới K3s qua self-hosted runner; eureka-ci.yml xử lý Eureka riêng. Có bước chờ rollout và chẩn đoán lỗi. Không mô tả staging/manual approval/Slack hoặc bộ 4 job test song song khi workflow thực tế không có các bước đó.')
 para('Địa chỉ web được cung cấp là https://exam.nova.io.vn/. Kiểm tra live, SMTP, model/provider và tình trạng rollout là hoạt động nghiệm thu riêng, không được suy từ URL hoặc nội dung YAML.')
replace_range(829,860,verification)

def conclusion():
 heading('CHƯƠNG 4: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN',1)
 heading('4.1. Những nội dung đã thực hiện',2)
 para('Đồ án đã có nền tảng tám Spring services, web React và ứng dụng mobile Expo. Các nhóm nghiệp vụ chính gồm tài khoản/khoa, taxonomy, câu hỏi và xét duyệt, phân công và coverage, ma trận/bộ đề, học liệu/AI và thông báo. Những thành phần này được mô tả theo mã nguồn hiện có, không đồng nghĩa đã nghiệm thu hoàn chỉnh mọi luồng.')
 para('Đã hiện thực hóa xử lý job qua RabbitMQ, kiểm soát role và khoa ở backend, phân biệt Auth với User và giữ quyền xét duyệt ngoài AI. Kết quả kiểm thử tập trung chứng minh một số thuộc tính phần mềm như validation, Unicode, ánh xạ lựa chọn và kiểm tra bằng chứng.')
 heading('4.2. Hạn chế',2)
 para('Chưa có phép đo tải và đánh giá bảo mật toàn diện để khẳng định các ngưỡng hiệu năng hoặc an toàn tuyệt đối. Một số tích hợp cần cấu hình hợp lệ và chứng cứ runtime: SMTP, provider/model, storage, chat/reconnect và thông báo. Mobile chưa được nghiệm thu đầy đủ trên thiết bị.')
 para('Trích xuất có thể sai thứ tự đọc, thiếu bảng/công thức hoặc yêu cầu OCR. Truy hồi từ vựng có thể bỏ sót diễn đạt tương đương. Trích dẫn có thật không tự chứng minh đáp án đúng; kiểm tra tự động không thay chuyên gia. Chưa có thực nghiệm độc lập để công bố phần trăm tăng chất lượng hoặc giảm công biên soạn.')
 heading('4.3. Công việc tiếp theo',2)
 para('Ưu tiên nghiệm thu chuỗi phân công → tạo/gửi câu hỏi → duyệt → cập nhật progress; kiểm tra lưu trữ/khôi phục và điều kiện ứng viên đề. Sau đó hoàn thiện kiểm thử email/model/chunk, chat và scope, mobile/responsive, rồi chạy regression có log và ngày/môi trường rõ ràng.')
 para('Về phát triển, cải thiện trích xuất, đánh giá truy hồi trên học liệu được phép dùng và thu thập đánh giá chuyên gia có thể giúp kiểm chứng tiện ích thực tế. Các hướng nâng cao phải nằm trong ranh giới service hiện tại và có bằng chứng đánh giá trước khi công bố hiệu quả.')
replace_range(860,874,conclusion)

refs=[
'[1] Tài liệu kiến trúc và quy tắc dự án HAU Exam: AGENTS.md; docs/01-KIEN-TRUC-HE-THONG.md; docs/ARCHITECTURE.md. Đối chiếu mã nguồn ngày 20/11/2026.',
'[2] RabbitMQ. Consumer Acknowledgements and Publisher Confirms. https://www.rabbitmq.com/docs/confirms. Truy cập 20/11/2026.',
'[3] Spring Security. OAuth 2.0 Resource Server JWT. https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html. Truy cập 20/11/2026. Việc dùng Resource Server không đồng nghĩa hệ thống dùng Keycloak.',
'[4] PostgreSQL. JSON Types. https://www.postgresql.org/docs/current/datatype-json.html. Truy cập 20/11/2026. Phiên bản database triển khai được xác định riêng trong Compose.',
'[5] HAU Exam. Schema và migration của Auth, User, Question, Exam, AI và Notification: các thư mục src/main/resources/db/migration trong repository.',
'[6] HAU Exam. Xử lý tài liệu và tạo sinh: ai-service/.../DocumentExtractorStrategies.java; GenerationContextService.java; AiJobProcessor.java; CoverageRetriever.java; EvidenceContract.java; EvidenceProbe.java.',
'[7] HAU Exam. Quy tắc nghiệp vụ: question-service/.../Question.java; QuestionAssignmentService.java; CoverageService.java; exam-service/.../MatrixService.java và ExamGenerationService.java.',
'[8] HAU Exam. Cấu hình đóng gói và workflow: docker-compose.yml; .github/workflows/backend-services-ci.yml; .github/workflows/eureka-ci.yml.',
'[9] HAU Exam. Báo cáo kiểm thử đã lưu: các target/surefire-reports; docs/Bao/.article-work/compact-evidence-tests.log (15/11/2026). Không coi là phép đo runtime mới.'
]
for i in range(875,886):
 if ps[i]._p.getparent() is not None:ps[i]._p.getparent().remove(ps[i]._p)
for text in refs:para(text)

# Number use-case subheadings consistently, including the originally missing parent.
setp(607,'2.3.3. Thiết kế chức năng đăng nhập và đăng xuất')
setp(608,'2.3.3.1. Biểu đồ use case đăng nhập và đăng xuất');setp(614,'2.3.3.2. Luồng xác thực và quản lý phiên')
setp(617,'2.3.4. Thiết kế chức năng quản lý câu hỏi');setp(618,'2.3.4.1. Biểu đồ use case quản lý câu hỏi');setp(624,'2.3.4.2. Luồng xử lý câu hỏi')
p=heading('2.3.5. Thiết kế chức năng quản lý môn học',3);ps[628]._p.addprevious(p._p)
for i,text in {628:'2.3.5.1. Biểu đồ use case quản lý môn học',634:'2.3.5.2. Luồng kiểm tra cấu trúc kiến thức',637:'2.3.6. Thiết kế chức năng thông báo',638:'2.3.6.1. Biểu đồ use case thông báo',644:'2.3.6.2. Luồng sự kiện và chuyển phát',647:'2.3.7. Thiết kế quản lý ma trận và bộ đề',648:'2.3.7.1. Use case quản lý ma trận và bộ đề',654:'2.3.7.2. Luồng chọn câu hỏi đủ điều kiện',656:'2.3.8. Thiết kế xử lý học liệu',657:'2.3.8.1. Use case xử lý học liệu',662:'2.3.8.2. Luồng trích xuất và kiểm tra nguồn',665:'2.3.9. Thiết kế sinh phiên bản đề',666:'2.3.9.1. Use case sinh phiên bản đề',672:'2.3.9.2. Luồng tạo sinh bộ đề từ ma trận',675:'2.3.10. Thiết kế kiểm tra độ bao phủ',676:'2.3.10.1. Use case kiểm tra độ bao phủ',682:'2.3.10.2. Luồng tính độ bao phủ'}.items():setp(i,text)

diagrams={283:'architecture',294:'rabbit',332:'redis',339:'providers',344:'providers',349:'auth',522:'roles',563:'architecture',601:'roles',609:'auth',615:'auth',619:'question',625:'question',629:'catalog',635:'catalog',639:'notification',645:'notification',649:'exam',655:'exam',657:'extract',663:'extract',667:'exam',673:'exam',677:'coverage',682:'coverage',807:'architecture'}
diagrams.update({609:'uc_auth',619:'uc_question',629:'uc_catalog',639:'uc_notification',649:'uc_exam',657:'uc_extract',667:'uc_exam',677:'uc_coverage'})
for i,name in diagrams.items():
 p=ps[i]
 if p._p.getparent() is None:continue
 for e in list(p._p.xpath('.//w:drawing|.//w:pict')):
  parent=e.getparent();parent.remove(e)
 pic=para();pic.alignment=WD_ALIGN_PARAGRAPH.CENTER
 pic.add_run().add_picture(str(ROOT/'figures'/(name+'.png')),width=Cm(15))
 # Picture comes after explanatory paragraph/heading, before its caption.
 p._p.addnext(pic._p)

# Fonts, typography, spelling and paragraph roles.
for name in ['FigureCaption','TableCaption']:
 if name not in d.styles:d.styles.add_style(name,1)
 d.styles[name].base_style=d.styles['Caption']
for st in d.styles:
 if st.type==1:
  st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
  st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
  if st.name=='Normal':st.font.size=Pt(13);st.paragraph_format.line_spacing=1.5;st.paragraph_format.space_after=Pt(6);st.paragraph_format.first_line_indent=Cm(.75)
for name,size in [('Heading 1',16),('Heading 2',14),('Heading 3',13),('Heading 4',13)]:
 st=d.styles[name];st.font.size=Pt(size);st.font.bold=True
 st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(10);st.paragraph_format.space_after=Pt(6);st.paragraph_format.first_line_indent=Cm(0)
d.styles['Heading 1'].paragraph_format.page_break_before=True
d.styles['Title'].font.size=Pt(16);d.styles['Title'].font.bold=True
d.styles['FrontHeading'].base_style=d.styles['Heading 1'];d.styles['FrontHeading'].font.size=Pt(16)
outline=OxmlElement('w:outlineLvl');outline.set(qn('w:val'),'9');d.styles['FrontHeading'].element.get_or_add_pPr().append(outline)
for name in ['FigureCaption','TableCaption']:
 st=d.styles[name];st.font.size=Pt(12);st.font.bold=True;st.paragraph_format.first_line_indent=Cm(0);st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.15
 d.styles[name].paragraph_format.keep_with_next=(name=='TableCaption')
replacements={'usercase':'use case','Usecasse':'use case','Use Case':'use case','Use case':'use case','usecase':'use case','Ngươi dùng':'Người dùng','Người dùng Nhung':'Người dùng','Kiến Trúc Hà Nội':'Kiến trúc Hà Nội','tỉ lệ':'tỷ lệ','Postgresql':'PostgreSQL','ChatBot Ai':'Chatbot AI','JWT Token':'JWT'}
for p in d.paragraphs:
 if p._p.getparent() is None:continue
 for r in p.runs:
  text=r.text
  for a,b in replacements.items():text=text.replace(a,b)
  # Discard old numeric citations whose bibliography no longer matches.
  if p in ps and p.style.name not in ['FigureCaption','TableCaption'] and not text.lstrip().startswith('[') and p not in [ps[503],ps[527]]:text=re.sub(r'\[(?:\d+[ ,]*)+\]','',text)
  if text!=r.text:r.text=text
  r.font.name='Times New Roman';r.font.color.rgb=RGBColor(0,0,0)
  r._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
  if r.font.size and r.font.size.pt>20 and not p._p.xpath('.//w:drawing'):r.font.size=Pt(18)
 p.paragraph_format.widow_control=True
 if p.style.name=='Normal' and p.text.strip():
  p.paragraph_format.line_spacing=1.5;p.paragraph_format.first_line_indent=Cm(.75);p.paragraph_format.space_after=Pt(6);p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
 if p.style.name.startswith('Heading'):
  ptext=re.sub(r'^(\d+(?:\.\d+){1,3})\s+',r'\1. ',p.text)
  if ptext!=p.text:p.text=ptext
  level=int(p.style.name[-1]) if p.style.name[-1].isdigit() else 1
  if level<=4:p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.keep_with_next=True
 if p.text.strip().startswith('Hình '):p.style='FigureCaption';p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 if p.text.strip().startswith('Bảng '):p.style='TableCaption';p.alignment=WD_ALIGN_PARAGRAPH.LEFT
 if p.style.name in ['Heading 5','Heading 6'] and not p.text.strip():p.style='Normal'

# Give new tables captions and keep captions out of the heading hierarchy.
in_main=False
for element in list(d.element.body):
 if element.tag==qn('w:p'):
  from docx.text.paragraph import Paragraph
  pp=Paragraph(element,d)
  if pp.text.startswith('CHƯƠNG 1'):in_main=True
 elif element.tag==qn('w:tbl') and in_main:
  previous=element.getprevious()
  while previous is not None and not ''.join(previous.itertext()).strip():previous=previous.getprevious()
  if previous is None or not previous.xpath('./w:pPr/w:pStyle[@w:val="TableCaption"]'):
   from docx.table import Table
   tt=Table(element,d);heads=[c.text for c in tt.rows[0].cells]
   desc='Tổng hợp dữ liệu theo service' if heads[0]=='Service' else 'Các kịch bản kiểm thử cần đối chiếu' if heads[0]=='Kịch bản' else 'Thông tin thiết kế và triển khai'
   cap=para('Bảng '+desc,'TableCaption');element.addprevious(cap._p)

# Normalize numbering of all figure/table captions per chapter.
chap=0;fig=tab=0
for p in d.paragraphs:
 m=re.match(r'CHƯƠNG (\d+)',p.text)
 if m:chap=int(m.group(1));fig=tab=0
 if p.style.name=='FigureCaption':
  fig+=1;text=re.sub(r'^Hình\s+\d+\.\d+\.?\s*','',p.text)
  text=text.replace('Hình ảnh ','').replace('hình ảnh ','').replace('biểu đồ tuần tự','luồng xử lý')
  text=text[:1].upper()+text[1:]
  p.text=f'Hình {chap}.{fig}. {text}'
 if p.style.name=='TableCaption':
  tab+=1;text=re.sub(r'^Bảng\s+\d+\.\d+\.?\s*','',p.text)
  p.text=f'Bảng {chap}.{tab}. {text}'

for t in d.tables:
 if t._tbl in [ts[0]._tbl,ts[1]._tbl]:continue
 t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for ri,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr()
  if pr.find(qn('w:cantSplit')) is None:pr.append(OxmlElement('w:cantSplit'))
  for e in list(pr.findall(qn('w:trHeight'))):pr.remove(e)
  if ri==0:pr.append(OxmlElement('w:tblHeader'))
  for c in row.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;cp=c._tc.get_or_add_tcPr()
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   cp.append(borders)
   mar=OxmlElement('w:tcMar')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:w'),'80');e.set(qn('w:type'),'dxa');mar.append(e)
   cp.append(mar)
   if ri==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9EFF5');cp.append(shade)
   for p in c.paragraphs:
    p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.08;p.paragraph_format.space_after=Pt(3)
    if ri<2:p.paragraph_format.keep_with_next=True
    for r in p.runs:
     text=r.text
     for a,b in replacements.items():text=text.replace(a,b)
     r.text=text;r.font.name='Times New Roman';r.font.size=Pt(11.5);r.font.color.rgb=RGBColor(0,0,0)
     if ri==0:r.bold=True

# Cover pages: double black page border, kept off body pages.
for i,s in enumerate(d.sections):
 s.page_width=Cm(21);s.page_height=Cm(29.7);s.top_margin=Cm(2.5);s.bottom_margin=Cm(2.5);s.left_margin=Cm(3);s.right_margin=Cm(2)
 for old in list(s._sectPr.findall(qn('w:pgBorders'))):s._sectPr.remove(old)
 if i<2:
  from docx.enum.section import WD_SECTION_START
  s.start_type=WD_SECTION_START.NEW_PAGE;s.different_first_page_header_footer=False
  border=OxmlElement('w:pgBorders');border.set(qn('w:offsetFrom'),'page')
  for edge in ['top','left','bottom','right']:
   e=OxmlElement('w:'+edge)
   for k,v in {'val':'double','sz':'12','space':'24','color':'000000'}.items():e.set(qn('w:'+k),v)
   border.append(e)
  border.set(qn('w:display'),'allPages')
  s._sectPr.insert(list(s._sectPr).index(s._sectPr.find(qn('w:pgMar')))+1,border)
  s.header.is_linked_to_previous=False
  for p in s.header.paragraphs:p.clear()
  s.footer.is_linked_to_previous=False
  for p in s.footer.paragraphs:p.clear()
for i in [2,20]:setp(i,'')
for i in [0,18]:
 setp(i,'TRƯỜNG ĐẠI HỌC KIẾN TRÚC HÀ NỘI')
 for r in ps[i].runs:r.bold=True;r.font.size=Pt(14)
for tt in ts[:2]:
 while len(tt.rows)<4:tt.add_row()
 entries=[('SINH VIÊN THỰC HIỆN:','ĐINH QUỐC BẢO'),('MÃ SINH VIÊN:','2255010017'),('LỚP:','22CN2'),('GIẢNG VIÊN HƯỚNG DẪN:','TS. TRẦN TRUNG')]
 for row,(a,b) in zip(tt.rows,entries):
  row.cells[0].text=a;row.cells[1].text=b
  for j,c in enumerate(row.cells):
   for p in c.paragraphs:
    p.paragraph_format.line_spacing=1.1;p.paragraph_format.space_after=Pt(5);p.paragraph_format.first_line_indent=Cm(0)
    p.alignment=WD_ALIGN_PARAGRAPH.RIGHT if j==0 else WD_ALIGN_PARAGRAPH.LEFT
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=True
# No random blank paragraphs or old hand-authored page gaps in the main matter.
for p in list(d.paragraphs):
 if p._p in [x._p for x in ps[:36]]:continue
 if not p.text.strip() and not p._p.xpath('.//w:drawing|.//w:pict|.//w:fldChar|.//w:instrText|.//w:br|./w:pPr/w:sectPr'):
  p._p.getparent().remove(p._p)
for p in ps[:36]:
 if p._p.getparent() is None:continue
 p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.15;p.paragraph_format.space_after=Pt(6);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for r in p.runs:r.font.name='Times New Roman';r.font.color.rgb=RGBColor(0,0,0)

# Keep each figure with its caption, and place captions below the figure.
from docx.text.paragraph import Paragraph
for pp in list(d.paragraphs):
 if pp.style.name!='FigureCaption':continue
 following=pp._p.getnext();previous=pp._p.getprevious()
 if following is not None and following.tag==qn('w:p') and following.xpath('.//w:drawing|.//w:pict') and not (previous is not None and previous.xpath('.//w:drawing|.//w:pict')):
  following.addnext(pp._p)
 previous=pp._p.getprevious()
 if previous is not None and previous.tag==qn('w:p') and previous.xpath('.//w:drawing|.//w:pict'):
  Paragraph(previous,d).paragraph_format.keep_with_next=True
 pp.paragraph_format.keep_with_next=False;pp.paragraph_format.keep_together=True

# Restrict the contents index to chapters and references; update on opening.
bm=OxmlElement('w:bookmarkStart');bm.set(qn('w:id'),'9001');bm.set(qn('w:name'),'MainText');ps[213]._p.insert(1,bm)
be=OxmlElement('w:bookmarkEnd');be.set(qn('w:id'),'9001');d.paragraphs[-1]._p.append(be)
for p in d.paragraphs:
 if p.text in ['MỤC LỤC','DANH MỤC VIẾT TẮT','DANH MỤC HÌNH ẢNH','DANH MỤC BẢNG BIỂU']:
  p.style='Title';p.paragraph_format.page_break_before=True;p.paragraph_format.first_line_indent=Cm(0)
in_main=False
for p in d.paragraphs:
 if p.text.startswith('CHƯƠNG 1'):in_main=True
 if not in_main and p.style.name.startswith('Heading'):
  p.style='FrontHeading';p.alignment=WD_ALIGN_PARAGRAPH.CENTER

# One front-matter numbering sequence and a separate chapter sequence.
for sp in list(ps[81]._p.xpath('./w:pPr/w:sectPr')):sp.getparent().remove(sp)
newbreak=para();newbreak._p.get_or_add_pPr().append(copy.deepcopy(d.sections[-1]._sectPr));ps[213]._p.addprevious(newbreak._p)
for i,s in enumerate(d.sections):
 if i>=2:
  fmt=s._sectPr.find(qn('w:pgNumType'))
  if fmt is None:fmt=OxmlElement('w:pgNumType');s._sectPr.append(fmt)
  fmt.set(qn('w:fmt'),'lowerRoman' if i==2 else 'decimal');fmt.set(qn('w:start'),'1')
  s.footer.is_linked_to_previous=False;s.footer_distance=Cm(1.2)
  for pp in s.footer.paragraphs:pp.clear()
  pp=s.footer.paragraphs[0];pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
  pp.paragraph_format.first_line_indent=Cm(0)
  field(pp,' PAGE ','1')
  for rr in pp.runs:rr.font.name='Times New Roman';rr.font.size=Pt(11)

settings=d.settings.element
for e in list(settings.findall(qn('w:updateFields'))):settings.remove(e)
u=OxmlElement('w:updateFields');u.set(qn('w:val'),'true');settings.append(u)
hy=OxmlElement('w:autoHyphenation');hy.set(qn('w:val'),'false');settings.append(hy)
d.save(OUT)
(ROOT/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf8')
print('OUTPUT',OUT,'PARAGRAPHS',len(d.paragraphs),'TABLES',len(d.tables),'IMAGES',len(d.inline_shapes),'SECTIONS',len(d.sections))
