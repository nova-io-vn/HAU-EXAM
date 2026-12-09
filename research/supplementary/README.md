# Tài liệu đi kèm bản LNCS

- [Bản thiết kế thực nghiệm](../reports/05_followup_experiment_protocol_vi.md) và [rubric](../evaluation/expert_review_rubric_vi.md).
- [Kết quả từng câu](../evaluation/question_reviews.csv), [đề xuất sửa](../evaluation/corrected_question_proposals.jsonl).
- [Lượt giải mù bổ sung](../evaluation/blind_round_20261202/key_comparison.jsonl), [nhãn dữ kiện](../experiments/phase07/evidence_units.json), [kết quả V0–V2](../tables/phase08_paired_filter_replay.csv).
- [Bảng kết quả đối chứng](../tables/comparison_cost_and_latency.csv), [ablation](../tables/offline_ablation.csv), [10 học liệu](../tables/ten_sources_local_retrieval.csv).
- [Hình vector về truy hồi](../figures/offline_retrieval_context_tradeoff.pdf).
- [Đường dẫn bằng chứng cho các kết luận](../reports/claim_evidence_matrix.csv).
- [Sổ ngân hàng 430 ID](../evaluation/bank430/question_reviews.csv) và [phiếu chấm mù nội bộ](../evaluation/human_review_template.xlsx). Cần giữ phiếu trong phạm vi người được phép đọc câu hỏi và học liệu.
- [Phiếu 311 câu đã điền](../evaluation/HAU_EXAM_Phieu_cham_AI_311_20261202.xlsx), [so sánh chất lượng A](../tables/paired_question_quality_a.csv) và [kiểm chứng cục bộ](../tables/local_verifier_v0_v5.csv).
- [Kiểm tra công thức PDF](../tables/pdf_formula_probe.csv), [hình chất lượng A](../figures/paired_question_quality_a.pdf) và [hình kết quả V0–V5](../figures/local_verifier_retention.pdf).

Prompt cơ sở, các tham số model, retry và kiểm cấu trúc A nằm trong `docx/Bao/do-doi-chung-rag.mjs`. Nhật ký A ghi phiên bản model do nhà cung cấp trả. Thông tin bí mật được nạp lúc chạy qua biến cấu hình của dự án. Bản này lưu đường dẫn, mã băm và kết quả cần kiểm toán. Quyền chia sẻ học liệu gốc đang được xác minh.
