$ErrorActionPreference = 'Stop'
$out = 'D:\Exam\docs\Bao_ve_do_an_HAU_EXAM_2027.pptx'
$ppt = New-Object -ComObject PowerPoint.Application
$ppt.Visible = -1
$deck = $ppt.Presentations.Add()
$deck.PageSetup.SlideWidth = 960
$deck.PageSetup.SlideHeight = 540

function Color([int]$r,[int]$g,[int]$b) { return ($r + 256*$g + 65536*$b) }
$navy = Color 12 31 51
$navy2 = Color 20 49 76
$blue = Color 21 123 181
$cyan = Color 75 211 213
$ink = Color 22 38 56
$muted = Color 91 107 122
$paper = Color 248 251 253
$white = Color 255 255 255
$light = Color 226 237 243
$amber = Color 227 145 48

function Box($slide,$x,$y,$w,$h,$fill,$line=$fill) {
  $s=$slide.Shapes.AddShape(1,$x,$y,$w,$h)
  $s.Fill.ForeColor.RGB=$fill
  $s.Line.ForeColor.RGB=$line
  $s.Line.Weight=0.5
  return $s
}
function Txt($slide,$value,$x,$y,$w,$h,$size=20,$color=$ink,$bold=$false,$align=1) {
  $s=$slide.Shapes.AddTextbox(1,$x,$y,$w,$h)
  $s.TextFrame.MarginLeft=0; $s.TextFrame.MarginRight=0
  $s.TextFrame.MarginTop=0; $s.TextFrame.MarginBottom=0
  $s.TextFrame.WordWrap=-1
  $s.TextFrame.TextRange.Text=[string]$value
  $s.TextFrame.TextRange.Font.Name='Arial'
  $s.TextFrame.TextRange.Font.Size=$size
  $s.TextFrame.TextRange.Font.Bold=[int]$bold
  $s.TextFrame.TextRange.Font.Color.RGB=$color
  $s.TextFrame.TextRange.ParagraphFormat.Alignment=$align
  return $s
}
function Base($title,$no,$dark=$false) {
  $sl=$deck.Slides.Add($deck.Slides.Count+1,12)
  $sl.Background.Fill.Solid()
  $sl.Background.Fill.ForeColor.RGB= $(if($dark){$navy}else{$paper})
  if($dark) { Box $sl 0 0 960 540 $navy | Out-Null }
  $fg=$(if($dark){$white}else{$ink})
  Txt $sl $title 55 34 840 56 30 $fg $true | Out-Null
  Box $sl 55 101 850 2 $(if($dark){$cyan}else{$blue}) | Out-Null
  Txt $sl ('HAU-EXAM  ·  '+$no.ToString('00')) 55 507 300 18 9 $(if($dark){$light}else{$muted}) | Out-Null
  return $sl
}
function Label($sl,$text,$x,$y,$w=360,$color=$blue) {
  Txt $sl $text $x $y $w 28 15 $color $true | Out-Null
}
function Bullet($sl,$text,$x,$y,$w,$size=20,$color=$ink) {
  Box $sl $x ($y+9) 6 6 $blue | Out-Null
  Txt $sl $text ($x+20) $y ($w-20) 58 $size $color | Out-Null
}
function Step($sl,$n,$head,$desc,$x,$y,$w=248) {
  Txt $sl $n $x $y 45 42 29 $blue $true | Out-Null
  Txt $sl $head ($x+48) ($y+1) ($w-48) 32 19 $ink $true | Out-Null
  Txt $sl $desc ($x+48) ($y+39) ($w-48) 78 16 $muted | Out-Null
}

# 01 Cover
$sl=$deck.Slides.Add(1,12); $sl.Background.Fill.Solid(); $sl.Background.Fill.ForeColor.RGB=$navy
Box $sl 0 0 960 540 $navy | Out-Null
Box $sl 56 72 100 5 $cyan | Out-Null
Txt $sl 'ĐỒ ÁN TỐT NGHIỆP' 56 92 650 29 16 $cyan $true | Out-Null
Txt $sl 'Nền tảng quản lý ngân hàng câu hỏi trắc nghiệm kết hợp AI và RabbitMQ' 56 150 820 195 34 $white $true | Out-Null
Txt $sl 'Trường Đại học Kiến trúc Hà Nội' 56 369 700 33 19 $light | Out-Null
Txt $sl 'Đinh Quốc Bảo  ·  2255010017' 56 436 620 31 19 $white $true | Out-Null
Txt $sl 'BẢO VỆ ĐỒ ÁN 2027' 56 473 550 24 13 $cyan | Out-Null

