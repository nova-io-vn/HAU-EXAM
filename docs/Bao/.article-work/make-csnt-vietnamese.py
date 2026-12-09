from pathlib import Path
from shutil import copytree
import re
home=Path("docs/Bao")
source=home/"HAU_RAG_Overleaf_Cost/LNCS_VI"
root=home/"HAU_RAG_Manuscript_Matched"
target=root/"CSNT_VI"
target.mkdir(parents=True,exist_ok=True)
copytree(source/"figures",target/"figures",dirs_exist_ok=True)
vi=(source/"main.tex").read_text(encoding="utf-8")
title=re.search(r"\\title\{([^}]+)\}", vi)[1]
body=vi[vi.index(r"\begin{abstract}"):vi.index(r"\end{document}")].rstrip()+"\n"
body=body.replace("Mục 6 và 7",r"Mục~\ref{sec:protocol} và~\ref{sec:outcomes}")
body=body.replace(r"\section{Đánh giá GPT và Gemini có kiểm soát}",r"\section{Đánh giá GPT và Gemini có kiểm soát}\label{sec:protocol}")
body=body.replace(r"\section{Thước đo kết quả và phân tích thống kê}",r"\section{Thước đo kết quả và phân tích thống kê}\label{sec:outcomes}")
old=r""" K_E=\mathbf{1}[a_E=a^*],\quad K_0=\mathbf{1}[a_0=a^*],\quad
 S_\pi=\mathbf{1}[a_E\neq\bot\ \land\ a_E=\pi(a_\pi)]."""
new=r""" \begin{aligned}
 K_E&=\mathbf{1}[a_E=a^*],\quad K_0=\mathbf{1}[a_0=a^*],\\
 S_\pi&=\mathbf{1}[a_E\neq\bot\ \land\ a_E=\pi(a_\pi)].
 \end{aligned}"""
assert body.count(old)==1
body=body.replace(old,new)
# Join two prose fragments separated by a page boundary in the old extraction.
body=body.replace("có thể chỉ hỗ\n\ntrợ","có thể chỉ hỗ trợ")
en=(root/"CSNT_EN/main.tex").read_text(encoding="utf-8")
en=re.sub(r"(\\fontsize\{24\}\{28\}\\selectfont )[^\\]*(\\par\})",
          lambda m:m[1]+title+m[2],en,count=1)
for before,after in [
  ("Faculty of Information Technology","Khoa Công nghệ thông tin"),
  ("Hanoi Architectural University","Trường Đại học Kiến trúc Hà Nội"),
  ("Electric Power University","Trường Đại học Điện lực"),
  ("Hanoi, Vietnam","Hà Nội, Việt Nam"),
  (r"\textit{Abstract}",r"\textit{Tóm tắt}"),
  (r"\textit{Keywords}",r"\textit{Từ khóa}"),
]:
    en=en.replace(before,after)
en=en.replace(r"\begin{document}",r"""\begin{document}
\renewcommand{\refname}{Tài liệu tham khảo}
\renewcommand{\figurename}{Hình}
\renewcommand{\tablename}{Bảng}""")
(target/"main.tex").write_text(en,encoding="utf-8")
(target/"manuscript.tex").write_text(body,encoding="utf-8")
(target/"README.md").write_text(
    "Mẫu CSNT hai cột, bản tiếng Việt. Chọn XeLaTeX để biên dịch main.tex. "
    "Nội dung nằm trong manuscript.tex, còn bố cục nằm trong main.tex.\n",
    encoding="utf-8")

