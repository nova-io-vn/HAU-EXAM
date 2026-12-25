// Realistic demo data for HAU EXAM video recording (all fictional).
const U = (n) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
const ok = (data, code = 'SUCCESS') => ({ success: true, code, message: 'Thành công', data });
const page = (items) => ok({ content: items, items, page: 0, number: 0, size: Math.max(20, items.length), totalElements: items.length, totalPages: 1 });
const now = Date.now();
const ago = (h) => new Date(now - h * 3600e3).toISOString();

const ids = {
  user: U(1), subjectAdmin: U(2), sysAdmin: U(3),
  lect2: U(4), lect3: U(5), lect4: U(6), pending1: U(7), pending2: U(8), pending3: U(9),
};
const faculties = [
  { id: U(101), code: 'CNTT', name: 'Công nghệ thông tin', active: true, lecturerCount: 48, subjectAdmins: [{ userId: ids.subjectAdmin, fullName: 'Trần Thu Hà', academicTitle: 'TS', lecturerCode: 'GV1002' }] },
  { id: U(102), code: 'KT', name: 'Kiến trúc', active: true, lecturerCount: 72, subjectAdmins: [] },
  { id: U(103), code: 'XD', name: 'Xây dựng', active: true, lecturerCount: 65, subjectAdmins: [] },
  { id: U(104), code: 'QH', name: 'Quy hoạch đô thị và nông thôn', active: true, lecturerCount: 39, subjectAdmins: [] },
  { id: U(105), code: 'KTMT', name: 'Kỹ thuật hạ tầng và Môi trường đô thị', active: true, lecturerCount: 41, subjectAdmins: [] },
];
const people = {
  [ids.user]: { id: ids.user, userId: ids.user, lecturerCode: 'GV1001', fullName: 'Nguyễn Minh Anh', academicTitle: null, academicDegree: 'ThS', role: 'USER', facultyId: 'CNTT', facultyName: 'Công nghệ thông tin', email: 'minhanh@hau.edu.vn', phone: '0912 345 678', status: 'ACTIVE', createdAt: ago(2400) },
  [ids.subjectAdmin]: { id: ids.subjectAdmin, userId: ids.subjectAdmin, lecturerCode: 'GV1002', fullName: 'Trần Thu Hà', academicTitle: null, academicDegree: 'TS', role: 'SUBJECT_ADMIN', facultyId: 'CNTT', facultyName: 'Công nghệ thông tin', email: 'thuha@hau.edu.vn', status: 'ACTIVE', createdAt: ago(5000) },
  [ids.sysAdmin]: { id: ids.sysAdmin, userId: ids.sysAdmin, lecturerCode: 'ADMIN01', fullName: 'Phạm Quốc Hưng', academicDegree: 'ThS', role: 'SYSTEM_ADMIN', facultyId: null, facultyName: null, email: 'admin@hau.edu.vn', status: 'ACTIVE', createdAt: ago(9000) },
  [ids.lect2]: { id: ids.lect2, userId: ids.lect2, lecturerCode: 'GV1004', fullName: 'Lê Hoàng Nam', academicDegree: 'ThS', role: 'USER', facultyId: 'CNTT', facultyName: 'Công nghệ thông tin', email: 'hoangnam@hau.edu.vn', status: 'ACTIVE', createdAt: ago(3000) },
  [ids.lect3]: { id: ids.lect3, userId: ids.lect3, lecturerCode: 'GV2011', fullName: 'Vũ Thị Lan', academicDegree: 'TS', role: 'USER', facultyId: 'KT', facultyName: 'Kiến trúc', email: 'vulan@hau.edu.vn', status: 'ACTIVE', createdAt: ago(3500) },
  [ids.lect4]: { id: ids.lect4, userId: ids.lect4, lecturerCode: 'GV3020', fullName: 'Đỗ Đức Thắng', academicDegree: 'ThS', role: 'SUBJECT_ADMIN', facultyId: 'XD', facultyName: 'Xây dựng', email: 'ducthang@hau.edu.vn', status: 'ACTIVE', createdAt: ago(4200) },
  [ids.pending1]: { id: ids.pending1, userId: ids.pending1, lecturerCode: 'GV1031', fullName: 'Hoàng Gia Bảo', academicDegree: 'ThS', role: 'USER', facultyId: 'CNTT', facultyName: 'Công nghệ thông tin', email: 'giabao@hau.edu.vn', status: 'PENDING_APPROVAL', createdAt: ago(5) },
  [ids.pending2]: { id: ids.pending2, userId: ids.pending2, lecturerCode: 'GV2045', fullName: 'Ngô Phương Linh', academicDegree: 'KS', role: 'USER', facultyId: 'KT', facultyName: 'Kiến trúc', email: 'phuonglinh@hau.edu.vn', status: 'PENDING_APPROVAL', createdAt: ago(20) },
  [ids.pending3]: { id: ids.pending3, userId: ids.pending3, lecturerCode: 'GV3052', fullName: 'Bùi Tiến Dũng', academicDegree: 'ThS', role: 'USER', facultyId: 'XD', facultyName: 'Xây dựng', email: 'tiendung@hau.edu.vn', status: 'PENDING_APPROVAL', createdAt: ago(30) },
};