# 02 Problem
$sl=Base 'Bối cảnh và vấn đề' 2
Txt $sl 'Quy trình thủ công làm ngân hàng câu hỏi khó mở rộng và khó kiểm soát chất lượng.' 55 130 810 64 24 $ink $true | Out-Null
Bullet $sl 'Học liệu phân tán; biên soạn câu hỏi tốn thời gian.' 65 240 800 21 | Out-Null
Bullet $sl 'Câu hỏi cần được xét duyệt theo đúng khoa chuyên môn.' 65 306 800 21 | Out-Null
Bullet $sl 'Đề thi cần bám ma trận nội dung và độ khó.' 65 372 800 21 | Out-Null

# 03 Goals
$sl=Base 'Mục tiêu và phạm vi' 3
Label $sl 'HỆ THỐNG HỖ TRỢ' 55 135
Bullet $sl 'Quản lý người dùng, học liệu và ngân hàng câu hỏi.' 65 182 800 20
Bullet $sl 'Dùng AI để đề xuất câu hỏi có cấu trúc và nguồn tham chiếu.' 65 246 800 20
Bullet $sl 'Xét duyệt chuyên môn; sinh bộ đề từ câu hỏi đã duyệt.' 65 310 800 20
Box $sl 55 397 850 70 $navy2 | Out-Null
Txt $sl 'Giới hạn: không triển khai làm bài trực tuyến, chấm điểm hay giám sát thi.' 80 415 800 43 17 $white $true | Out-Null

# 04 Actors
$sl=Base 'Ba vai trò nghiệp vụ' 4
$cols=@(55,355,655)
$heads=@('SYSTEM_ADMIN','SUBJECT_ADMIN','USER')
$texts=@('Duyệt tài khoản, quản lý vai trò và khoa.','Duyệt câu hỏi thuộc khoa được phân công.','Tạo câu hỏi, tải học liệu, yêu cầu AI và gửi duyệt.')
for($i=0;$i -lt 3;$i++) {
  Txt $sl $heads[$i] $cols[$i] 158 245 40 20 $blue $true | Out-Null
  Box $sl $cols[$i] 212 248 2 $light | Out-Null
  Txt $sl $texts[$i] $cols[$i] 240 248 130 21 $ink | Out-Null
}
Txt $sl 'Quyền chuyên môn luôn được kiểm tra thêm theo phạm vi khoa.' 55 426 820 40 20 $navy $true | Out-Null

# 05 Architecture
$sl=Base 'Kiến trúc 8 Spring services' 5
Txt $sl 'React Web / Mobile' 55 143 265 34 21 $blue $true | Out-Null
Txt $sl 'API Gateway' 365 143 250 34 21 $blue $true | Out-Null
Txt $sl 'Eureka' 700 143 190 34 21 $blue $true | Out-Null
Box $sl 55 191 835 2 $light | Out-Null
$services=@('Auth','User','Question','Exam','AI','Notification')
for($i=0;$i -lt 6;$i++) {
  $x=55+($i%3)*285; $y=225+[math]::Floor($i/3)*92
  Box $sl $x $y 255 63 $navy2 | Out-Null
  Txt $sl ($services[$i]+' Service') ($x+16) ($y+16) 223 35 18 $white $true | Out-Null
}
Txt $sl 'REST khi cần phản hồi ngay   ·   RabbitMQ cho event/job   ·   Redis cho OTP và rate limit' 55 447 840 38 17 $muted | Out-Null

# 06 Boundaries
$sl=Base 'Ranh giới dữ liệu và giao tiếp' 6
Txt $sl 'Mỗi service sở hữu dữ liệu nghiệp vụ của mình.' 55 136 830 42 24 $ink $true | Out-Null
Bullet $sl 'PostgreSQL riêng theo logic service; Flyway quản lý migration.' 65 208 820 20
Bullet $sl 'Service khác truy cập qua REST hoặc event, không truy cập DB chéo.' 65 278 820 20
Bullet $sl 'Gateway xác thực và định tuyến; quyền nghiệp vụ được kiểm tra tại service.' 65 348 820 20
Txt $sl 'Clean Architecture: domain ← application ← presentation; infrastructure triển khai adapter.' 55 442 855 45 17 $blue $true | Out-Null

