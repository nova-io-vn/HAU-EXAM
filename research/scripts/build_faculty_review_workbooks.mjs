import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [input, folder] = process.argv.slice(2);
const packet = JSON.parse(await fs.readFile(input, "utf8"));
const font = "Helvetica Neue";
const ink = "#233B50";
const rule = "#C6D6DF";
const entryColor = "#FFF4D6";
const decisions = ["Dùng ngay", "Sửa nhẹ", "Sửa nhiều", "Loại", "Cần xác minh"];
const threePoints = ["0", "1", "2", "NA"];

function sheetTable(book, config) {
  const { name, title, hint, headers, widths, rows, editable, freeze, validations, rowHeight = 27 } = config;
  assert.equal(headers.length, widths.length, name);
  assert(rows.every(row => row.length === headers.length), name);
  const sheet = book.worksheets.add(name);
  sheet.showGridLines = false;
  const finalRow = 7 + rows.length;
  const area = sheet.getRangeByIndexes(1, 1, finalRow - 1, headers.length);
  area.format.font = { name: font, size: 10, color: ink };
  area.format.verticalAlignment = "center";
  sheet.getRange("A1:A2").format.columnWidth = 2.83203125;
  sheet.getRange("A2").values = [["x"]];
  sheet.getRange("A2").format.font = { name: font, size: 10, color: "#8CA5B3" };
  sheet.getRange("B2:B3").values = [[title], [name]];
  sheet.getRange("B2").format.font = { name: font, size: 14, bold: true, color: ink };
  const titleLine = sheet.getRangeByIndexes(1, 1, 1, headers.length);
  titleLine.format.rowHeight = 23;
  titleLine.format.borders = { bottom: { style: "thin", color: rule } };
  sheet.getRange("B5").values = [[hint]];
  sheet.getRange("B5").format.font = { name: font, size: 10, color: ink, italic: true };

  widths.forEach((width, column) => {
    sheet.getRangeByIndexes(6, column + 1, rows.length + 1, 1).format.columnWidthPx = width;
  });
  const header = sheet.getRangeByIndexes(6, 1, 1, headers.length);
  header.values = [headers];
  header.format.fill = "#F2F2F2";
  header.format.font = { name: font, size: 10, color: ink, bold: true };
  header.format.horizontalAlignment = "center";
  header.format.wrapText = true;
  header.format.rowHeight = 30;
  header.format.borders = { bottom: { style: "thin", color: rule } };

  const detail = sheet.getRangeByIndexes(7, 1, rows.length, headers.length);
  detail.values = rows;
  detail.format.wrapText = true;
  detail.format.rowHeight = rowHeight;
  if (editable !== undefined) {
    const input = sheet.getRangeByIndexes(7, editable + 1, rows.length, headers.length - editable);
    input.format.fill = entryColor;
  }
  for (const [column, values] of Object.entries(validations ?? {})) {
    sheet.getRange(column + "8:" + column + finalRow).dataValidation = { rule: { type: "list", values } };
  }
  if (freeze) sheet.freezePanes.freezeRows(7);
  return sheet;
}

function addQuestionPair(book, questions, reviewName, sourceName, title) {
  const entryHeaders = [
    "Mã câu", "Loại câu", "Phương án đúng", "Câu dẫn đủ dữ kiện", "Thuộc học liệu (0–2)", "Rõ ràng (0–2)",
    "Nhiễu (0–2)", "Độ khó", "Quyết định sơ bộ", "Lập luận theo từng phương án",
    "Nguồn, trang hoặc mục", "Đề xuất sửa", "Phút sửa thực tế",
  ];
  sheetTable(book, {
    name: reviewName, title: "Phiếu giải " + title,
    hint: "Đọc câu ở tab " + sourceName + " theo mã. Điền các ô màu vàng.",
    headers: entryHeaders,
    widths: [85, 127, 125, 126, 112, 90, 84, 93, 150, 250, 210, 230, 88],
    rows: questions.map(q => [q.code, q.kind, ...Array(entryHeaders.length - 2).fill(null)]),
    editable: 2, freeze: true,
    validations: { E: ["Đủ", "Thiếu", "NA"], F: threePoints, G: threePoints, H: threePoints,
      I: ["Dễ", "Vừa", "Khó", "NA"], J: decisions },
  });
  sheetTable(book, {
    name: sourceName, title: "Câu dẫn và phương án " + title,
    hint: "Thứ tự A–D dùng theo phiếu này. Nguồn tra cứu được ghi cạnh câu.",
    headers: ["Mã câu", "Loại câu", "Chủ đề", "Câu dẫn", "A", "B", "C", "D", "Phương án khác", "Nguồn tra cứu"],
    widths: [85, 105, 112, 350, 210, 210, 210, 210, 155, 280],
    rows: questions.map(q => [q.code, q.kind, q.topic, q.stem,
      ...[..."ABCD"].map(label => q.options[label] ?? null), q.extra_options, q.reference]),
    freeze: true, rowHeight: 78,
  });
}