const subjects = [
  { id: U(201), code: 'TTNT', name: 'Trí tuệ nhân tạo', managingFacultyId: 'CNTT', credits: 3, description: 'Tìm kiếm, biểu diễn tri thức, học máy cơ bản.' },
  { id: U(202), code: 'CSDL', name: 'Cơ sở dữ liệu', managingFacultyId: 'CNTT', credits: 3, description: 'Mô hình quan hệ, SQL, chuẩn hóa.' },
  { id: U(203), code: 'JAVA', name: 'Lập trình Java', managingFacultyId: 'CNTT', credits: 3, description: 'Lập trình hướng đối tượng với Java.' },
  { id: U(204), code: 'MMT', name: 'Mạng máy tính', managingFacultyId: 'CNTT', credits: 3, description: 'Mô hình OSI, TCP/IP, định tuyến.' },
];
const chapters = [
  { id: U(301), subjectId: U(201), code: 'C1', name: 'Tổng quan về trí tuệ nhân tạo', ordinal: 1 },
  { id: U(302), subjectId: U(201), code: 'C2', name: 'Tìm kiếm trong không gian trạng thái', ordinal: 2 },
  { id: U(303), subjectId: U(201), code: 'C3', name: 'Biểu diễn tri thức và suy diễn', ordinal: 3 },
  { id: U(304), subjectId: U(201), code: 'C4', name: 'Học máy cơ bản', ordinal: 4 },
  { id: U(311), subjectId: U(202), code: 'C1', name: 'Mô hình dữ liệu quan hệ', ordinal: 1 },
  { id: U(312), subjectId: U(202), code: 'C2', name: 'Ngôn ngữ truy vấn SQL', ordinal: 2 },
  { id: U(313), subjectId: U(202), code: 'C3', name: 'Chuẩn hóa cơ sở dữ liệu', ordinal: 3 },
];
const topics = [
  { id: U(401), chapterId: U(301), code: 'T1', name: 'Khái niệm và lịch sử phát triển' },
  { id: U(402), chapterId: U(301), code: 'T2', name: 'Tác tử thông minh' },
  { id: U(403), chapterId: U(302), code: 'T3', name: 'Tìm kiếm mù (BFS, DFS)' },
  { id: U(404), chapterId: U(302), code: 'T4', name: 'Tìm kiếm có thông tin (A*)' },
  { id: U(405), chapterId: U(303), code: 'T5', name: 'Logic mệnh đề' },
  { id: U(406), chapterId: U(304), code: 'T6', name: 'Học có giám sát' },
  { id: U(411), chapterId: U(311), code: 'T1', name: 'Khóa và ràng buộc' },
  { id: U(412), chapterId: U(312), code: 'T2', name: 'Truy vấn kết nối' },
  { id: U(413), chapterId: U(313), code: 'T3', name: 'Phụ thuộc hàm và dạng chuẩn' },
];
const knowledgeItems = [
  { id: U(501), topicId: U(401), code: 'K1', name: 'Định nghĩa trí tuệ nhân tạo', ordinal: 1, targetEasy: 4, targetMedium: 3, targetHard: 1 },
  { id: U(502), topicId: U(401), code: 'K2', name: 'Phép thử Turing', ordinal: 2, targetEasy: 2, targetMedium: 2, targetHard: 1 },
  { id: U(503), topicId: U(402), code: 'K3', name: 'Môi trường của tác tử', ordinal: 1, targetEasy: 3, targetMedium: 3, targetHard: 2 },
  { id: U(504), topicId: U(403), code: 'K4', name: 'Thuật toán BFS', ordinal: 1, targetEasy: 3, targetMedium: 4, targetHard: 2 },
  { id: U(505), topicId: U(403), code: 'K5', name: 'Thuật toán DFS', ordinal: 2, targetEasy: 3, targetMedium: 3, targetHard: 2 },
  { id: U(506), topicId: U(404), code: 'K6', name: 'Hàm heuristic chấp nhận được', ordinal: 1, targetEasy: 2, targetMedium: 4, targetHard: 3 },
  { id: U(507), topicId: U(405), code: 'K7', name: 'Suy diễn tiến và lùi', ordinal: 1, targetEasy: 2, targetMedium: 3, targetHard: 2 },
  { id: U(508), topicId: U(406), code: 'K8', name: 'Hồi quy tuyến tính', ordinal: 1, targetEasy: 3, targetMedium: 3, targetHard: 2 },
];

