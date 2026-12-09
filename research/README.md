# Tái lập phân tích HAU EXAM

Chạy từ thư mục gốc repository với Python 3.12. Phần kiểm kê PDF cần PyMuPDF. Phần hình cần Matplotlib. Script tạo biểu giữ nguyên dữ liệu thí nghiệm gốc.

```powershell
python -X utf8 research/scripts/audit_retained_data.py --verify-snapshot
python -X utf8 research/scripts/inventory_documents.py
python -X utf8 research/scripts/analyze_retained_usage.py
python -X utf8 research/scripts/screen_question_rows.py
python -X utf8 research/scripts/figures_and_filter_audit.py
python -X utf8 research/scripts/reconcile_blind_round.py
python -X utf8 research/scripts/analyze_evidence_units.py
python -X utf8 research/scripts/replay_evidence_filters.py
```

Ablation lấy hai tệp ngữ cảnh của lượt chuẩn bị A. Chỉ chuyền tệp này cho người có quyền đọc học liệu. Hai tệp hiện được giữ trong thư mục tạm `hau-rag-15`. Có thể dựng lại ngữ cảnh từ công cụ Java `docx/Bao/PrepareRagContexts.java`, văn bản và danh sách truy vấn gốc nếu còn đủ quyền đọc và đã kiểm tra SHA-256. Tệp OCR của chủ đề công tác đất nằm trong thư mục tạm `hau-rag-production-followup`. CSV kết quả lưu SHA-256 của văn bản trích xuất.

```powershell
python -X utf8 research/scripts/offline_ablation.py <contexts.json> <pdf-contexts.json>
python -X utf8 research/scripts/run_dense_hybrid.py --model <bge-m3-snapshot> <contexts.json> <pdf-contexts.json>
python -X utf8 research/scripts/run_ten_sources_local.py --ocr-text <scan-source-earthworks.txt>
python -X utf8 research/scripts/build_revised_paper.py
python -X utf8 research/scripts/plot_manuscript_figures.py
python -X utf8 research/scripts/export_paper_references.py
tectonic -X compile research/paper/HAU_RAG_LNCS_VI_REVISED.tex
```

Bản thảo tiếng Việt dùng nội dung từ `paper/manuscript_body.tex`. Script biên soạn đối chiếu số câu đối chứng với nhật ký API và bảng token, rồi tính lại phân bố A–D ở `tables/manuscript_answer_positions.csv`. Cột điều kiện tách được từng kết quả trong thiết kế đối chứng. Dữ liệu mười học liệu được thống kê theo mô hình với mẫu số riêng.

LaTeX sử dụng class LNCS và XeTeX với TeX Gyre Termes. Bản biên dịch dùng khối nguồn tham khảo đánh số trong LaTeX, kèm BibTeX cho tái sử dụng biên tập. Một số tài liệu nội bộ không có đủ metadata công bố. Chi tiết nguồn và phạm vi sử dụng được giữ ở tệp kiểm kê.

Mã commit, băm đầu vào và phân tập nằm tại [manifest](data/dataset_manifest.json). Kết quả đọc production được lưu dưới dạng snapshot JSON ít trường. Quy trình tái lập ngoại tuyến không đăng nhập, gọi model hoặc ghi dữ liệu hệ thống.

Tệp mù và tệp khóa phải gửi riêng. Script tạo phiếu cần chạy với một phiên bản mới nếu dữ liệu thay đổi. Không phát hành toàn văn ngữ cảnh và không đưa nội dung có thông tin xác thực vào gói.

Đối chiếu phiên bản 430 ID dùng hai snapshot chỉ đọc của web và tệp các cặp tác vụ có quyền truy cập. Chạy theo thứ tự sau khi có các snapshot và khóa được lưu riêng.

```powershell
python -X utf8 research/scripts/audit_production_bank.py <bank-snapshot> <jobs-outside-c>
python -X utf8 research/scripts/production_bank_review_ledger.py <manual-blind-key>
python -X utf8 research/scripts/prepare_bank430_human_review.py <bank-snapshot> <private-output-dir>
```