function addEvidence(book) {
  sheetTable(book, {
    name: "Phiếu căn cứ", title: "Đánh giá trích dẫn và căn cứ",
    hint: "Giải câu trước. Sau đó dùng mã ngữ cảnh để đối chiếu ở tab Đoạn học liệu.",
    headers: ["Mã câu", "Mã ngữ cảnh", "Trích dẫn", "Khớp chữ", "Phương án được chứng minh",
      "Phương án bị bác bỏ", "Đoạn hoặc vị trí trong nguồn", "Lý do"],
    widths: [86, 104, 365, 146, 160, 150, 210, 300],
    rows: packet.evidence.map(x => [x.code, x.context_code, x.quote ?? "Không có trích dẫn",
      null, null, null, null, null]),
    editable: 3, freeze: true, rowHeight: 64,
    validations: { E: ["Khớp", "Không khớp", "Thiếu trích dẫn", "NA"] },
  });
  sheetTable(book, {
    name: "Đoạn học liệu", title: "Ngữ cảnh dùng khi sinh câu",
    hint: "Mỗi mã ngữ cảnh tương ứng với một chủ đề. Đoạn được trình bày theo thứ tự đã gửi.",
    headers: ["Mã ngữ cảnh", "Chủ đề", "Học liệu", "Văn bản đoạn đã gửi"],
    widths: [100, 130, 230, 610],
    rows: packet.contexts.map(x => [x.code, x.topic, x.reference, x.passage.replace(/\r/g, "")]),
    freeze: true, rowHeight: 230,
  });
  sheetTable(book, {
    name: "Dữ kiện truy hồi", title: "Đối chiếu dữ kiện với học liệu gốc",
    hint: "Đọc dữ kiện, tra học liệu gốc và ghi phần chứng minh ở các ô màu vàng.",
    headers: ["Mã dữ kiện", "Chủ đề", "Dữ kiện cần kiểm", "Nguồn tra cứu", "Tìm thấy trong nguồn",
      "Trang hoặc mục", "Đoạn hoặc công thức", "Ghi chú"],
    widths: [103, 110, 300, 240, 160, 125, 290, 220],
    rows: packet.facts.map(x => [x.code, x.topic, x.fact, x.reference, null, null, null, null]),
    editable: 4, freeze: true, rowHeight: 42,
    validations: { F: ["Có", "Một phần", "Không tìm thấy", "NA"] },
  });
}

async function save(book, file) {
  book.recalculate();
  await fs.mkdir(path.dirname(file), { recursive: true });
  const xlsx = await SpreadsheetFile.exportXlsx(book);
  await xlsx.save(file);
}

const workbook = Workbook.create();
addQuestionPair(workbook, packet.experiment, "Chấm thí nghiệm", "Câu thí nghiệm", "mẫu thí nghiệm");
addQuestionPair(workbook, packet.bank, "Chấm ngân hàng", "Câu ngân hàng", "ngân hàng câu hỏi");
addEvidence(workbook);
sheetTable(workbook, {
  name: "Ghi chú kỹ thuật", title: "Ghi chú kỹ thuật trong thí nghiệm",
  hint: "Dùng ghi chú này cho câu cache-aside và truyền thông điệp.",
  headers: ["Tài liệu", "Văn bản"], widths: [190, 650],
  rows: [["Ghi chú kỹ thuật", packet.technical_reference.replace(/\r/g, "")]], rowHeight: 340,
});

await save(workbook, path.join(folder, "Toan_bo_709_cau_hoi.xlsx"));