const qText = [
  ['Thuật toán tìm kiếm nào luôn tìm được lời giải có số bước ít nhất khi chi phí mỗi bước bằng nhau?', ['Tìm kiếm theo chiều sâu (DFS)', 'Tìm kiếm theo chiều rộng (BFS)', 'Tìm kiếm leo đồi', 'Tìm kiếm tham lam'], 1, 'EASY', U(403), U(504), U(302)],
  ['Hàm heuristic h(n) được gọi là chấp nhận được (admissible) khi nào?', ['h(n) luôn lớn hơn chi phí thực tới đích', 'h(n) không bao giờ vượt quá chi phí thực tới đích', 'h(n) luôn bằng 0', 'h(n) bằng chi phí từ gốc tới n'], 1, 'MEDIUM', U(404), U(506), U(302)],
  ['Phép thử Turing được Alan Turing đề xuất nhằm mục đích gì?', ['Đo tốc độ xử lý của máy tính', 'Đánh giá khả năng máy thể hiện hành vi thông minh như con người', 'Kiểm tra lỗi phần mềm', 'Đo dung lượng bộ nhớ'], 1, 'EASY', U(401), U(502), U(301)],
  ['Trong thuật toán A*, hàm đánh giá f(n) được tính như thế nào?', ['f(n) = g(n) − h(n)', 'f(n) = g(n) × h(n)', 'f(n) = g(n) + h(n)', 'f(n) = h(n)'], 2, 'MEDIUM', U(404), U(506), U(302)],
  ['Môi trường mà tác tử không thể quan sát toàn bộ trạng thái được gọi là gì?', ['Môi trường quan sát được một phần', 'Môi trường tất định', 'Môi trường tĩnh', 'Môi trường rời rạc'], 0, 'MEDIUM', U(402), U(503), U(301)],
  ['Độ phức tạp không gian của DFS với độ sâu tối đa m và hệ số nhánh b là?', ['O(b^m)', 'O(bm)', 'O(m)', 'O(b)'], 1, 'HARD', U(403), U(505), U(302)],
  ['Suy diễn lùi (backward chaining) bắt đầu từ đâu?', ['Từ các sự kiện đã biết', 'Từ mục tiêu cần chứng minh', 'Từ luật ngẫu nhiên', 'Từ tập luật rỗng'], 1, 'MEDIUM', U(405), U(507), U(303)],
  ['Học có giám sát khác học không giám sát ở điểm nào?', ['Không cần dữ liệu', 'Dữ liệu huấn luyện có nhãn', 'Chỉ dùng cho ảnh', 'Không có hàm mất mát'], 1, 'EASY', U(406), U(508), U(304)],
  ['Thuật toán nào đảm bảo tối ưu nếu heuristic nhất quán?', ['Leo đồi', 'Tham lam theo heuristic', 'A* trên đồ thị', 'DFS giới hạn độ sâu'], 2, 'HARD', U(404), U(506), U(302)],
  ['Khái niệm “tác tử hợp lý” (rational agent) nghĩa là?', ['Tác tử luôn biết trước kết quả', 'Tác tử chọn hành động tối đa hóa độ đo hiệu năng kỳ vọng', 'Tác tử hành động ngẫu nhiên', 'Tác tử không có cảm biến'], 1, 'MEDIUM', U(402), U(503), U(301)],
];
const statuses = ['PENDING_REVIEW', 'PENDING_REVIEW', 'APPROVED', 'APPROVED', 'PENDING_REVIEW', 'DRAFT', 'APPROVED', 'NEED_REVISION', 'APPROVED', 'APPROVED'];
const questions = qText.map(([content, opts, correct, difficulty, topicId, kId, chapterId], i) => ({
  id: U(600 + i), facultyId: 'CNTT', subjectId: U(201), subjectName: 'Trí tuệ nhân tạo', chapterId, topicId, knowledgeItemId: kId,
  content: `<p>${content}</p>`, type: 'SINGLE_CHOICE', difficulty, source: i % 3 === 0 ? 'AI' : 'MANUAL', aiGenerated: i % 3 === 0,
  status: statuses[i], createdBy: i % 2 ? ids.lect2 : ids.user, reviewedBy: statuses[i] === 'APPROVED' ? ids.subjectAdmin : null,
  createdAt: ago(3 + i * 7), updatedAt: ago(1 + i * 5), submittedAt: ago(2 + i * 5),
  explanation: 'Giải thích: dựa trên định nghĩa trong giáo trình Trí tuệ nhân tạo, chương ' + (chapters.find(c => c.id === chapterId)?.ordinal || 1) + '.',
  options: opts.map((o, j) => ({ id: U(700 + i * 10 + j), label: 'ABCD'[j], content: o, correct: j === correct, sortOrder: j, imageUrl: null })),
  reviewHistory: statuses[i] === 'APPROVED' ? [{ id: U(800 + i), action: 'APPROVED', actorId: ids.subjectAdmin, reason: 'Nội dung chính xác, phương án nhiễu hợp lý.', createdAt: ago(1 + i) }] : [],
  assignmentId: null,
}));