Tệp kiểm kê chỉ công bố ID, chữ ký và metadata cần thiết để đối chiếu. Gói giải mù dùng mã phiếu và thứ tự phương án khác bảng ngân hàng. Kiểm soát hai tệp `human_review_blind.json` và `human_review_key_private.json` như tài liệu nội bộ. Chuyển tệp khóa cho người điều phối sau khi nhận phiếu đã điền.

## Tái lập lượt bổ sung

Môi trường thực nghiệm cục bộ là Windows, Python 3.12, llama.cpp b12910 trên CPU Ryzen 7 3750H. Các tệp GGUF là Qwen2.5-0.5B-Instruct Q4_K_M và Qwen3-4B Q4_K_M. Mã băm có trong script tải và mỗi dòng JSONL. Giữ đúng prompt, thứ tự điều kiện, seed, cấu hình context và đầu ra. Không ghi thời gian khởi động server vào độ trễ suy luận. Hai server có lần lượt 5 và 4 luồng, chỉ bind loopback. Nhiều lượt có thể chia sẻ prompt cache, nên độ trễ mang ý nghĩa máy thử nghiệm.

```powershell
python -X utf8 research/scripts/download_local_experiment_assets.py <local-model-dir> runner
python -X utf8 research/scripts/download_local_experiment_assets.py <local-model-dir> base
python -X utf8 research/scripts/download_local_experiment_assets.py <local-model-dir> judge
python -X utf8 research/scripts/prepare_blind_a_evidence.py <private-output-dir>
python -X utf8 research/scripts/prepare_a_paired_quality.py <private-output-dir>
python -X utf8 research/scripts/bank430_source_anchors.py --ocr-dir <private-ocr-dir>
python -X utf8 research/scripts/production_bank_review_ledger.py <manual-blind-key> --rubric-packet <blind-packet> --rubric-key <private-key>
python -X utf8 research/scripts/verify_bank430_rubric_math.py
```

Khởi động llama-server với `--host 127.0.0.1 --reasoning off --no-ui -np 1 -ngl 0`. Dùng `-c 11000 -t 5` cho 0,5B và `-c 4096 -t 4` cho 4B. Với máy thử này, loader Vulkan không khởi động được, nên dùng DLL backend CPU từ gói đã xác minh. Đợi health báo `ok` rồi mới chạy script. Hai tệp context là `contexts.json` và `pdf-contexts.json` theo mô tả ở trên.

```powershell
python -X utf8 research/scripts/run_local_rag_followup.py verify --server <loopback-url> --model <model-alias> --model-sha256 <hash> --output <verify.jsonl> --contexts <contexts.json> <pdf-contexts.json>
python -X utf8 research/scripts/run_local_rag_followup.py generate --server <loopback-url> --model <model-alias> --model-sha256 <hash> --output <generation.jsonl> --contexts <contexts.json> <pdf-contexts.json> --tasks cache math-bayes --modes NO_CONTEXT BM25_RAG COVERAGE_RAG --context-token-cap 256 --output-limit 270
python -X utf8 research/scripts/analyze_local_rag_followup.py --verification <verify.jsonl> --private-key <evidence-48-key> --generation <base-cap.jsonl> <qwen4b-cap.jsonl>
python -X utf8 research/scripts/analyze_a_paired_quality.py <paired-quality-key>
python -X utf8 research/scripts/local_generation_quality.py score <private-output-dir> <base-cap.jsonl> <qwen4b-cap.jsonl>
python -X utf8 research/scripts/plot_completed_review.py
```

Suy luận cục bộ không sử dụng API key. Tệp thử khởi động và lượt tiền kiểm được giữ riêng để không nhập nhằng với 36 lượt của pilot ghép. Bảng và báo cáo có liên kết đến dữ liệu kiểm chứng. Quyền chia sẻ học liệu nguồn và đầu ra chi tiết cần được xác nhận trước khi gửi ra ngoài.
