from pathlib import Path
from html import escape
from io import BytesIO
import os
import shutil
import pymupdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

base = Path('research/TAIMMA_2027_Revision/phase5_corpus_36')
folder = base/'Phieu_cham_giang_vien'
backup = base/'Doi_chieu_phieu_cham_noi_bo'/'huong_dan_pdf_v1'
backup.mkdir(parents=True, exist_ok=True)
temp = Path(os.environ['TEMP'])/'hau-output-guides-v2'
temp.mkdir(exist_ok=True)
arial=Path('C:/Windows/Fonts/arial.ttf')
for name, path in [('Arial',arial),('ArialBold',arial.with_name('arialbd.ttf'))]:
    pdfmetrics.registerFont(TTFont(name,str(path)))
W,H=A4
M=45
B=W-2*M
navy=colors.HexColor('#12375B')
muted=colors.HexColor('#40556B')
pale=colors.HexColor('#EFF5FA')
white=colors.white
body=ParagraphStyle('body',fontName='Arial',fontSize=10.65,leading=15,textColor=navy)
small=ParagraphStyle('small',parent=body,fontSize=9.8,leading=13.2)
bold=ParagraphStyle('bold',parent=small,fontName='ArialBold')
head=ParagraphStyle('head',parent=bold,textColor=white)

def draw(c, txt, x, y, size=12, color=navy, font='ArialBold'):
    c.setFillColor(color)
    c.setFont(font,size)
    c.drawString(x,y,txt)

def page(c, title, role, num):
    c.setFillColor(navy)
    c.rect(0,H-112,W,112,fill=1,stroke=0)
    draw(c,'HAU EXAM  /  NGHIÊN CỨU CÂU HỎI TRẮC NGHIỆM',M,H-37,10,white)
    draw(c,title,M,H-66,21,white)
    draw(c,role,M,H-90,10.5,white,'Arial')
    c.setStrokeColor(colors.HexColor('#D7E1EC'))
    c.line(M,46,W-M,46)
    draw(c,role,M,31,9,muted,'Arial')
    c.setFont('Arial',9)
    c.drawRightString(W-M,31,f'Trang {num}/4')
    return H-138

def paragraph(c, s, y, style=body):
    p=Paragraph(escape(s),style)
    _,h=p.wrap(B,H)
    p.drawOn(c,M,y-h)
    return y-h

def section(c, label, s, y):
    draw(c,label,M,y,12.5)
    return paragraph(c,s,y-8)-18

def table(c, y, labels, rows, first=138):
    cells=[[Paragraph(escape(x),head) for x in labels]]
    cells.extend([[Paragraph(escape(v),bold if i==0 else small) for i,v in enumerate(row)] for row in rows])
    t=Table(cells,colWidths=[first,B-first])
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,pale]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),
        ('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),7),
        ('BOTTOMPADDING',(0,0),(-1,-1),7),
    ]))
    _,h=t.wrap(B,H)
    t.drawOn(c,M,y-h)
    return y-h-17

def finish(c,y):
    assert y>58,y
    c.showPage()

