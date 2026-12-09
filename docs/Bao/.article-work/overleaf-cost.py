from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil
bao=Path("docs/Bao")
root=bao/"HAU_RAG_Overleaf_Cost"
for lang,old in {"LNCS_EN":"HAU_Exam_RAG_Cap_Nhat_EN_Overleaf.zip","LNCS_VI":"HAU_Exam_RAG_Cap_Nhat_VI_Overleaf.zip","CSNT_EN":"HAU_RAG_CSNT_Overleaf.zip"}.items():
    folder=root/lang
    folder.mkdir(parents=True,exist_ok=True)
    with ZipFile(bao/old) as zip:
        for entry in zip.infolist():
            name=entry.filename.replace("\\","/")
            if not name.endswith("/"):
                out=folder/name
                out.parent.mkdir(exist_ok=True,parents=True)
                out.write_bytes(zip.read(entry))
    main=folder/"main.tex"
    body=main.read_text(encoding="utf-8")
    vi=lang=="LNCS_VI"
    refs=r"""\bibitem{openaiprice} OpenAI. GPT-4.1 mini, API model and text-token pricing. \url{https://developers.openai.com/api/docs/models/gpt-4.1-mini}
\bibitem{geminiprice} Google. Gemini API Pricing, Gemini 3.1 Flash-Lite standard tier. \url{https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite}
"""
    if vi:
        note=r"""Theo bảng giá chuẩn cho API văn bản, mỗi triệu token đầu vào không dùng bộ nhớ đệm và đầu ra của GPT-4.1 mini có giá lần lượt là 0,40 và 1,60 USD; với Gemini 3.1 Flash-Lite, tương ứng là 0,25 và 1,50 USD, trong đó đầu ra tính cả token suy luận \cite{openaiprice,geminiprice}. Ví dụ với 1.000 token đầu vào và 500 token đầu ra tính phí, chi phí của một lượt gọi lần lượt là 0,0012 và 0,0010 USD. Đây là phép tính minh họa theo bảng giá, không phải số tiền thực trả của thử nghiệm. Khi đo thực tế, cộng chi phí các lượt tạo câu, giải lại và thử lại, áp dụng đúng mức giá tương ứng với từng loại token và gói sử dụng."""
        marker=r"\section{Thước đo kết quả và phân tích thống kê}"
    else:
        note=r"""Standard text API rates per million uncached input and output tokens are USD~0.40 and 1.60 for GPT-4.1 mini, and USD~0.25 and 1.50 for Gemini 3.1 Flash-Lite, whose output rate includes thinking tokens \cite{openaiprice,geminiprice}. For illustration, a request with 1,000 input and 500 billable output tokens would cost USD~0.0012 and 0.0010, respectively. These are tariff-based examples. The pilot did not retain billed usage. An empirical cost estimate must sum generation, solver and retry charges and account for the applicable usage tier and token categories."""
        marker=r"\section{Outcome Measures and Statistical Analysis}" if lang=="LNCS_EN" else r"\section{Implementation Evidence}"
    assert marker in body
    body=body.replace(marker,note+"\n\n"+marker,1).replace(r"\end{thebibliography}",refs+r"\end{thebibliography}",1)
    if lang=="CSNT_EN":
        body=body.replace(r"\begin{thebibliography}{9}",r"\begin{thebibliography}{99}")
    main.write_text(body,encoding="utf-8")

