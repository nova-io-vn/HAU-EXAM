from pathlib import Path
import pymupdf as pdf
import re
base=Path("docs/Bao/HAU_RAG_18_Revision")
screenshot=pdf.Pixmap("docx/Bao/minh-chung-rag.png")
img=pdf.open("docx/Bao/minh-chung-rag.png").convert_to_pdf()
image_document=pdf.open("pdf",img)
r=image_document[0].rect
crop=pdf.Rect(.028*r.width,.733*r.height,.965*r.width,.976*r.height)
for language in ("English","Vietnamese"):
    vi=language=="Vietnamese"
    folder=base/language
    proof=pdf.open()
    bounds=pdf.Rect(0,0,crop.width,crop.height)
    proof.new_page(width=bounds.width,height=bounds.height).show_pdf_page(bounds,image_document,0,clip=crop)
    proof.save(folder/"figures/observed-audit.pdf",garbage=4,deflate=True)
    tex=folder/"main.tex"
    t=tex.read_text(encoding="utf-8")
    if vi:
        pairs={
          "đáp án đã chọn được tạo":"đáp án do mô hình tạo",
          "Tính trung thành và độ ổn định của đáp án":"Mức bám nguồn và độ ổn định của đáp án",
          "sự trung thành với nguồn":"mức độ bám nguồn",
          "Chẩn đoán kiểm tra được đánh giá so với nhãn chuyên gia độc lập.":"Có thể đánh giá kết quả giải lại bằng cách đối chiếu với nhãn chuyên gia độc lập.",
          "không phải bằng chứng độc lập rằng khóa đúng":"chưa xác nhận độc lập rằng đáp án đúng",
          "bất đồng với khóa":"không khớp với đáp án gốc",
          "phần dẫn, khóa, phương":"phần dẫn, đáp án đúng, phương",
          "Kiểm thử bằng chứng loại trích dẫn bịa":"Kiểm thử bằng chứng loại trích dẫn không có trong nguồn",
          "ẩn khóa":"ẩn đáp án",
          "đường dẫn bằng chứng":"dữ liệu đối chiếu",
          "trong pilot":"trong thử nghiệm thăm dò",
          "Tạo đề theo nhiệm vụ chuyên biệt":"Việc tạo bộ câu hỏi theo nhiệm vụ cụ thể",
          "một lần đảo yếu hơn ổn định qua nhiều hoán vị":"một lần đảo cung cấp ít thông tin hơn so với kiểm tra nhiều hoán vị"
        }
        for a,b in pairs.items(): t=t.replace(a,b)
        t=re.sub(r"([.!?]) ([a-zăâêôơưđ])", lambda m:m[0],t)
        t=re.sub(r"(\.\s+)(lời nhắc|mô hình|nhà cung cấp|tác vụ|dịch vụ)\b",lambda m:m[1]+m[2][0].upper()+m[2][1:],t)
        t=t.replace(r"\subsection{Hàm ý cho nghiên cứu quy mô lớn}",r"""Hình~\ref{fig:observed-audit} là phần trích từ giao diện HAU EXAM của câu GPT được kiểm tra lại. Giao diện hiển thị đoạn nguồn, hai lượt chọn A và kết quả giữ nguyên nội dung sau khi đảo phương án. Đây là dấu vết của tác vụ đã chạy.

\subsection{Hàm ý cho nghiên cứu quy mô lớn}""")
        caption="Dấu vết của câu GPT ở chế độ kiểm tra lại trên HAU EXAM chạy cục bộ. Hình được cắt để hiển thị đoạn trích và kết quả ba lượt giải."
    else:
        t=t.replace("The distractor-evaluation survey by Benedetto et al. documents the diversity of evaluation approaches and their imperfect relationship to exam behavior", "Benedetto et al. review distractor metrics and identify gaps between those metrics and performance in exams")
        t=t.replace("A model-by-condition interaction is retained even if overall averages look similar, because retrieval and output constraints may affect GPT and Gemini differently.", "Test the interaction between model and condition, since overall averages can hide differences in how GPT and Gemini respond to retrieval and output constraints.")
        t=t.replace("Learner-facing distractor effectiveness and empirical item difficulty remain outside the present evidence.", "The pilot does not measure how students respond to distractors or how difficult the questions are in practice.")
        t=t.replace("\\subsection{Implications for the Larger Study}",r"""Figure~\ref{fig:observed-audit} shows the source excerpt, the two responses of A, and the recorded agreement after option rotation for the audited GPT item in the running system.

\subsection{Implications for the Larger Study}""")
        caption="Local HAU EXAM record for the audited GPT item. The cropped screenshot shows the cited passage and the outcomes of the three answer probes."
    marker=("\\subsection{Hàm ý" if vi else "\\subsection{Implications")
    i=t.index(marker)
    t=t[:i]+r"""\begin{figure}[!htbp]
\centering
\includegraphics[width=\textwidth]{figures/observed-audit.pdf}
\caption{"""+caption+r"""}\label{fig:observed-audit}
\end{figure}

"""+t[i:]
    t=t.replace("In: Findings of EACL (2026).", "In: Findings of EACL (2026).")
    tex.write_text(t,encoding="utf-8")

