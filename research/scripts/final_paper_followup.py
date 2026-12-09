"""Add the verified comparative, editorial and local-inference results to the LNCS manuscript."""

import json
from decimal import Decimal


MODES = {"NO_CONTEXT":"Không ngữ cảnh", "FULL_DOCUMENT":"Toàn văn", "RAG":"Cosine véc-tơ băm",
         "BM25_RAG":"BM25", "COVERAGE_RAG":"Theo khía cạnh", "EVIDENCE_RAG":"Yêu cầu căn cứ"}


def rows_to_latex(rows):
    return "\n".join(" & ".join(map(str,row))+r" \\" for row in rows)


def revise_followup(text, root):
    def measurement(name):
        return json.loads((root/"statistics"/f"{name}.json").read_text(encoding="utf-8"))
    bank=measurement("production_bank_review_430")["ALL"]
    quality=measurement("paired_question_quality_a")
    verifier=measurement("local_verifier_v0_v5")
    accuracy=verifier["variant_matches"]
    metrics=verifier["metrics"]
    formula=measurement("pdf_formula_probe")
    costs=measurement("evidence_gpt_cost_denominators")
    assert bank["reviewed"] == bank["total"] == 430
    bank_old=(f'Sổ kiểm chứng có {bank["reviewed"]} ID đã được đánh giá có hỗ trợ AI và '
              f'{bank["unreconciled"]} ID chờ đánh giá. Mẫu số của A và C theo các lượt sinh đã lưu.')
    assert bank_old in text
    text=text.replace(bank_old, f'Có phiếu chuyên môn hỗ trợ AI cho toàn bộ {bank["total"]} ID. '
        f'Trong {bank["resolved_keys"]} ID có kết luận, {bank["correct"]} có khóa đúng và '
        f'{bank["correct_unique"]} có khóa đúng, duy nhất. Còn {bank["unreconciled"]} ID chưa đủ căn cứ để kết luận về khóa. '
        'Lượt chấm bổ sung xáo phương án và khóa tập lời giải trước khi đối chiếu. Các tỷ lệ mô tả snapshot ' 
        'tổng hợp từ nhiều lượt chấm. Mẫu số của A và C theo các lượt sinh đã lưu.')

    table={x["mode"]:x for x in quality["per_condition"]}
    numeric=["returned","structure_valid","right_unique","ready_content"]
    q_table=rows_to_latex([[title,*[table[mode][key] for key in numeric]] for mode,title in MODES.items()])
    v_table=rows_to_latex([[key, metric["kept"],metric["true_defect_detected"],metric["good_rejected"]]
                           for key,metric in metrics.items()])
    def vietnamese_decimal(s):
        return format(Decimal(s),"f").replace(".","{,}")
    semantically_correct=metrics["V5"]["true_defect_detected"]
    section=r"""
\subsection{Chất lượng chuyên môn theo điều kiện tạo sinh}
Lấy một vị trí ngẫu nhiên trong ba vị trí yêu cầu của mỗi khối nhiệm vụ và mô hình, giữ vị trí đó ở cả sáu điều kiện. Ẩn điều kiện, model và khóa, xáo phương án rồi chốt nhận xét trước khi đối chiếu đáp án. Rubric tách tính đúng và duy nhất, độ rõ của câu dẫn và chất lượng phương án, dựa trên hướng dẫn viết câu hỏi trắc nghiệm và đánh giá khả năng trả lời \cite{haladyna,qgeval}. Có @@RETURNED@@ câu trả về trong 96 vị trí. Vị trí bị thiếu vẫn nằm trong mẫu số yêu cầu. Một câu chưa xác định được đáp án một cách tin cậy.

\begin{table}[!htbp]
\centering\small
\caption{Đánh giá ghép cặp trên 16 vị trí đã yêu cầu mỗi điều kiện.}
\label{tab:paired-quality}
\begin{tabular}{@{}lrrrr@{}}\toprule
Điều kiện & Trả về & Đạt cấu trúc & Đúng, duy nhất & Dùng ngay \\\midrule
@@Q_TABLE@@
\bottomrule\end{tabular}
\end{table}

Truy hồi theo khía cạnh có cùng tỷ lệ khóa đúng và duy nhất với toàn văn, chênh lệch 0 điểm phần trăm và khoảng bootstrap theo tám nhiệm vụ từ $-25$ đến $+25$ điểm. Dùng ngay về nội dung đòi hỏi thêm giả thiết đầy đủ và phương án phù hợp. Theo tiêu chí này, truy hồi theo khía cạnh thấp hơn toàn văn và BM25 trong mẫu (4/16 so với 9/16 của mỗi điều kiện). Phép chấm do AI hỗ trợ, và một vị trí mỗi lượt có thể bỏ qua biến thiên trong lượt.

\subsection{Kiểm chứng tự động trên 48 câu có yêu cầu căn cứ}
Trên cùng 48 câu, chấm mù tham chiếu xác định @@DECIDED@@ câu có kết luận, gồm 9 lỗi khóa hoặc thiếu tính duy nhất. Trình kiểm chứng tự động dùng Qwen2.5-0.5B-Instruct Q4\_K\_M cục bộ. V3 thêm kiểm căn cứ ngữ nghĩa vào V2. V4 yêu cầu trình giải mù chọn cùng khóa ở hai thứ tự phương án khi có nguồn. V5 yêu cầu đồng thời V3 và V4. Chuẩn đối chiếu là khóa đúng và duy nhất, gồm việc xét câu không có phương án đúng hoặc có nhiều phương án đúng.

\begin{table}[!htbp]
\centering\small
\caption{Kết quả V0--V5. Hai cột cuối dùng 47 câu có kết luận.}
\label{tab:local-v}
\begin{tabular}{@{}lrrr@{}}\toprule
Cấu hình & Giữ trên 48 & Lỗi phát hiện/9 & Câu đúng bị loại/38 \\\midrule
@@V_TABLE@@
\bottomrule\end{tabular}
\end{table}

Trình giải khớp nhãn tham chiếu @@NO@@/44 khi không nguồn, @@SOURCE@@/44 khi có nguồn và @@SHUFFLE@@/44 khi có nguồn kèm xáo phương án. Phán quyết đổi ở @@CHANGED@@/44 cặp khi quy về cùng nhãn. V5 phát hiện @@DETECT@@/9 lỗi nhưng loại @@GOOD_REJECT@@/38 câu có khóa đúng và duy nhất. Trên 24 câu GPT có yêu cầu căn cứ, phí sinh ước tính trên một câu khóa đúng, duy nhất là \(@@COST_UNIQUE@@\) USD. Chia phí sinh cho số câu khóa tốt V5 giữ lại, mức này là \(@@COST_RETAINED@@\) USD. Hai mẫu số đo chất lượng khóa; chưa có chi phí trên câu được giảng viên cho phép sử dụng chính thức. Lượt kiểm chứng cục bộ dùng 166 suy luận, không phát sinh phí API. Trung vị độ trễ theo loại phép kiểm từ 1,02 đến 1,73 giây mỗi lượt, có ảnh hưởng của thứ tự và cache prompt.

\paragraph{Ảnh hưởng của trích xuất tới công thức.}
Đối chiếu tám khối công thức với ảnh của tám trang vật lý. PDFBox 3.0.5 giữ dạng đọc trực tiếp ở @@BOX@@/8 khối, PyMuPDF giữ ở @@MUPDF@@/8. Ví dụ, lớp chữ làm phẳng số mũ ở tích phân Gamma và thay dấu tích phân kép bằng ký tự khác ở một khối. Một bản Giải tích II còn có lỗi biến đạo hàm trong định lý Stokes ngay trên ảnh nguồn. Các khối có bố trí hai chiều được chọn có chủ đích. Tỷ lệ đo chỉ áp dụng cho mẫu công thức này.

"""
    replace=dict(RETURNED=quality["returned"],Q_TABLE=q_table,DECIDED=verifier["decided"],V_TABLE=v_table,
                 NO=accuracy["no-source"]["matched"],SOURCE=accuracy["with-source"]["matched"],SHUFFLE=accuracy["permuted"]["matched"],
                 CHANGED=verifier["answer_order_changed"],DETECT=semantically_correct,GOOD_REJECT=metrics["V5"]["good_rejected"],
                 COST_UNIQUE=vietnamese_decimal(costs["usd_per_correct_unique"]),
                 COST_RETAINED=vietnamese_decimal(costs["usd_per_correct_unique_retained_v5"]),
                 BOX=formula["pdfbox_status"]["READABLE"],MUPDF=formula["pymupdf_status"]["READABLE"])
    for key,value in replace.items():
        section=section.replace("@@"+key+"@@",str(value))
    assert "@@" not in section

    local_path=root/"statistics/local_generation_controls.json"
    if local_path.exists():
        local=measurement("local_generation_controls")
        relevant=[x for x in local["groups"] if x["token_cap"]==256]
        if len(relevant)==6 and all(x["requested"]==6 for x in relevant):
            editorial=measurement("local_generation_editorial_quality")
            assert sum(x["requested"] for x in editorial)==36
            count_key=sum(x["correct_unique"] for x in editorial)
            count_ready=sum(x["ready_content"] for x in editorial)
            section+= (r"\paragraph{Pilot sinh lặp với hai mô hình cục bộ.} "
                "Hai nhiệm vụ cache-aside và Bayes được dùng với ba điều kiện gồm không ngữ cảnh, BM25 và theo khía cạnh. "
                "Mỗi mô hình chạy ba seed cho từng tổ hợp, tối đa 256 token ngữ cảnh và 270 token đầu ra. "
                "Cùng một lời nhắc và kiểm tra cấu trúc được dùng cho cả hai mô hình. "
                "Trên 18 lượt mỗi mô hình, Qwen2.5-0.5B đạt "+str(sum(x["valid"] for x in relevant if "0.5b" in x["model"]))+
                " đầu ra hợp lệ, Qwen3-4B đạt "+str(sum(x["valid"] for x in relevant if "4b" in x["model"]))+
                " đầu ra hợp lệ. Cả bảy câu đạt cấu trúc thuộc cache-aside. Sau chấm mù, "
                f"có {count_key} câu có khóa đúng, duy nhất và {count_ready} câu dùng ngay về nội dung. "
                "Trần đầu ra làm dừng 11/18 lượt 4B. Pilot có quy mô nhỏ và dùng mô hình khác thí nghiệm A. "
                "Phí API bằng 0, thời gian tính được ghi riêng.\n\n")
    text=text.replace(r"\section{Thảo luận và kết luận}",section+r"\section{Thảo luận và kết luận}",1)
    text=text.replace("Các đánh giá chuyên môn hiện có mang tính thăm dò.",
        "Chấm mù 96 vị trí cho thấy truy hồi theo khía cạnh và toàn văn đều có 12/16 khóa đúng, duy nhất. "
        "Bộ lọc cục bộ phát hiện 9/9 ca lỗi và loại 31/38 câu có khóa đúng, duy nhất.")
    text=text.replace("Cần chạy V3--V5 bằng bộ kiểm chứng tự động trên một tập rộng hơn để đo hiệu quả và độ trễ.",
        "Thử nghiệm V3--V5 cục bộ đo trên 48 câu và một mô hình kiểm chứng nhỏ. Do giới hạn cỡ mẫu và phụ thuộc vào nhãn chấm, "
        "cần kiểm tra lại với model khác và bộ nhãn độc lập trước khi áp dụng tự động cho ngân hàng sản xuất.")
    text=text.replace("Dấu vết triển khai hiện chưa lưu đủ nguyên văn để áp dụng hai phép kiểm tra trên cho cả 152 câu.",
        "Dấu vết triển khai chưa lưu đủ nguyên văn để áp dụng hai phép kiểm trên cho toàn bộ ngân hàng.")
    text=text.replace("Rà soát chỉ có tính thăm dò. Nghiên cứu tiếp theo", "So sánh ghép cặp chưa cho thấy mức tăng khóa đúng và duy nhất. "
        "Diễn giải khoản tiết kiệm chi phí cần xét cùng tín hiệu thấp hơn về khả năng dùng ngay trong mẫu. Nghiên cứu tiếp theo")
    text=text.replace(r"\end{thebibliography}",r"""\bibitem{haladyna} Haladyna, T.M., Downing, S.M., Rodriguez, M.C.: A Review of Multiple-Choice Item-Writing Guidelines for Classroom Assessment. Applied Measurement in Education 15(3), 309--334 (2002). \url{https://doi.org/10.1207/S15324818AME1503_5}
\end{thebibliography}""",1)
    return text
