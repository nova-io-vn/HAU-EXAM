# Exam Service

## 1. Mục đích

Quản lý exam matrix, template, generated exam, version và allocation question. Không phải hệ thống thi online.

## 2. Domain/database

Package `com.examservice`, database `exam_db`, migration V1/V2. Matrix chứa name, faculty, subject, total questions và distribution rules; exam liên kết matrix/template và version.

## 3. API chính

`POST/PUT/GET /api/v1/exam-matrices`, `POST /api/v1/exam-matrices/{id}/validate`, `GET /api/v1/exam-matrices/{id}/capacity`, `POST/GET /api/v1/exam-templates`, `POST /api/v1/exams/generate`, `GET /api/v1/exams`, `GET /api/v1/exams/{id}`, `POST /api/v1/exams/{id}/versions`, and persisted-version PDF/ZIP exports under `/api/v1/exams/{id}/pdf` (`version`, `type=STUDENT_EXAM|ANSWER_KEY`, optional `deanTitle` ≤ 40 and `deanName` ≤ 120 printed under "Trưởng khoa"). Export errors: `EXAM_EXPORT_SOURCE_UNAVAILABLE` (502), `EXAM_EXPORT_INVALID_DATA` (422), `EXAM_EXPORT_FAILED` (500). The PDF uses Times New Roman (Windows) or Liberation/DejaVu Serif (Docker image installs `fonts-liberation`); characters missing from the font fall back to another font or are replaced instead of failing the export. Question and option images (`imageUrl`) are embedded; they are downloaded over HTTPS only from `exam.pdf.image-hosts` (default `res.cloudinary.com`, no redirects, `exam.pdf.image-max-bytes` default 10 MB) and Cloudinary is asked for JPEG/PNG because PDFBox cannot read WebP. Other error codes: `UPSTREAM_SERVICE_UNAVAILABLE` (502), `INVALID_REQUEST`/`VALIDATION_ERROR` (400), `BUSINESS_RULE_VIOLATION` (422); `INVALID_EXAM_MATRIX` is now used only for matrix rule errors.

## 4. Integration/security

Resource server dùng JWKS. Service lấy question qua API contract/config `QUESTION_SERVICE_URL`; không truy cập Question DB. Event producer/consumer không có workflow AI riêng được ghi nhận ngoài controller/config hiện tại.

## 5. Chạy/test

Port `8084`. Exam Service gọi Question/User Service qua Eureka (`@LoadBalanced`), nên URL phải là tên service: dev mặc định `http://question-service` / `http://user-service` (ghi đè bằng `EXAM_QUESTION_SERVICE_URL`, `EXAM_USER_SERVICE_URL`), Docker/K8s dùng `http://question-service:8083`, `http://user-service:8082`. Export/download và live generation cần kiểm thử infrastructure riêng nếu deployment bật.
