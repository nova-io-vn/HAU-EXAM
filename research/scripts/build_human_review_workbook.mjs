import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const [packetPath, outputPath, reviewPath] = process.argv.slice(2);
const questions = JSON.parse(await fs.readFile(packetPath, 'utf8'));
const reviews = reviewPath ? JSON.parse(await fs.readFile(reviewPath, 'utf8')) : [];
const byId = new Map(reviews.map(row => [row.blind_id, row]));
assert(questions.length > 0);
assert.equal(new Set(questions.map(row => row.blind_id)).size, questions.length);
assert(!reviewPath || byId.size === questions.length);

const workbook = Workbook.create();
const font = 'Helvetica Neue';
const ink = '#233B50';
const rule = '#C6D6DF';
const blank = '#FFF4D6';

function table(name, title, hint, headers, widths, rows, inputFrom = null) {
  const sheet = workbook.worksheets.add(name);
  sheet.showGridLines = false;
  const lastRow = rows.length + 7;
  const body = sheet.getRangeByIndexes(1, 1, lastRow - 1, headers.length);
  body.format.font = { name: font, size: 10, color: ink };
  body.format.verticalAlignment = 'center';
  sheet.getRange('A1:A2').format.columnWidth = 2.71484375;
  sheet.getRange('A2').values = [['x']];
  sheet.getRange('A2').format.font = { name: font, size: 10, color: '#8CA5B3' };
  sheet.getRange('B2:B3').values = [[title], [name]];
  sheet.getRange('B2').format.font = { name: font, size: 14, bold: true, color: ink };
  const titleLine = sheet.getRangeByIndexes(1, 1, 1, headers.length);
  titleLine.format.rowHeight = 22;
  titleLine.format.borders = { bottom: { style: 'thin', color: rule } };
  sheet.getRange('B3').format.rowHeight = 14;
  sheet.getRange('B5').values = [[hint]];
  sheet.getRange('B5').format.font = { name: font, size: 10, color: ink, italic: true };

  for (const [column, width] of widths.entries()) {
    sheet.getRangeByIndexes(6, column + 1, lastRow - 6, 1).format.columnWidthPx = width;
  }
  const heading = sheet.getRangeByIndexes(6, 1, 1, headers.length);
  heading.values = [headers];
  heading.format.fill = '#F2F2F2';
  heading.format.font = { name: font, size: 10, bold: true, color: ink };
  heading.format.horizontalAlignment = 'center';
  heading.format.verticalAlignment = 'center';
  heading.format.wrapText = true;
  heading.format.rowHeight = 30;
  heading.format.borders = { bottom: { style: 'thin', color: rule } };

  const detail = sheet.getRangeByIndexes(7, 1, rows.length, headers.length);
  detail.values = rows;
  detail.format.wrapText = true;
  detail.format.rowHeight = 14;
  if (inputFrom !== null) {
    sheet.getRangeByIndexes(7, inputFrom + 1, rows.length, headers.length - inputFrom).format.fill = blank;
  }
  return sheet;
}

const headers = ['Mã phiếu', 'Phương án giải được', 'Lập luận A', 'Lập luận B', 'Lập luận C', 'Lập luận D',
  'Đáp án duy nhất', 'Chính xác (0–2)', 'Thuộc học liệu (0–2)', 'Căn cứ chứng minh (0–2)',
  'Bám chủ đề (0–2)', 'Rõ ràng (0–2)', 'Nhiễu (0–2)', 'Độ khó so với trung bình', 'Bloom',
  'Loại mới', 'Mã tài liệu, trang hoặc mục', 'Lập luận từ nguồn', 'Quyết định sơ bộ', 'Phút sửa', 'Đề xuất sửa'];
const decisions = { ACCEPT: 'Dùng ngay', MINOR_REVISION: 'Sửa nhẹ', MAJOR_REVISION: 'Sửa nhiều',
  REJECT: 'Loại', NEEDS_HUMAN_REVIEW: 'Cần xác minh' };
