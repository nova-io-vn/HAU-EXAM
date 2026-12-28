from sources import *
topics='''ngăn xếp và hàng đợi
tính đại diện của mẫu khảo sát thị trường
giá thành thực tế và chi phí sản xuất chung
tương tác và chia sẻ trên mạng xã hội
khen thưởng và kỷ luật công chức theo giáo trình
cấu trúc phân rã công việc WBS
quy trình đặt hàng trực tuyến
nội dung hợp đồng thương mại điện tử
phân loại thẻ trong tổ chức nội dung web
mô hình nơ ron nhân tạo
hệ số truyền và hằng số thời gian của khâu quán tính
đạo đức và giao tiếp trên mạng
trộn lược đồ thực thể và quan hệ
tác nhân và yêu cầu hệ thống đăng ký học
niềm tin và thái độ người tiêu dùng
lệnh xử lý dữ liệu trên thanh ghi
lập trình ứng dụng mạng với socket
phỏng vấn và thu thập dữ liệu định tính
chọn lọc và đột biến trong tìm kiếm
phối hợp và tương tác giữa các dịch vụ
nguồn lực và môi trường quản trị
chênh lệch tỷ giá mua và bán
lệch không và bù trong khuếch đại thuật toán
chính sách phát triển và phiên bản phần mềm'''.splitlines()
def extract(p,n):
 with pdf.open(p) as d:
  return ' '.join(page(d,j) for j in range(n-2,n+3)).replace('ƣ','ư').replace('Ƣ','Ư')
if __name__=='__main__':
 tasks=[]
 for k,(i,topic) in enumerate(zip(ids,topics),1):
  p=paths[i]
  with pdf.open(p) as d:n=len(d)//3+1
  t=extract(p,n)
  tasks.append(dict(id=f'T{k:02}',file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pages=[n-2,n+2],words=len(t.split()),text_hash=hashlib.sha256(t.encode()).hexdigest(),topic=topic))
 assert len(set(x['sha256'] for x in tasks))==24
 (R/'tasks.json').write_text(json.dumps(tasks,ensure_ascii=False,indent=2),encoding='utf8')
