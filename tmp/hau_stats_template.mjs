import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const [destination, mapping] = process.argv.slice(2);
const records = JSON.parse(await fs.readFile(mapping, "utf8"));
const workbook = Workbook.create();
const dark = "#12375B", tint = "#EAF2F9", ink = "#162943", edit = "#FFF5D9";
const font = { name: "Arial", size: 10, color: ink };
const header = { fill: dark, font: {...font, bold: true, color: "#FFFFFF"}, wrapText: true, verticalAlignment: "center" };
function col(index) {
  let s = "";
  while (index > 0) { index--; s=String.fromCharCode(65+index%26)+s; index=Math.floor(index/26); }
  return s;
}
function sheet(name, headers, widths) {
  const tab=workbook.worksheets.add(name);
  const end=col(headers.length);
  tab.getRange(`A1:${end}1`).values=[headers];
  tab.getRange(`A1:${end}1`).format=header;
  tab.getRange(`A1:${end}1`).format.rowHeight=29;
  widths.forEach((width,i) => tab.getRange(`${col(i+1)}1`).format.columnWidth=width);
  tab.freezePanes.freezeRows(1);
  return tab;
}
const intro=sheet("Bắt đầu",["Thông tin","Giá trị / hướng dẫn"],[32,100]);
intro.getRange("A2:B12").values=[
  ["Phiên bản bộ câu","HAU379-5184-v1"],
  ["Giảng viên tổng hợp",null],
  ["Tác giả xác nhận",null],
  ["Ngày chốt",null],
  ["Phiên bản kết quả",null],
  ["Số mã cần đối chiếu",records.length],
  ["Tên bản nộp cuối","Thong_ke_ket_qua_cham.xlsx"],
  ["Đối soát","Ghép ba phiếu gốc theo mã câu. Ghi nhãn quy đổi, đề xuất và nhãn chốt."],
  ["Bất đồng","Ghi từng tiêu chí bất đồng và căn cứ. Hai người ghi nhận xác nhận ở đây."],
  ["Thống kê","Điền số liệu sau khi chốt. Có thể thêm nhóm nguồn bằng cách sao chép hàng chỉ số phù hợp."],
  ["Dữ liệu còn thiếu","Để trống giá trị chưa đo hoặc chưa có. Ghi rõ phạm vi và lý do ở cột Quy tắc / ghi chú."],
];
intro.getRange("A2:B12").format.font=font;
intro.getRange("B3:B6").format.fill=edit;
intro.getRange("B5").setNumberFormat("dd/mm/yyyy");
intro.getRange("A2:B12").format.wrapText=true;
intro.getRange("A2:B12").format.rowHeight=25;
const detail=sheet("Đối soát câu",[
  "Mã câu","Trạng thái nhận phiếu","Đáp án quy đổi GV1","Đáp án quy đổi GV2","Đáp án quy đổi GV3",
  "Quyết định GV1","Quyết định GV2","Quyết định GV3","Tiêu chí bất đồng","Nhãn đề xuất",
  "Tập đáp án chốt","Số đáp án đúng","Khóa gốc đúng?","Quyết định chốt","Căn cứ trang / mục","Lý do chốt",
  "Đề xuất sửa","Giảng viên xác nhận","Tác giả xác nhận",
],[14,21,20,20,20,19,19,19,24,22,21,17,18,19,26,35,35,23,23]);
detail.getRange(`A2:A${records.length+1}`).values=records.map((row)=>[row.code]);
detail.getRange(`A2:A${records.length+1}`).format.fill=tint;
detail.getRange(`A2:A${records.length+1}`).format.font=font;
const disputes=sheet("Bất đồng",[
  "Mã câu","Tiêu chí","GV1","GV2","GV3","Đề xuất tổng hợp","Nhãn chốt","Căn cứ",
  "Lý do","Giảng viên xác nhận","Tác giả xác nhận","Ngày chốt",
],[14,23,18,18,18,26,20,30,38,24,24,14]);
disputes.getRange("L2:L50").setNumberFormat("dd/mm/yyyy");
const stats=sheet("Thống kê",[
  "Phạm vi lượt","Mô hình","Điều kiện","Nguồn","Chỉ số","Tử số / giá trị","Mẫu số","Tỷ lệ",
  "Đơn vị","Số chưa xác minh","Quy tắc / ghi chú",
],[21,25,34,14,39,17,13,13,13,20,74]);
const metrics=[
  ["Câu yêu cầu", "câu", "Điền số câu yêu cầu vào cột giá trị."],
  ["Câu trả về","câu","Mẫu số: số câu yêu cầu."],
  ["Câu đạt cấu trúc","câu","Ghi rõ mẫu số: số câu trả về."],
  ["Lượt lỗi","lượt","Mẫu số: số lượt đã gửi."],
  ["Lượt chạy bù","lượt","Điền số lượt chạy bù đã gửi vào cột giá trị."],
  ["Câu nhận đủ ba phiếu","câu","Mẫu số: số câu đưa vào chấm."],
  ["Câu có kết luận đáp án","câu","Mẫu số: số câu đã chấm. Báo số chưa xác minh."],
  ["Khóa gốc đúng","câu","Mẫu số: số câu đã đối chiếu được khóa gốc."],
  ["Đúng và duy nhất","câu","Mẫu số: số câu đã đối chiếu được khóa gốc và xác định được số đáp án đúng."],
  ["Dùng ngay","câu","Mẫu số: số câu có quyết định cuối. Tính thêm trên số câu yêu cầu nếu cần phân tích hiệu suất."],
  ["Sửa nhẹ","câu","Mẫu số: số câu có quyết định cuối."],
  ["Sửa nhiều","câu","Mẫu số: số câu có quyết định cuối."],
  ["Loại","câu","Mẫu số: số câu có quyết định cuối."],
  ["Cần xác minh","câu","Mẫu số: số câu đã rà soát và có trạng thái."],
];
const rows=[];
const conditions=["Không ngữ cảnh","Toàn văn","Cosine băm","BM25 tách từ","Theo khía cạnh","Yêu cầu bằng chứng","Dense BGE-M3","Hybrid RRF"];
const models=["GPT-4.1 mini","Gemini 3.1 Flash-Lite"];
for (const [model,condition] of [["Tất cả","Tất cả"],...models.map(m=>[m,"Tất cả"]),...models.flatMap(m=>conditions.map(c=>[m,c]))]) {
  for (const [metric,unit,note] of metrics) {
    rows.push(["Ghi ở đây",model,condition,"Tất cả",metric,null,null,null,unit,null,note]);
  }
}
for (const metric of [
  ["Đồng thuận tuyệt đối: đáp án quy đổi","câu","Tính từ ba phiếu gốc, trên câu đủ ba kết luận."],
  ["Đồng thuận tuyệt đối: quyết định","câu","Tính từ ba phiếu gốc, trên câu đủ ba quyết định."],
  ["Fleiss’ kappa: quyết định","hệ số","Điền hệ số vào cột giá trị. Ghi số câu đủ ba nhãn và tập nhãn sử dụng."],
  ["Token đầu vào","token","Ghi rõ nguồn đo, mô hình, lượt đầu và chạy bù."],
  ["Token đầu ra","token","Ghi rõ nguồn đo, mô hình, lượt đầu và chạy bù."],
  ["Chi phí API","USD","Phân biệt chi phí ghi nhận và ước tính theo đơn giá."],
  ["Thời gian sửa","phút","Tách số đo thực tế và số ước lượng. Ghi số quan sát có thời gian."],
]) rows.push(["Ghi ở đây","Tất cả","Tất cả","Tất cả",metric[0],null,null,null,metric[1],null,metric[2]]);
const last=rows.length+1;
stats.getRange(`A2:K${last}`).values=rows;
stats.getRange(`H2:H${last}`).formulas=rows.map((_,i)=>[`=IF(OR(F${i+2}="",G${i+2}="",G${i+2}=0),"",F${i+2}/G${i+2})`]);
stats.getRange(`A2:K${last}`).format.font=font;
stats.getRange(`H2:H${last}`).setNumberFormat("0.0%");
stats.getRange(`F2:G${last}`).format.fill=edit;
stats.getRange(`J2:J${last}`).format.fill=edit;
stats.getRange(`K2:K${last}`).format.wrapText=true;
stats.getRange(`A2:K${last}`).format.rowHeight=29;
workbook.recalculate();
const file=await SpreadsheetFile.exportXlsx(workbook);
await file.save(path.join(destination,"Mau_thong_ke_ket_qua_cham.xlsx"));