const optionAnalysis = (row, label) => {
  const parts = row.option_analysis.split(/ \/ /u);
  const found = parts.find(part => {
    const heading = part.match(/^[ABCD](?:(?:,\s*|\s+và\s+)[ABCD])*/u)?.[0];
    return heading?.includes(label);
  });
  return found ?? `Xem ghi chú chung của ${row.blind_id} ở trang Đối chiếu khóa.`;
};
const reviewRows = questions.map(({ blind_id: id, options }) => {
  const row = byId.get(id);
  if (!row) return [id, ...headers.slice(1).map(() => null)];
  const anchor = row.source_groundedness;
  const score = { SUPPORTS: 2, RELATED: 1, CONTRADICTS: 0 };
  const uniqueness = row.answer_unique === null ? 'Chưa xác minh' : row.answer_unique ? 'Duy nhất' :
    row.expected.length === 0 ? 'Không có đáp án' : 'Nhiều đáp án';
  return [id, row.expected === null ? 'Chưa xác minh' : row.expected.join(', ') || 'Không có đáp án',
    ...['A','B','C','D'].map(label => label in options ? optionAnalysis(row, label) : null),
    uniqueness, row.expected === null ? 'NA' : row.expected.length ? 2 : 0, anchor ? 2 : 'NA',
    anchor ? score[anchor.source_support] : 'NA', 'NA', row.clarity_score, row.distractor_score,
    row.difficulty_estimate, row.bloom, 'Chưa xác minh', anchor ? `${anchor.document_id}, ${anchor.physical_page_or_window}` : null,
    anchor?.explanation ?? 'Chưa xác nhận đoạn chứng minh.', decisions[row.editorial_decision], null,
    row.proposed_revision === '—' ? null : row.proposed_revision];
});
const review = table('Phiếu chấm', 'Phiếu chấm mù câu hỏi trắc nghiệm',
  reviewPath ? 'Đánh giá chuyên môn có hỗ trợ AI. Khóa gốc được đối chiếu sau khi chốt lời giải độc lập.' :
    'Mở trang Câu hỏi theo mã phiếu. Giải trước, sau đó ghi nhận bằng chứng và quyết định sơ bộ.', headers,
  [83, 115, 220, 220, 220, 220, 108, 100, 104, 105, 90, 84, 78, 130, 108, 140, 175, 250, 155, 72, 250],
  reviewRows, reviewPath ? null : 1);
review.freezePanes.freezeRows(7);
if (reviewPath) review.getRange(`B8:V${questions.length + 7}`).format.rowHeight = 58;
const validation = (sheet, column, values) => {
  sheet.getRange(`${column}8:${column}${questions.length + 7}`).dataValidation = { rule: { type: 'list', values } };
};
validation(review, 'H', ['Duy nhất', 'Nhiều đáp án', 'Không có đáp án', 'Chưa xác minh']);
for (const column of ['I', 'J', 'K', 'L', 'M', 'N']) validation(review, column, ['0', '1', '2', 'NA']);
validation(review, 'O', ['Dễ', 'Vừa', 'Khó', 'Chưa xác minh']);
validation(review, 'P', ['Nhớ', 'Hiểu', 'Vận dụng', 'Phân tích', 'Đánh giá', 'Sáng tạo', 'Chưa xác minh']);
validation(review, 'Q', ['Chuyển thể', 'Đổi dữ kiện', 'Vận dụng mới', 'Chưa xác minh']);
validation(review, 'T', ['Dùng ngay', 'Sửa nhẹ', 'Sửa nhiều', 'Loại', 'Cần xác minh']);
console.log('Review fields prepared');

const text = value => value?.startsWith('=') ? `'${value}` : value ?? null;
const questionWidths = [82, 310, 210, 210, 210, 210, 200];
const questionRows = questions.map(row => [row.blind_id, text(row.stem),
  ...['A', 'B', 'C', 'D'].map(label => text(row.options[label])),
  [row.source.document, row.source.task_page_window].filter(Boolean).join(', ') || null]);
const questionSheet = table('Câu hỏi', 'Câu dẫn, phương án và cửa sổ học liệu',
  'Nếu có, cột nguồn ghi cửa sổ học liệu của tác vụ. Ghi trang chứng minh cụ thể trong phiếu chấm.',
  ['Mã phiếu', 'Câu dẫn', 'A', 'B', 'C', 'D', 'Học liệu và cửa sổ trang'], questionWidths, questionRows);
questionSheet.freezePanes.freezeRows(7);
for (const [index, row] of questionRows.entries()) {
  const lines = Math.max(...row.map((value, column) => Math.ceil((value?.length ?? 0) / Math.floor((questionWidths[column] - 10) / 7))));
  if (lines > 1) questionSheet.getRangeByIndexes(index + 7, 1, 1, row.length).format.rowHeight = Math.min(409, (lines + 1) * 14);
}