const assignments = [
  { id: U(901), facultyId: 'CNTT', subjectId: U(201), chapterId: U(302), topicId: null, knowledgeItemId: null, lecturerId: ids.user, assignedBy: ids.subjectAdmin, requiredQuestionCount: 20, requiredEasy: 8, requiredMedium: 8, requiredHard: 4, createdCount: 14, submittedCount: 10, approvedCount: 7, deadline: '2026-12-20', status: 'IN_PROGRESS', note: 'Ưu tiên câu hỏi về A* và heuristic.', createdAt: ago(120) },
  { id: U(902), facultyId: 'CNTT', subjectId: U(202), chapterId: U(312), topicId: null, knowledgeItemId: null, lecturerId: ids.lect2, assignedBy: ids.subjectAdmin, requiredQuestionCount: 15, requiredEasy: 5, requiredMedium: 7, requiredHard: 3, createdCount: 15, submittedCount: 15, approvedCount: 15, deadline: '2026-12-05', status: 'COMPLETED', note: '', createdAt: ago(400) },
  { id: U(903), facultyId: 'CNTT', subjectId: U(201), chapterId: U(304), topicId: null, knowledgeItemId: null, lecturerId: ids.user, assignedBy: ids.subjectAdmin, requiredQuestionCount: 10, requiredEasy: 4, requiredMedium: 4, requiredHard: 2, createdCount: 0, submittedCount: 0, approvedCount: 0, deadline: '2026-12-28', status: 'ASSIGNED', note: 'Học máy cơ bản – hồi quy tuyến tính.', createdAt: ago(10) },
];