def grader(c,n):
    role=f'Giảng viên {n:02d}  /  Quy cách nộp phiếu'
    y=page(c,'File cần nộp sau khi chấm',role,3)
    y=section(c,'01  Nộp đúng một file Excel',
        f'Mở Phieu_cham_GV{n}.xlsx, chấm trên chính file đã nhận rồi dùng Lưu thành để tạo Phieu_cham_GV{n}_DA_CHAM.xlsx. Gửi bản .xlsx đã điền cho người phụ trách. Giữ ba tab Bắt đầu, Phiếu chấm và Học liệu. Không đổi sang PDF, CSV hoặc lập bảng mới.',y)
    y=section(c,'02  Điền thông tin và giữ mã câu',
        'Điền họ tên, đơn vị hoặc chuyên môn, ngày chấm ở tab Bắt đầu. Nhập kết quả từ cột D đến Q trong tab Phiếu chấm. Giữ nguyên cột A đến C, tên cột và vị trí cột. Khi lọc hoặc sắp xếp, thao tác trên toàn bảng để nhận xét luôn đi cùng đúng mã câu.',y)
    y=table(c,y,['Cột Excel','Cách ghi thống nhất'],[
        ('D / Phương án tự giải','Gõ ký hiệu nhìn thấy trên chính phiếu, ví dụ B hoặc B,D. Ghi “Không có” nếu xác định 0 đáp án đúng. Ghi “Chưa xác minh” nếu chưa thể kết luận.'),
        ('E / Số phương án đúng','Chọn 0–5 hoặc Chưa xác minh, khớp cột D. Có một câu có phương án E và một câu có nhãn -C. Giữ đúng ký hiệu đã in, ví dụ -C, nếu đó là phương án được chọn.'),
        ('F–I / Bốn tiêu chí','Chọn 0, 1 hoặc 2 theo bảng trang 2. Điểm 0 là kết luận có lỗi. Nếu chưa thể chấm một tiêu chí, để trống và ghi lý do ở M.'),
        ('J–K / Độ khó và quyết định','Chọn nhãn trong danh sách. K là quyết định cuối cho từng câu đã xem. Nếu thiếu căn cứ để quyết định, chọn Cần xác minh và nêu lý do.'),
        ('L–N / Căn cứ và chỉnh sửa','L ghi trang hoặc mục thực sự đã đối chiếu. M ghi lý do hoặc lỗi cụ thể. N ghi đề xuất sửa khi chọn Sửa nhẹ hoặc Sửa nhiều.'),
        ('O–Q / Thời gian','O và P ghi số phút, có thể dùng số thập phân. Nếu ghi thời gian sửa ở P, chọn Đo thực tế hoặc Ước lượng ở Q. Để trống thời gian chưa đo hoặc chưa ước lượng.'),
    ])
    finish(c,y)
    y=page(c,'Kiểm tra trước khi gửi',role,4)
    y=section(c,'03  Phân biệt các trường hợp chưa đủ dữ liệu',
        'Chưa chấm câu nào thì để trống phần đánh giá của câu đó. Đã đọc và giải nhưng chưa đủ căn cứ thì ghi Chưa xác minh ở D và E, chọn Cần xác minh ở K và ghi lý do ở M. Chỉ ghi 0 ở E khi xác định không phương án nào đúng.',y)
    y=table(c,y,['Trường hợp','Ví dụ cách ghi'],[
        ('Đúng duy nhất','D = B, E = 1. Chấm F–J và ghi quyết định ở K theo rubric.'),
        ('Hai phương án đúng','D = B,D, E = 2. K = Sửa nhiều nếu có thể thay một phương án. M ghi hai phương án tương đương hoặc cùng đúng.'),
        ('Không có phương án đúng','D = Không có, E = 0. K = Sửa nhiều hoặc Loại tùy khả năng sửa. M ghi kết quả đúng hoặc dữ kiện dẫn đến kết luận.'),
        ('Thiếu căn cứ để tự giải','D = Chưa xác minh, E = Chưa xác minh. K = Cần xác minh. M ghi phần giả thiết, công thức hoặc học liệu cần kiểm tra.'),
    ])
    y=section(c,'04  Kiểm tra phần đã làm',
        'Xóa bộ lọc đang bật để kiểm tra toàn bộ danh sách. So sánh số câu đã ghi quyết định ở tab Bắt đầu với phần bạn đã chấm. Nếu chưa đủ 5.184, báo số câu còn bỏ trống khi gửi phiếu. Giữ nguyên các dòng chưa chấm để người tổng hợp xác định chính xác phần thiếu.',y)
    y=section(c,'05  Bàn giao phần thống kê',
        'Giảng viên chấm độc lập chỉ nộp phiếu đã điền. Người tổng hợp và tác giả dùng ba phiếu đó để tạo một file Thong_ke_ket_qua_cham.xlsx. Quy trình chung giữ nguyên từng phiếu để có thể tính đồng thuận, truy vết bất đồng và đối chiếu mẫu số.',y)
    finish(c,y)