# 07 Question workflow
$sl=Base 'Vòng đời câu hỏi' 7
$states=@('DRAFT','PENDING_REVIEW','APPROVED')
for($i=0;$i -lt 3;$i++) {
  $x=55+$i*300
  Box $sl $x 188 250 70 $(if($i -eq 2){$blue}else{$navy2}) | Out-Null
  Txt $sl $states[$i] ($x+18) 210 220 32 18 $white $true 2 | Out-Null
}
Txt $sl 'Người tạo chỉnh sửa' 55 282 250 34 17 $muted | Out-Null
Txt $sl 'SUBJECT_ADMIN cùng khoa xét duyệt' 355 282 555 34 17 $muted | Out-Null
Box $sl 355 350 550 2 $light | Out-Null
Txt $sl 'Nếu cần sửa: NEED_REVISION → DRAFT. Câu hỏi AI cũng đi qua luồng duyệt.' 355 375 535 70 19 $ink $true | Out-Null

# 08 AI
$sl=Base 'Luồng tạo câu hỏi bằng AI' 8
Step $sl '01' 'Tải tài liệu' 'Trích xuất và chuẩn hóa nội dung.' 55 151 270
Step $sl '02' 'Tạo job' 'API trả HTTP 202 cùng jobId.' 360 151 270
Step $sl '03' 'Xử lý nền' 'RabbitMQ chuyển yêu cầu cho AI consumer nội bộ.' 655 151 270
Step $sl '04' 'Kiểm tra đầu ra' 'Parse JSON, kiểm tra đáp án và dữ liệu bắt buộc.' 55 318 270
Step $sl '05' 'Nhập câu hỏi' 'Question Service lưu câu hỏi ở trạng thái DRAFT.' 360 318 270
Step $sl '06' 'Duyệt' 'Quản trị chuyên môn kiểm tra trước khi dùng cho đề.' 655 318 270

# 09 RAG research
$sl=Base 'Hướng nghiên cứu RAG cho câu hỏi tiếng Việt' 9
Txt $sl 'So sánh có kiểm soát trên cùng học liệu và yêu cầu câu hỏi.' 55 131 830 55 23 $ink $true | Out-Null
Label $sl 'CÁC ĐIỀU KIỆN THỬ' 55 210
Txt $sl 'Không ngữ cảnh     Toàn văn     RAG truy xuất đoạn     RAG kèm bằng chứng' 55 249 845 46 19 $blue $true | Out-Null
Label $sl 'CHỈ SỐ CẦN ĐO' 55 331
Txt $sl 'Độ phủ khái niệm, câu hỏi được chuyên gia chấp nhận, thời gian sửa, số lần gọi AI.' 55 369 850 75 19 $ink | Out-Null
Txt $sl 'Chưa có kết quả thực nghiệm đủ để kết luận phương án nào tốt hơn.' 55 463 840 35 16 $muted | Out-Null

# 10 RabbitMQ
$sl=Base 'RabbitMQ trong xử lý bất đồng bộ' 10
Txt $sl 'Tách thao tác nhanh trên giao diện khỏi tác vụ AI và thông báo tốn thời gian.' 55 131 840 67 23 $ink $true | Out-Null
Bullet $sl 'Event envelope có eventId, correlationId, version và payload.' 65 225 825 20
Bullet $sl 'Consumer xử lý xong mới ACK; lỗi có retry giới hạn và DLQ.' 65 294 825 20
Bullet $sl 'Idempotency theo eventId/jobId để tránh tạo câu hỏi trùng.' 65 363 825 20
Txt $sl 'Ví dụ: ai.generation.requested → AI consumer → ai.generation.completed → Question Service' 55 445 865 44 17 $blue $true | Out-Null

# 11 Security
$sl=Base 'Bảo mật và phân quyền' 11
Step $sl '01' 'Xác thực' 'BCrypt, access/refresh token và JWT ký RS256.' 55 152 265
Step $sl '02' 'Quyền vai trò' 'Ba role: SYSTEM_ADMIN, SUBJECT_ADMIN, USER.' 355 152 265
Step $sl '03' 'Phạm vi khoa' 'SUBJECT_ADMIN chỉ duyệt dữ liệu đúng khoa.' 655 152 265
Box $sl 55 330 845 2 $light | Out-Null
Bullet $sl 'Gateway kiểm tra token; service nghiệp vụ kiểm tra quyền thao tác.' 65 365 820 18
Bullet $sl 'Validation, rate limit và phản hồi lỗi an toàn giảm rủi ro đầu vào.' 65 421 820 18