const matrixRules = [
  { id: U(1001), chapterId: U(301), topicId: null, knowledgeItemId: null, difficulty: 'EASY', questionCount: 4 }, { id: U(1002), chapterId: U(301), topicId: null, knowledgeItemId: null, difficulty: 'MEDIUM', questionCount: 3 }, { id: U(1003), chapterId: U(301), topicId: null, knowledgeItemId: null, difficulty: 'HARD', questionCount: 1 },
  { id: U(1004), chapterId: U(302), topicId: null, knowledgeItemId: null, difficulty: 'EASY', questionCount: 4 }, { id: U(1005), chapterId: U(302), topicId: null, knowledgeItemId: null, difficulty: 'MEDIUM', questionCount: 6 }, { id: U(1006), chapterId: U(302), topicId: null, knowledgeItemId: null, difficulty: 'HARD', questionCount: 3 },
  { id: U(1007), chapterId: U(303), topicId: null, knowledgeItemId: null, difficulty: 'EASY', questionCount: 2 }, { id: U(1008), chapterId: U(303), topicId: null, knowledgeItemId: null, difficulty: 'MEDIUM', questionCount: 3 }, { id: U(1009), chapterId: U(303), topicId: null, knowledgeItemId: null, difficulty: 'HARD', questionCount: 2 },
  { id: U(1010), chapterId: U(304), topicId: null, knowledgeItemId: null, difficulty: 'EASY', questionCount: 2 }, { id: U(1011), chapterId: U(304), topicId: null, knowledgeItemId: null, difficulty: 'MEDIUM', questionCount: 3 }, { id: U(1012), chapterId: U(304), topicId: null, knowledgeItemId: null, difficulty: 'HARD', questionCount: 2 },
];
const matrices = [
  { id: U(1101), name: 'Ma trận thi cuối kỳ – Trí tuệ nhân tạo', facultyId: 'CNTT', facultyCode: 'CNTT', facultyName: 'Công nghệ thông tin', subjectId: U(201), subjectCode: 'TTNT', subjectName: 'Trí tuệ nhân tạo', totalQuestions: 35, rules: matrixRules, createdAt: ago(200), updatedAt: ago(30) },
  { id: U(1102), name: 'Ma trận kiểm tra giữa kỳ – Cơ sở dữ liệu', facultyId: 'CNTT', facultyCode: 'CNTT', facultyName: 'Công nghệ thông tin', subjectId: U(202), subjectCode: 'CSDL', subjectName: 'Cơ sở dữ liệu', totalQuestions: 25, rules: [], createdAt: ago(500), updatedAt: ago(90) },
];
const versions = [101, 102, 103, 104].map((code, i) => ({
  id: U(1300 + i), versionCode: code, version: code, questionCount: 35, matrixValid: true, maxOverlapRate: 0.28, generationSeed: 'seed-' + code, createdAt: ago(20),
  questions: questions.slice(0, 8).map((q, j) => ({ id: U(1400 + i * 20 + j), position: j + 1, questionId: q.id, matrixRuleId: matrixRules[j % matrixRules.length].id })),
}));
const exams = [
  { id: U(1201), name: 'Đề thi cuối kỳ Trí tuệ nhân tạo – HK1 2026-2027', examCode: 'TTNT-CK-2026', facultyId: 'CNTT', subjectId: U(201), matrixId: U(1101), durationMinutes: 60, status: 'GENERATED', versionStartCode: 101, versionEndCode: 104, versions, createdAt: ago(20) },
  { id: U(1202), name: 'Kiểm tra giữa kỳ Cơ sở dữ liệu', examCode: 'CSDL-GK-2026', facultyId: 'CNTT', subjectId: U(202), matrixId: U(1102), durationMinutes: 45, status: 'GENERATED', versionStartCode: 201, versionEndCode: 202, versions: versions.slice(0, 2), createdAt: ago(160) },
];