if (reviewPath) {
  const compare = table('Đối chiếu khóa', 'Đối chiếu sau khi chốt lời giải',
    'Khóa hiển thị theo thứ tự đã xáo. Cột nhận xét lưu phân tích đầy đủ. Phút sửa chưa được đo.',
    ['Mã phiếu','Lời giải độc lập','Khóa gốc','Khóa đúng','Đúng và duy nhất','Mã lỗi', 'Quyết định có xét nguồn', 'Nhận xét đầy đủ'],
    [85, 125, 80, 110, 120, 115, 150, 570],
    reviews.map(row => [row.blind_id, row.expected === null ? 'Chưa xác minh' : row.expected.join(', ') || 'Không có đáp án',
      row.original_key.join(', '), row.answer_correct === null ? 'Chưa xác minh' : row.answer_correct ? 'Đúng' : 'Sai',
      row.correct_and_unique === null ? 'Chưa xác minh' : row.correct_and_unique ? 'Có' : 'Không', row.error_codes.join(', '),
      decisions[row.status], row.option_analysis]));
  compare.getRange(`B8:I${questions.length + 7}`).format.rowHeight = 62;
  compare.freezePanes.freezeRows(7);
}
console.log('Blinded questions prepared');

const rubricRows = [
  ['Chính xác', 'Sai sự kiện hoặc phép tính.', 'Sai sót nhỏ, kết quả giữ nguyên.', 'Dữ kiện và phép tính nhất quán.'],
  ['Thuộc học liệu', 'Nội dung nằm ngoài học liệu.', 'Cùng chủ đề, thiếu một phần.', 'Học liệu xác nhận nội dung.'],
  ['Căn cứ chứng minh', 'Mâu thuẫn hoặc không liên quan.', 'Liên quan, thiếu mắt xích lập luận.', 'Đủ dữ kiện và giả thiết để chứng minh.'],
  ['Bám chủ đề', 'Lạc chủ đề.', 'Đo một phần mục tiêu.', 'Đúng mục tiêu chuyên môn.'],
  ['Rõ ràng', 'Thiếu điều kiện hoặc mơ hồ.', 'Hiểu được, cần sửa từ ngữ.', 'Câu dẫn đứng độc lập, đủ điều kiện.'],
  ['Phương án nhiễu', 'Quá hiển nhiên hoặc có đáp án đúng thêm.', 'Có một số phương án nhiễu yếu.', 'Các phương án sai hợp lý và giải thích được.'],
];
const rubric = table('Thang đánh giá', 'Tiêu chí giải mù và đánh giá ngữ nghĩa',
  'Dùng NA khi thiếu nguồn hoặc tiêu chí chưa thể đánh giá. Ghi rõ lý do trong cột lập luận.',
  ['Tiêu chí', '0 điểm', '1 điểm', '2 điểm'], [150, 268, 268, 268], rubricRows);
rubric.getRange('B14:E14').format.rowHeight = 8;
rubric.getRange('B15:E18').values = [
  ['Nộp phiếu', 'Lưu bản chấm trước khi nhận khóa hoặc lời giải gốc.', null, null],
  ['Đối chiếu sau khi nộp', 'Điền tính đúng của khóa, chất lượng lời giải và quyết định cuối trên bản đối chiếu riêng.', null, null],
  ['Tính duy nhất', 'Nếu nhiều phương án đúng, ghi tất cả phương án và điều kiện tương ứng.', null, null],
  ['Nguồn', 'Ghi riêng khớp nội dung, khả năng chứng minh và bằng chứng thuộc ngữ cảnh gửi mô hình.', null, null],
];
rubric.getRange('B15:E18').format.font = { name: font, size: 10, color: ink };
rubric.getRange('B15:B18').format.font.bold = true;
rubric.getRange('B15:E18').format.rowHeight = 17;

workbook.recalculate();
assert.equal(review.getRange('B8').values[0][0], questionSheet.getRange('B8').values[0][0]);
assert.equal(review.getRange(`B${questions.length + 7}`).values[0][0], questions.at(-1).blind_id);
const result = await SpreadsheetFile.exportXlsx(workbook);
await result.save(outputPath);
console.log('Workbook exported');
