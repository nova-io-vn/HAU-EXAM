import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [scratch, destination, selection, mode] = process.argv.slice(2);
const read = async (name) => JSON.parse(await fs.readFile(path.join(scratch, name), "utf8"));
const sources = await read("sources.json");
const navy = "#12375B", pale = "#EDF4FA", ink = "#162943", input = "#FFF6DC", white = "#FFFFFF";
const font = { name: "Arial", size: 10, color: ink };
const header = { fill: navy, font: { ...font, bold: true, color: white }, wrapText: true, verticalAlignment: "center" };
const choices = (sheet, addr, values) => {
  sheet.getRange(addr).dataValidation = { rule: { type: "list", values } };
};
const widths = (sheet, columns) => {
  for (const [col, width] of Object.entries(columns)) sheet.getRange(`${col}:${col}`).format.columnWidth = width;
};
function text(value) { return /^[=+@-]/.test(value) ? "'" + value : value; }

for (const reviewer of selection ? [Number(selection)] : [1, 2, 3]) {
  const fullRows = await read(`gv${reviewer}.json`);
  const rows = mode === "preview" ? fullRows.slice(0,6) : fullRows;
  const wb = Workbook.create();
  const guide = wb.worksheets.add("Bắt đầu");
  const form = wb.worksheets.add("Phiếu chấm");
  const src = wb.worksheets.add("Học liệu");
  guide.showGridLines = false;
  guide.getRange("A1:F22").format.font = font;
  widths(guide, { A: 3, B: 25, C: 25, D: 22, E: 23, F: 17 });
  guide.getRange("B2").values = [[`Phiếu chấm độc lập GV${reviewer}`]];
  guide.getRange("B2").format.font = { ...font, bold: true, size: 18, color: navy };
  guide.getRange("B2:F2").format.borders = { bottom: { style: "thin", color: "#CEDDEB" } };
  guide.getRange("B3").values = [["Bộ câu HAU379-5184-v1"]];
  guide.getRange("B5:B8").values = [["Họ và tên"], ["Đơn vị / chuyên môn"], ["Ngày chấm"], ["Số câu đã ghi quyết định"]];
  guide.getRange("C5:D7").format.fill = input;
  guide.getRange("C7").setNumberFormat("dd/mm/yyyy");
  guide.getRange("C8").formulas = [[`=COUNTA('Phiếu chấm'!K2:K${rows.length+1})`]];
  guide.getRange("D8").values = [["Tổng số câu"]];
  guide.getRange("E8").values = [[rows.length]];
  guide.getRange("C8").setNumberFormat("#,##0");
  guide.getRange("E8").setNumberFormat("#,##0");
  const instructions = [
    "1. Điền họ tên, chuyên môn và ngày chấm ở trên. Mở tab Phiếu chấm để tự giải từng câu.",
    "2. Nhập mọi phương án đúng theo ký hiệu trên phiếu, ví dụ B hoặc B,D. Chọn số đáp án đúng. Dùng 0 khi đã xác định không có đáp án đúng, hoặc Chưa xác minh khi chưa thể kết luận.",
    "3. Một số câu có ký hiệu hoặc số phương án khác chuẩn. Chấm đúng nội dung đang thấy và ghi vấn đề vào nhận xét.",
    "4. Bốn tiêu chí chấm từ 0 đến 2. Dùng hướng dẫn PDF để chọn điểm và đánh giá độ khó. Ô trống là mục chưa chấm.",
    "5. Chọn một quyết định cuối. Câu 0 hoặc nhiều đáp án đúng không được đánh dấu Dùng ngay. Ghi lý do, trang/mục đã dùng và đề xuất sửa ở cột riêng.",
    "6. Mã học liệu dẫn đến tab Học liệu. Trang tham chiếu dùng để tìm chủ đề. Hãy ghi trang hoặc mục thực tế bạn đã kiểm tra.",
    "7. Nếu đo thời gian, ghi phút chấm và phút sửa riêng. Chọn Đo thực tế hoặc Ước lượng cho thời gian sửa.",
    "8. Giữ nguyên mã câu, nội dung và phương án. Gửi lại bản của mình trước khi trao đổi với người chấm khác.",
  ];
  instructions.forEach((line, i) => {
    const n = i+10;
    guide.getRange(`B${n}:F${n}`).merge();
    guide.getRange(`B${n}`).values = [[line]];
    guide.getRange(`B${n}:F${n}`).format.wrapText = true;
    guide.getRange(`B${n}:F${n}`).format.rowHeight = [26,38,29,28,32,31,28,29][i];
  });
  guide.getRange("B5:E8").format.rowHeight = 23;

  const headers = [
    "Mã câu", "Mã học liệu", "Câu hỏi và phương án", "Phương án đúng tự giải",
    "Số phương án đúng", "Đúng chuyên môn (0–2)", "Rõ nghĩa và giả thiết (0–2)",
    "Phù hợp học liệu (0–2)", "Phương án nhiễu (0–2)", "Độ khó thực tế", "Quyết định",
    "Trang / mục đã đối chiếu", "Lý do và nhận xét", "Đề xuất sửa", "Phút chấm", "Phút sửa", "Cách ghi thời gian sửa",
  ];
  const end = rows.length + 1;
  const all = `A1:Q${end}`;
  form.getRange("A1:Q1").values = [headers];
  form.getRange(`A2:C${end}`).values = rows.map(([id, source, question]) => [id, source, text(question)]);
  const table = form.tables.add(all, true, `PhieuChamGV${reviewer}`);
  table.showFilterButton = true;
  table.showBandedRows = false;
  form.getRange(all).format.font = font;
  form.getRange(`A2:C${end}`).format.fill = white;
  form.getRange(`A2:B${end}`).format.fill = pale;
  form.getRange(`D2:Q${end}`).format.fill = input;
  form.getRange(`A2:Q${end}`).format.verticalAlignment = "top";
  form.getRange(`C2:Q${end}`).format.wrapText = true;
  form.getRange("A1:Q1").format = header;
  form.getRange("A1:Q1").format.rowHeight = 36;
  widths(form,{A:13,B:12,C:69,D:18,E:17,F:17,G:20,H:19,I:18,J:19,K:20,L:26,M:44,N:40,O:12,P:12,Q:23});
  form.freezePanes.freezeRows(1);
  form.getRange(`E2:K${end}`).format.horizontalAlignment = "center";
  form.getRange(`O2:P${end}`).setNumberFormat("0.0");
  form.getRange(`A2:A${end}`).format.rowHeight = 115;
  for (let i = 0; i < rows.length; i++) {
    const lines = rows[i][2].split("\n").reduce((total, content) => total + Math.max(1, Math.ceil(content.length / 66)), 0);
    if (lines > 8) form.getRange(`A${i+2}`).format.rowHeight = Math.min(405, 5+lines*13);
  }
  choices(form,`E2:E${end}`,["0","1","2","3","4","5","Chưa xác minh"]);
  for (const column of ["F","G","H","I"]) choices(form,`${column}2:${column}${end}`,["0","1","2"]);
  choices(form,`J2:J${end}`,["Dễ","Vừa","Khó","Chưa xác minh"]);
  choices(form,`K2:K${end}`,["Dùng ngay","Sửa nhẹ","Sửa nhiều","Loại","Cần xác minh"]);
  choices(form,`Q2:Q${end}`,["Đo thực tế","Ước lượng"]);
  form.getRange(`K2:K${end}`).conditionalFormats.add("containsText", {
    text: "Cần xác minh", format: { fill: "#FEE2E2", font: { color: "#991B1B" } },
  });

  const sr = sources.length+1;
  src.getRange(`A1:D${sr}`).values = [["Mã học liệu","Tệp học liệu","Chủ đề của nhiệm vụ","Vị trí tra cứu"],...sources];
  src.getRange(`A1:D${sr}`).format.font = font;
  src.getRange("A1:D1").format = header;
  src.getRange("A1:D1").format.rowHeight = 24;
  src.getRange(`A2:D${sr}`).format.rowHeight = 36;
  src.getRange(`B2:D${sr}`).format.wrapText = true;
  widths(src,{A:15,B:54,C:57,D:31});
  src.freezePanes.freezeRows(1);

  if (mode !== "preview") {
    const file = await SpreadsheetFile.exportXlsx(wb);
    await file.save(path.join(destination,`Phieu_cham_GV${reviewer}.xlsx`));
    console.log(`GV${reviewer}: ${rows.length} rows`);
  } else {
    for (const [name, range, stem] of [["Bắt đầu","A1:F18","guide"],["Phiếu chấm","A1:K5","form"],["Học liệu","A1:D7","sources"]]) {
      try {
        const image = await wb.render({sheetName:name,range,scale:.85,format:"png"});
        await fs.writeFile(path.join(scratch,`${stem}.png`),new Uint8Array(await image.arrayBuffer()));
      } catch (e) {
        console.log("Preview unavailable",name,String(e).slice(0,160));
      }
    }
  }
}