const documents = [
  { id: U(1501), title: 'Giáo trình Trí tuệ nhân tạo – Chương 2', originalName: 'Giao_trinh_TTNT_C2.pdf', originalFilename: 'Giao_trinh_TTNT_C2.pdf', contentType: 'application/pdf', size: 2457600, fileSize: 2457600, extractedStatus: 'READY', status: 'READY', createdAt: ago(48) },
  { id: U(1502), title: 'Bài giảng Học máy cơ bản', originalName: 'Bai_giang_Hoc_may.pdf', originalFilename: 'Bai_giang_Hoc_may.pdf', contentType: 'application/pdf', size: 1835008, fileSize: 1835008, extractedStatus: 'READY', status: 'READY', createdAt: ago(100) },
  { id: U(1503), title: 'Slide Logic mệnh đề', originalName: 'Logic_menh_de.pptx.pdf', originalFilename: 'Logic_menh_de.pdf', contentType: 'application/pdf', size: 987654, fileSize: 987654, extractedStatus: 'READY', status: 'READY', createdAt: ago(170) },
];
const job = (n, type, status, extra = {}) => ({
  id: U(1600 + n), jobId: U(1600 + n), jobCode: 'AI-' + (2400 + n), type, status, progress: status === 'COMPLETED' ? 100 : status === 'PROCESSING' ? 64 : 0,
  progressPercent: status === 'COMPLETED' ? 100 : status === 'PROCESSING' ? 64 : 0, currentStep: status === 'PROCESSING' ? 'Đang sinh câu hỏi từ tài liệu' : null,
  generatedCount: status === 'COMPLETED' ? 10 : 0, requestedBy: ids.user, creator: people[ids.user], createdAt: ago(n * 6 + 0.05), startedAt: ago(n * 6 + 0.04), completedAt: status === 'COMPLETED' ? ago(n * 6) : null,
  durationSeconds: status === 'COMPLETED' ? 74 + n * 9 : null, possiblyStuck: false,
  context: { subjectId: U(201), subjectName: 'Trí tuệ nhân tạo', documentId: U(1501), documentName: 'Giao_trinh_TTNT_C2.pdf', difficulty: 'EASY, MEDIUM, HARD', questionCount: 10 }, ...extra,
});
const jobs = [job(0, 'QUESTION_GENERATION', 'PROCESSING'), job(1, 'QUESTION_GENERATION', 'COMPLETED'), job(2, 'DIFFICULTY_ANALYSIS', 'COMPLETED'), job(3, 'QUESTION_GENERATION', 'COMPLETED'), job(4, 'TOPIC_CLASSIFICATION', 'FAILED', { errorMessage: 'Nhà cung cấp AI quá tải, đã thử lại 3 lần.' })];
const aiResult = { questions: questions.slice(0, 4).map(q => ({ question: q.content.replace(/<\/?p>/g, ''), content: q.content.replace(/<\/?p>/g, ''), options: q.options.map(o => ({ label: o.label, content: o.content })), correctAnswer: q.options.find(o => o.correct).label, difficulty: q.difficulty, explanation: q.explanation })) };