# 12 Exam
$sl=Base 'Ma trận đề và sinh bộ đề' 12
Txt $sl 'Ví dụ: ma trận quy định số câu theo chương và mức độ khó.' 55 132 840 43 23 $ink $true | Out-Null
$x0=55;$y0=213;$cw=@(245,145,145,145,145)
$labels=@('Chương','Dễ','Trung bình','Khó','Tổng')
$rows=@(
  @('Chương 1','5','3','2','10'),
  @('Chương 2','4','4','2','10'),
  @('Chương 3','3','5','2','10')
)
for($r=0;$r -le 3;$r++) {
  $xx=$x0
  for($c=0;$c -lt 5;$c++) {
    $v=if($r -eq 0){$labels[$c]}else{$rows[$r-1][$c]}
    Box $sl $xx ($y0+$r*55) $cw[$c] 54 $(if($r -eq 0){$navy2}else{$white}) $light | Out-Null
    Txt $sl $v ($xx+12) ($y0+$r*55+14) ($cw[$c]-24) 33 17 $(if($r -eq 0){$white}else{$ink}) ($r -eq 0) $(if($c -eq 0){1}else{2}) | Out-Null
    $xx+=$cw[$c]
  }
}
Txt $sl 'Exam Service chỉ chọn câu hỏi APPROVED qua API/hợp đồng liên service.' 55 454 845 42 17 $blue $true | Out-Null

# 13 Deployment and verification
$sl=Base 'Triển khai và kiểm thử' 13
Label $sl 'TRIỂN KHAI' 55 138
Txt $sl 'Docker Compose cho backend và hạ tầng; ứng dụng Web tại exam.nova.io.vn.' 55 177 820 64 19 $ink | Out-Null
Label $sl 'KIỂM THỬ ĐÃ GHI NHẬN' 55 276
Bullet $sl 'Maven verify cho backend, lint/build Web, Playwright fixture theo tài liệu dự án.' 65 316 820 18
Bullet $sl 'QA production kiểm tra ba vai trò và các luồng chính.' 65 378 820 18
Txt $sl 'Live AI provider và tích hợp Web Analytics cần kiểm tra lại sau khi cấu hình dịch vụ ngoài.' 55 452 850 42 16 $muted | Out-Null

# 14 Demo
$sl=Base 'Kịch bản demo bảo vệ' 14
Step $sl '01' 'Quản trị hệ thống' 'Duyệt tài khoản và gán khoa, vai trò.' 55 154 270
Step $sl '02' 'Giảng viên' 'Xem phân công và tạo câu hỏi.' 360 154 270
Step $sl '03' 'Quản trị chuyên môn' 'Duyệt câu hỏi trong khoa.' 655 154 270
Step $sl '04' 'AI' 'Giới thiệu tài liệu, job và kết quả có cấu trúc.' 55 318 270
Step $sl '05' 'Bộ đề' 'Xem ma trận và sinh từ câu đã duyệt.' 360 318 270
Step $sl '06' 'Thông báo' 'Quan sát cập nhật theo event.' 655 318 270

# 15 Conclusion
$sl=Base 'Kết luận và hướng phát triển' 15 $true
Txt $sl 'Hệ thống đã kết nối quản lý câu hỏi, AI và xét duyệt chuyên môn trong kiến trúc 8 service.' 55 137 850 91 25 $white $true | Out-Null
Txt $sl 'Tiếp theo' 55 269 350 35 20 $cyan $true | Out-Null
Txt $sl 'Hoàn thiện cấu hình AI production; đánh giá RAG bằng chuyên gia; mở rộng kiểm thử đầu cuối và độ tin cậy sự kiện.' 55 321 845 111 21 $white | Out-Null
Txt $sl 'Xin cảm ơn Hội đồng' 55 462 760 34 21 $cyan $true | Out-Null

$deck.SaveAs($out,24)
$deck.Close()
$ppt.Quit()
Write-Output $out