def group(c,author):
    role='Tác giả nghiên cứu' if author else 'Giảng viên tổng hợp'
    y=page(c,'Danh mục file đầu ra',role,3)
    y=table(c,y,['File / hồ sơ','Quy cách bàn giao'],[
        ('Ba phiếu gốc đã chấm','Phieu_cham_GV1_DA_CHAM.xlsx, Phieu_cham_GV2_DA_CHAM.xlsx, Phieu_cham_GV3_DA_CHAM.xlsx. Lưu nguyên file sau khi nhận và kiểm tra họ tên, phiên bản, mã câu.'),
        ('Một workbook thống kê chung','Sao chép Mau_thong_ke_ket_qua_cham.xlsx thành Thong_ke_ket_qua_cham.xlsx. Giảng viên tổng hợp điền bản đề xuất. Giảng viên tổng hợp và tác giả cập nhật cùng một bản để xác nhận nhãn chốt.'),
        ('Hồ sơ ánh xạ riêng','Dùng bảng ánh xạ nội bộ để đổi ký hiệu GV1, GV2, GV3 về phương án gốc và nối mỗi câu với mô hình, điều kiện, nguồn, lượt lặp. Giữ bảng này ngoài các file gửi chấm.'),
    ])
    y=section(c,'Bước 1  Kiểm kê và ghép phiếu','Đối chiếu phiên bản HAU379-5184-v1. Ghép bằng mã câu, không ghép theo số dòng. Rà mã thiếu, mã trùng và ô chưa chấm. Nếu phát hiện hai dòng cùng mã, yêu cầu xác nhận thay vì chọn tùy ý. Giữ nguyên 5.184 mã trong bảng tổng hợp.',y)
    y=section(c,'Bước 2  So sánh và thống nhất nhãn','Quy đổi từng phương án về nhãn gốc rồi mới so sánh. Ghi ba nhãn gốc, tiêu chí bất đồng, đề xuất và bằng chứng trang hoặc mục. Tác giả và giảng viên tổng hợp cùng xác nhận, ghi nhãn chốt và lý do đổi. Khi còn thiếu bằng chứng, dùng Cần xác minh.',y)
    y=section(c,'Bước 3  Khóa bộ dữ liệu chấm','Ghi tên hai người xác nhận, ngày chốt và phiên bản workbook thống kê. Lưu lại bản đề xuất và bản chốt. Nếu sửa sau khi chốt, lưu bản mới và ghi các mã câu thay đổi cùng lý do.',y)
    finish(c,y)
    y=page(c,'Cấu trúc bảng thống kê chung',role,4)
    y=table(c,y,['Tab trong workbook','Nội dung và cách tính'],[
        ('Bắt đầu','Thông tin bộ câu, người tổng hợp, tác giả, ngày chốt và phạm vi từng bảng. Ghi rõ số liệu từ lần đầu hay gồm chạy bù.'),
        ('Đối soát câu','Một dòng cho mỗi mã câu. Giữ kết quả ba phiếu, tập đáp án quy đổi, nhãn đề xuất và nhãn chốt, bằng chứng, lý do và đề xuất sửa.'),
        ('Bất đồng','Một dòng cho mỗi cặp mã câu và tiêu chí bất đồng. Ghi nhận định của ba người, quyết định cuối, căn cứ và hai người xác nhận.'),
        ('Thống kê','Một dòng cho mỗi chỉ số và nhóm phân tích. Ghi tử số, mẫu số, tỷ lệ và đơn vị, số chưa xác minh và quy tắc loại. Dùng mã mô hình, điều kiện, nguồn để phân nhóm sau khi khóa nhãn.'),
        ('Chỉ tiêu tối thiểu','Số câu yêu cầu, trả về, đạt cấu trúc, nhận đủ 3 phiếu, có kết luận, đúng khóa, đúng và duy nhất, dùng ngay, sửa nhẹ, sửa nhiều, loại và cần xác minh. Báo số lượt lỗi và chạy bù riêng.'),
        ('Đồng thuận','Tính tỷ lệ đồng thuận tuyệt đối từ ba phiếu độc lập, trước tổng hợp. Chỉ dùng các câu đủ dữ liệu cho tiêu chí tương ứng. Khi tính Fleiss’ kappa, báo số câu đủ nhãn và thang phân loại.'),
        ('Chi phí và thời gian','Ghi phạm vi token, chi phí API và thời gian chấm hoặc sửa. Tách giá ước lượng khỏi số thực trả, và tách phút sửa đo thực tế khỏi phút ước lượng.'),
    ])
    y=section(c,'Quy tắc dùng mẫu số','Tỷ lệ trả về dùng số câu yêu cầu. Tỷ lệ chất lượng dùng mẫu số đúng phạm vi đã ghi, ví dụ số câu có kết luận. Báo thêm số câu chưa xác minh. Để trống chỉ số chưa có dữ liệu, không điền 0 thay cho dữ liệu thiếu.',y)
    finish(c,y)

for stem, role in [(f'Huong_dan_cham_GV{n}',n) for n in range(1,4)] + [
    ('Huong_dan_tong_hop_Giang_vien','compiler'),('Huong_dan_chot_ket_qua_Tac_gia','author')]:
    target=folder/f'{stem}.pdf'
    original=backup/target.name
    if not original.exists():
        shutil.copy2(target, original)
    stream=BytesIO()
    c=Canvas(stream,pagesize=A4,pageCompression=1)
    if isinstance(role,int): grader(c,role)
    else: group(c,role=='author')
    c.save()
    with pymupdf.open(original) as doc, pymupdf.open(stream=stream.getvalue(),filetype='pdf') as appendix:
        for i,p in enumerate(doc):
            footer=p.search_for(f'Trang {i+1}/2')
            assert len(footer)==1
            r=footer[0]
            p.add_redact_annot(r,fill=(1,1,1))
            count=[]
            if isinstance(role,int) and i==0:
                count=p.search_for('0 đến 4')
                for box in count:
                    p.add_redact_annot(box,fill=(1,1,1))
            p.apply_redactions()
            p.insert_text((r.x0,r.y1-2.05),f'Trang {i+1}/4',fontname='helv',fontsize=9,color=(.25,.33,.42))
            for box in count:
                p.insert_text((box.x0,box.y1-2.2),'0 đến 5',fontname='ar',fontfile=str(arial),fontsize=10.7,color=(.09,.16,.26))
        doc.insert_pdf(appendix)
        dest=temp/target.name
        doc.save(dest,garbage=4,deflate=True)
    with pymupdf.open(dest) as verify:
        assert len(verify)==4 and 'Trang 4/4' in verify[-1].get_text()
        assert 'Trang 1/4' in verify[0].get_text()
        assert 'Trang 2/4' in verify[1].get_text()
        assert 'Trang 3/4' in verify[2].get_text()
        for i in (0,2,3):
            verify[i].get_pixmap(alpha=False).save(temp/f'{stem}_{i+1}.png')
    shutil.copy2(dest,target)
    print(target.resolve())