const notifications = [
  { id: U(1701), type: 'QUESTION_APPROVED', title: 'Câu hỏi đã được phê duyệt', content: 'TS Trần Thu Hà (GV1002) đã phê duyệt câu hỏi “Phép thử Turing…”.', read: false, referenceId: questions[2].id, referenceType: 'QUESTION', createdAt: ago(0.3) },
  { id: U(1702), type: 'QUESTION_ASSIGNMENT_CREATED', title: 'Bạn có công việc biên soạn mới', content: 'Môn TTNT · Trí tuệ nhân tạo: 10 câu (Dễ 4 · Trung bình 4 · Khó 2), hạn 28/12/2026.', read: false, referenceId: U(903), referenceType: 'ASSIGNMENT', createdAt: ago(2) },
  { id: U(1703), type: 'AI_GENERATION_COMPLETED', title: 'AI đã tạo xong 10 câu hỏi', content: 'Tác vụ AI-2401 từ tài liệu “Giao_trinh_TTNT_C2.pdf” đã hoàn tất.', read: true, referenceId: U(1601), referenceType: 'AI_JOB', createdAt: ago(6) },
  { id: U(1704), type: 'QUESTION_REVISION_REQUESTED', title: 'Câu hỏi cần chỉnh sửa', content: 'Phương án nhiễu C chưa hợp lý, vui lòng điều chỉnh.', read: true, referenceId: questions[7].id, referenceType: 'QUESTION', createdAt: ago(26) },
];

const coverageItems = knowledgeItems.map((k, i) => {
  const t = topics.find(x => x.id === k.topicId); const c = chapters.find(x => x.id === t.chapterId);
  const e = Math.min(k.targetEasy, 1 + (i * 3) % 5), m = Math.min(k.targetMedium, (i * 2) % 5), h = Math.min(k.targetHard, i % 3);
  const tot = k.targetEasy + k.targetMedium + k.targetHard, have = e + m + h;
  return { knowledgeItemId: k.id, knowledgeItemCode: k.code, knowledgeItemName: k.name, topicId: t.id, topicName: t.name, chapterName: c.name, approvedQuestionCount: have, easyCount: e, mediumCount: m, hardCount: h, targetEasy: k.targetEasy, targetMedium: k.targetMedium, targetHard: k.targetHard, difficultyTargetPercentage: Math.round(have / tot * 100), coverageStatus: have ? 'COVERED' : 'MISSING', difficultyTargetStatus: have >= tot ? 'MET' : 'PARTIAL', missingDifficultyTargets: [] };
});
const coverage = {
  summary: { totalKnowledgeItems: 8, coveredKnowledgeItems: 7, coveragePercentage: 87.5 }, overall: { totalKnowledgeItems: 8, coveredKnowledgeItems: 7, coveragePercentage: 87.5, approvedQuestionCount: 96 }, formula: 'Số đơn vị kiến thức có ≥1 câu đã duyệt / tổng số đơn vị kiến thức', legacyQuestionsWithoutKnowledgeItem: 2,
  chapters: chapters.filter(c => c.subjectId === U(201)).map(c => ({ chapterId: c.id, chapterCode: c.code, chapterName: c.name, coverage: { approvedQuestionCount: 18 + c.ordinal * 4, coveragePercentage: c.ordinal === 4 ? 50 : 100, coveredKnowledgeItems: c.ordinal === 4 ? 1 : 2, totalKnowledgeItems: 2 }, topics: topics.filter(t => t.chapterId === c.id).map(t => ({ topicId: t.id, topicCode: t.code, topicName: t.name, coverage: { approvedQuestionCount: 9, coveragePercentage: 100, coveredKnowledgeItems: 1, totalKnowledgeItems: 1 }, knowledgeItems: coverageItems.filter(x => x.topicId === t.id) })) })),
  missingKnowledge: coverageItems.filter(x => x.approvedQuestionCount === 0),
};

module.exports = { U, ok, page, ago, ids, faculties, people, subjects, chapters, topics, knowledgeItems, questions, assignments, matrices, matrixRules, exams, documents, jobs, aiResult, notifications, coverage };
