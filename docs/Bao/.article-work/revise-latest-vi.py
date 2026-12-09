from pathlib import Path
import os,re,shutil
import pymupdf as pdf
bao=Path("docs/Bao")
project=bao/"HAU_RAG_18_Revision"
en=(project/"English/main.tex").read_text(encoding="utf-8")
vi=project/"Vietnamese"
(vi/"figures").mkdir(parents=True,exist_ok=True)
for name in ["llncs.cls","LLNCS-LICENSE-README.md"]:
    shutil.copyfile(project/"English"/name,vi/name)
source=pdf.open(bao/"HAU_Exam_RAG___Ban_rut_gon_18_trang_Tieng_Viet.pdf")
figure=pdf.open()
rect=pdf.Rect(135,118,481,360)
figure.new_page(width=rect.width,height=rect.height).show_pdf_page(pdf.Rect(0,0,rect.width,rect.height),source,6,clip=rect)
figure.save(vi/"figures/method-overview.pdf",garbage=4,deflate=True)
norm=lambda s: re.sub(r"\s+","",s).casefold()
starts={norm(b[4].splitlines()[0])[:43] for p in source for b in p.get_text("blocks") if b[4].strip()}
lines=(Path(os.environ["TEMP"])/"hau-paper-vi-original/sample.txt").read_text(encoding="utf-8").splitlines()
bib=en[en.index(r"\begin{thebibliography}"):]
citekeys=re.findall(r"\\bibitem\{([^}]+)\}",bib)
def escape(t):
    t=t.replace("&",r"\&").replace("%",r"\%").replace("_",r"\_").replace("#",r"\#")
    t=re.sub(r"\[(\d+(?:,\s*\d+)*)\]", lambda m:r"\cite{"+",".join(citekeys[int(n)-1] for n in m[1].split(","))+"}",t)
    for a,b in {"HAU Exam":"HAU EXAM","model":"mô hình","provider":"nhà cung cấp","runtime":"khi chạy","retry":"thử lại","metadata":"siêu dữ liệu","prompt":"lời nhắc","heading":"tiêu đề","job":"tác vụ","service":"dịch vụ","test":"kiểm thử","timeout":"quá thời gian chờ","transaction":"giao dịch","snapshot":"bản ghi","tái dựng":"giải lại","khóa đáp án":"đáp án đã chọn","ảnh chụp cấu hình":"bản ghi cấu hình","lô":"nhóm câu","nhiệm vụ biên soạn":"nhiệm vụ soạn câu hỏi","đường cơ sở":"phương pháp đối chứng","giao thức":"quy trình","căn cứ nguồn":"căn cứ từ nguồn","kiểm định":"kiểm tra","kích thước ngữ cảnh thực":"kích thước ngữ cảnh thực tế"}.items():
        t=re.sub(r"\b"+a+r"\b",b,t,flags=re.I)
    t=t.replace("điều kiện hóa mô hình ngôn ngữ bằng học liệu nguồn được chọn", "cung cấp học liệu liên quan làm ngữ cảnh cho mô hình ngôn ngữ")
    t=t.replace("dấu thanh phân biệt nghĩa","dấu tiếng Việt giúp phân biệt nghĩa").replace("bộ truy hồi ngữ nghĩa tốn kém hơn","bộ truy hồi ngữ nghĩa").replace("giảm công biên soạn","giảm công sức biên soạn")
    t=t.replace("Mô hình RAG ban đầu kết hợp bằng chứng phi tham số được truy hồi với tạo sinh tham số", "Mô hình RAG ban đầu kết hợp ngữ cảnh truy hồi từ nguồn bên ngoài với khả năng tạo sinh từ mô hình đã huấn luyện")
    for k in range(1,6): t=re.sub(fr"\bBảng {k}\b",r"Bảng~\\ref{tab:"+["","conditions","worked","protocol","rubric","tests"][k]+"}",t)
    return t.replace("Hình 1",r"Hình~\ref{fig:method}")
def prose(a,b):
    lines_in=[l.strip() for l in lines[a-1:b] if l.strip() and not l.strip().isdigit()]
    out=[]
    for line in lines_in:
        out.append(("\n\n" if out and norm(line)[:43] in starts else " " if out else "")+line)
    return escape("".join(out))+"\n\n"
def table(label,caption,cols,rows):
    return r"""\begin{table}[!htbp]
\caption{"""+caption+r"""}\label{tab:"""+label+r"""}
\centering\small
\begin{tabularx}{\textwidth}{@{}"""+cols+r"""@{}}\toprule
"""+r"\\\midrule".join([" & ".join(rows[0]), ""])+r"\\"[:-2]+"\n"+r"\\".join(" & ".join(row)+"\n" for row in rows[1:]).replace("\n\\\\","\\\\\n")+r"""\\\bottomrule
\end{tabularx}
\end{table}"""+"\n\n"
def tab(label,caption,cols,rows):
    return (r"\begin{table}[!htbp]"+"\n"+r"\caption{"+caption+r"}\label{tab:"+label+"}\n"+r"\centering\small"+"\n"+r"\begin{tabularx}{\textwidth}{@{}"+cols+r"@{}}\toprule"+"\n"+
            " & ".join(rows[0])+r"\\\midrule"+"\n"+"\n".join(" & ".join(row)+r"\\" for row in rows[1:])+"\n"+r"\bottomrule"+"\n"+r"\end{tabularx}"+"\n"+r"\end{table}"+"\n\n")
blocks={
68:(73,"""Bài báo trình bày hai nhóm kết quả. Mười sáu kiểm thử xác định kiểm chứng các hành vi phần mềm. Thử nghiệm thăm dò trên một nhiệm vụ cho thấy cách bảy điều kiện vận hành trên hai phiên bản mô hình cụ thể và cung cấp ví dụ về lỗi phương án nhiễu và cách đặt câu hỏi. Mục 6 và 7 trình bày đề cương cho nghiên cứu đối chứng quy mô lớn có chấm mù. Việc phê duyệt đưa câu hỏi vào ngân hàng vẫn do quản trị viên chuyên môn thực hiện."""),
166:(177,tab("conditions","Điều kiện ngữ cảnh đã triển khai và thay đổi tương ứng.","p{26mm}YY",[
["Điều kiện","Nguồn cung cấp","Can thiệp bổ sung"],["Không ngữ cảnh","Nguồn rỗng","Đối chứng kiến thức sẵn có của mô hình"],
["Toàn văn","Toàn bộ văn bản trích xuất","Đối chứng ngữ cảnh dài"],
["RAG hash-cosine","Các đoạn cố định được xếp hạng","Đối chứng từ vựng hiện có"],
["RAG BM25","Các đoạn cố định được xếp hạng","Trọng số từ và chuẩn hóa độ dài"],
["RAG độ bao phủ","Đoạn được chọn theo khía cạnh","Thưởng độ bao phủ và phạt trùng lặp"],
["RAG bằng chứng","Đoạn theo hash-cosine","Trích dẫn định vị được và giải thích phương án"],
["RAG kiểm tra lại","Cùng nguồn với chế độ bằng chứng","Ba lượt giải lại cho mỗi câu"]])),
185:(197,r"""Bộ chia đoạn dùng cửa sổ trượt trên văn bản đã trích xuất. Với độ dài $L$ và phần chồng lấp $o$, mỗi cửa sổ dịch $L-o$ đơn vị. API hỗ trợ $100\leq L\leq2000$, $0\leq o\leq\min(500,L-1)$ và $1\leq k\leq20$, với mặc định $L=500$, $o=80$, $k=3$. Độ dài được đo bằng đơn vị ngăn cách bởi khoảng trắng. Số ký tự và số token tính phí là hai đại lượng riêng.

Hash-cosine chuyển các đơn vị gồm chữ và số Unicode sang chữ thường, tích lũy theo giá trị băm trong vectơ 256 chiều, chuẩn hóa rồi xếp hạng theo độ tương đồng cosine. Nếu cùng điểm, thứ tự trong tài liệu được giữ nguyên. BM25 dùng cùng các cửa sổ với $k_1=1.2$ và $b=0.75$. Để so sánh hai bộ truy hồi, cách chia đoạn được giữ cố định. Chia theo tiêu đề và mã hóa ngữ nghĩa thuộc các phương án có thể đánh giá riêng."""),
200:(238,r"""Truy hồi theo độ bao phủ nhận tập khía cạnh $F=\{f_1,\ldots,f_m\}$, phân cách bằng dấu chấm phẩy hoặc xuống dòng. Hệ thống giữ tối đa 20 khía cạnh có nội dung. Chẳng hạn, giảng viên có thể yêu cầu câu hỏi về mạng nơ-ron và cây quyết định trong cùng một nhiệm vụ. Đặc trưng từ vựng được tạo từ đơn vị đơn và cặp đơn vị liền kề, sau khi chuyển về chữ thường và chuẩn hóa Unicode NFC. Gọi $N$ là số đoạn, $n_t$ là số đoạn chứa đặc trưng $t$ và $\mathrm{tf}(t,p)$ là tần suất đặc trưng trong đoạn $p$. Trọng số trước chuẩn hóa là
\begin{equation}
 w(t,p)=(1+\ln\mathrm{tf}(t,p))\left[1+\ln\frac{N+1}{n_t+1}\right],\qquad \mathrm{tf}(t,p)>0.
\end{equation}
Vectơ đoạn và vectơ truy vấn dùng cùng thống kê đặc trưng của tài liệu và được chuẩn hóa L2. Gọi $s(p,f)$ là độ tương đồng cosine giữa đoạn $p$ và khía cạnh $f$. Cách biểu diễn này nhận biết cụm từ lặp lại và có thể bỏ sót các cách diễn đạt đồng nghĩa.

Với tập đoạn đã chọn $S$, độ bao phủ của khía cạnh $f$ là $c_f(S)=\max_{p\in S}s(p,f)$, bằng 0 khi $S$ rỗng. Mức bao phủ mà ứng viên $p$ bổ sung, tính trung bình trên $m$ khía cạnh, là
\begin{equation}
 G(p\mid S)=\frac{1}{m}\sum_{f\in F}\max\{0,s(p,f)-c_f(S)\}.
\end{equation}
Gọi $R(p)=\max_f s(p,f)$ là độ liên quan và $D(p,S)=\max_{q\in S}\cos(p,q)$ là mức trùng lặp cao nhất với tập đã chọn, với $D(p,\varnothing)=0$. Hệ thống chấm điểm đoạn theo
\begin{equation}\label{eq:utility}
 U(p\mid S)=0.75G(p\mid S)+0.25R(p)-0.25D(p,S).
\end{equation}
Ở mỗi bước, bộ chọn lấy đoạn chưa dùng có điểm dương cao nhất và có độ liên quan dương. Nếu bằng điểm, đoạn đứng trước trong nguồn được chọn. Bộ chọn dừng khi đã lấy $k$ đoạn hoặc không còn ứng viên thỏa điều kiện. Nếu không có căn cứ từ vựng, hệ thống báo lỗi ngữ cảnh.

Các hệ số là tham số kỹ thuật của phiên bản hiện tại. Để kiểm tra tác dụng của từng thành phần, nghiên cứu tiếp theo cần đối chiếu với BM25, bộ chọn chỉ xét độ liên quan và các phương pháp ưu tiên đa dạng. Hình~\ref{fig:method} minh họa vị trí đặt các can thiệp trong quy trình soạn câu hỏi."""),
247:(266,r"""\begin{figure}[!ht]
\centering
\includegraphics[width=\textwidth]{figures/method-overview.pdf}
\caption{Ba luồng đã triển khai. Luồng độ bao phủ thay đổi cách chọn đoạn. Hai luồng bằng chứng và kiểm tra lại dùng truy hồi hash-cosine.}\label{fig:method}
\end{figure}"""),
273:(280,tab("worked","Ví dụ tính điểm chọn đoạn với hai khía cạnh. Các số trong ví dụ là giả định.","Yrrrr",[
["Ứng viên","$G$","$R$","$D$","$U$"],["Đoạn về mạng nơ-ron, bước đầu","0,40","0,80","0,00","0,50"],
["Đoạn về cây quyết định, bước đầu","0,35","0,70","0,00","0,44"],
["Đoạn lặp sau khi chọn mạng nơ-ron","0,00","0,80","1,00","$-0{,}05$"],
["Đoạn về cây quyết định sau khi chọn mạng","0,35","0,70","0,10","0,41"]])),
315:(323,r"""Gọi $a_E$ là phương án được chọn khi có bằng chứng, $a_0$ là phương án được chọn khi bỏ bằng chứng, $a_\pi$ là phương án được chọn khi đảo thứ tự và $a^*$ là đáp án do mô hình tạo. Với $\pi$ ánh xạ nhãn hiển thị về nội dung gốc, các chỉ báo là
\begin{equation}
 K_E=\mathbf{1}[a_E=a^*],\quad K_0=\mathbf{1}[a_0=a^*],\quad
 S_\pi=\mathbf{1}[a_E\neq\bot\ \land\ a_E=\pi(a_\pi)].
\end{equation}
Ký hiệu $\bot$ biểu thị từ chối trả lời. Bản ghi của mỗi câu gồm ba phản hồi, nhãn đã ánh xạ, chỉ báo khớp với đáp án gốc, chỉ báo ổn định khi đảo và phiên bản của quy trình kiểm tra. Nếu phản hồi sai định dạng, lượt kiểm tra thất bại."""),
353:(355,r"""\begin{quote}\small
Trong cây quyết định, độ lợi thông tin đo mức giảm entropy sau một phép chia. Với cùng tập dữ liệu tại một nút, tiêu chí độ lợi thông tin ưu tiên phép chia có mức giảm entropy lớn hơn.
\end{quote}"""),
447:(458,tab("protocol","Đối chứng và dữ liệu cần ghi trong thực nghiệm theo cặp.","p{27mm}Y",[
["Yếu tố","Yêu cầu"],["Mô hình","Ghi định danh, thiết lập giải mã hỗ trợ và ngày thu thập."],
["Nhiệm vụ","Giữ nguyên nguồn, khía cạnh, số câu, độ khó và phân loại kiến thức."],
["Truy hồi","Dùng cùng cách chia đoạn và ghi độ sâu, kích thước ngữ cảnh thực tế."],
["Ngân sách","Báo cáo riêng so sánh cùng độ sâu và so sánh cùng ngân sách ngữ cảnh."],
["Kiểm tra","Giữ quy tắc kiểm tra đầu ra cố định khi so sánh bộ truy hồi."],
["Lần thử","Giữ lỗi, số lần thử lại, nhóm câu bị loại và thông tin sử dụng API."],
["Xét duyệt","Xáo thứ tự câu, ẩn nhãn điều kiện và lưu các đánh giá độc lập."]])),
473:(479,r"""Tiêu chí chính là tỷ lệ câu hỏi dùng được theo đánh giá chuyên gia. Gọi $J$ là số tác vụ đã thử, $n_j$ là số câu được yêu cầu và $A_j$ là số câu đạt tiêu chí chấp nhận của tác vụ $j$. Khi đó
\begin{equation}
 Y=\frac{\sum_{j=1}^{J} A_j}{\sum_{j=1}^{J} n_j}.
\end{equation}"""),
505:(518,tab("rubric","Tiêu chí gán nhãn cho từng câu hỏi.","p{29mm}Y",[
["Tiêu chí","Câu hỏi gán nhãn"],["Căn cứ đáp án","Học liệu có hỗ trợ đáp án trong các điều kiện nêu ở phần dẫn không?"],
["Đáp án duy nhất","Các lựa chọn còn lại có sai theo cùng một cách hiểu không?"],
["Phương án nhiễu","Các lựa chọn sai có hợp lý và tránh gợi ý vô tình không?"],
["Phù hợp chủ đề","Câu hỏi có đánh giá đúng nội dung và cấu trúc kiến thức được yêu cầu không?"],
["Độ rõ ràng","Cách diễn đạt, thuật ngữ và kiến thức tiên quyết có rõ không?"],
["Sử dụng bằng chứng","Đoạn trích có định vị được, liên quan và đầy đủ không? Ghi riêng từng thuộc tính."]])),
552:(562,tab("tests","Kết quả kiểm thử phần mềm cho luồng nghiên cứu.","p{32mm}cY",[
["Thành phần","Đạt","Hành vi được kiểm tra"],["Chuẩn bị ngữ cảnh","5","Cách ly nguồn, xếp hạng BM25, siêu dữ liệu, kiểm tra tham số và mặc định cũ."],
["Chọn theo độ bao phủ","4","Đa dạng khía cạnh, dừng với đoạn lặp, chuẩn hóa Unicode và từ chối khi thiếu căn cứ."],
["Ràng buộc bằng chứng","5","Định vị trích dẫn, kiểm tra nhãn, phương án phân biệt và giải thích đầy đủ."],
["Giải lại câu hỏi","2","Ẩn đáp án, ánh xạ thứ tự và từ chối phản hồi sai định dạng."],
["Tổng","16","Các hành vi phần mềm đã kiểm tra."]])),
}
pilot=r"""\subsection{Thử nghiệm thăm dò và dữ liệu đối chiếu}
Ngày 30 tháng 11 năm 2026, chúng tôi chạy thử trên Docker cục bộ với một học liệu lịch sử tiếng Việt (\emph{Lịch sử đảng.docx}). Mỗi tác vụ yêu cầu một câu tiếng Việt ở độ khó trung bình. Cả hai mô hình nhận cùng nhiệm vụ về Hội nghị toàn quốc ở Tân Trào và Cách mạng Tháng Tám năm 1945. Truy vấn tách thành hai khía cạnh: hội nghị và Tổng khởi nghĩa tháng Tám năm 1945. Bản xuất ghi mã kiểm tra SHA-256 của học liệu, cấu hình, dấu vết và câu hỏi trả về. Tài liệu được chia thành chín đoạn cho các chế độ truy hồi, với cửa sổ 500 đơn vị cách nhau bằng khoảng trắng, chồng lấp 80 đơn vị và độ sâu tối đa 3.

Trong lượt đầu, GPT-4.1 mini kết nối được nhưng cả bảy tác vụ bị từ chối do đầu ra chưa đạt yêu cầu cấu trúc. Gemini 2.5 Flash không qua bước kiểm tra kết nối nên chưa có tác vụ tạo câu. Sau khi hiệu chỉnh bộ tích hợp, lượt chạy lại dùng \texttt{gpt-4.1-mini} và \texttt{gemini-3.1-flash-lite}. Cả 14 tác vụ hoàn tất, mỗi tác vụ trả về một câu qua bộ kiểm tra kỹ thuật. Phiên bản Gemini thay đổi giữa hai lượt nên sự khác biệt không thể quy riêng cho thay đổi ở bộ tích hợp.

\subsection{Kích thước ngữ cảnh và thời gian chờ}
Bảng~\ref{tab:pilot} trình bày dữ liệu của lượt chạy lại. Chế độ độ bao phủ chọn một đoạn, chỉ số 2, cho cả hai mô hình. Hash-cosine chọn 2, 7 và 6. BM25 chọn 2, 3 và 8. Cả ba cách truy hồi đều chọn cùng một đoạn đầu tiên. Chế độ độ bao phủ cấp 2.483 ký tự, giảm khoảng 65,6\% so với hash-cosine trong nhiệm vụ này, tính cả định dạng ngữ cảnh được ghi trong dấu vết. Lượt chạy chưa có nhãn độc lập cho từng đoạn bằng chứng và chưa thu thập số token tính phí.

__TABLE__

Trung vị thời gian chờ phía máy khách của bảy tác vụ là 21,376 giây với Gemini và 4,669 giây với GPT. Mỗi cặp mô hình và điều kiện chỉ được chạy một lần, theo thứ tự tuần tự. Số đo bao gồm thời gian vào hàng đợi và chu kỳ hỏi trạng thái. Biến động mạng và tải của nhà cung cấp có thể ảnh hưởng tới kết quả. Các thời gian này chỉ mô tả lượt chạy đã thực hiện.

\subsection{Rà soát sơ bộ câu hỏi và kết quả giải lại}
Một người rà soát biết tên mô hình và điều kiện đã đối chiếu bốn câu thuộc chế độ bằng chứng và kiểm tra lại với học liệu. Năm tiêu chí, mỗi tiêu chí từ 0 đến 2 điểm, theo thứ tự là căn cứ từ nguồn, đáp án duy nhất, phương án nhiễu, bám chủ đề và diễn đạt. Hai câu Gemini nhận $(2,2,1,2,2)$ và $(2,1,1,2,2)$, tương ứng 9 và 8 điểm. Hai câu GPT nhận $(2,2,1,2,1)$ và $(2,2,2,2,1)$, tương ứng 8 và 9 điểm. Điểm chỉ phản ánh bốn câu đã rà soát.

Câu Gemini ở chế độ kiểm tra lại chọn quân đội Nhật làm đáp án và đưa chính quyền Trần Trọng Kim vào nhóm phương án nhiễu. Câu dẫn cần nêu rõ đang hỏi đối tượng mà học liệu gọi tên trực tiếp. Hai câu GPT dùng cách hỏi về quyết định “quan trọng nhất”, trong khi có thể hỏi về quyết định được nêu trong tài liệu để tiêu chí lựa chọn rõ ràng hơn. Hai câu thuộc chế độ kiểm tra lại đều khớp đáp án đã tạo khi có và khi bỏ bằng chứng, đồng thời giữ nguyên nội dung phương án sau khi đảo thứ tự. Các lượt giải lại dùng cùng nhà cung cấp với bước tạo câu. Độ ổn định ở hai trường hợp này vẫn đi kèm vấn đề về cách diễn đạt hoặc phương án nhiễu.

\subsection{Hàm ý cho nghiên cứu quy mô lớn}
Dấu vết cho thấy số ký tự được cấp giảm trong nhiệm vụ đã chạy và minh họa vì sao cần đánh giá riêng cấu trúc, độ ổn định của đáp án và chất lượng biên soạn. Nghiên cứu tiếp theo cần giữ cả tác vụ thất bại, kiểm tra bộ truy hồi độ bao phủ có bỏ sót đoạn cần để xác nhận đáp án hay không và đo công sửa câu dẫn hoặc phương án nhiễu. Khi thử lại, hệ thống có thể gọi API thêm lần nữa. Một câu sai cấu trúc có thể làm cả nhóm câu không qua bước kiểm tra. Lượt chạy chưa ghi lượng sử dụng tính phí và hóa đơn, nên chưa có ước tính chi phí bằng tiền.""".replace("__TABLE__",(bao/".article-work/pilot-table-vi.tex").read_text(encoding="utf-8"))
pre = en[:en.index(r"\title")].replace(r"\begin{document}",r"""\begin{document}
\renewcommand{\abstractname}{Tóm tắt}
\renewcommand{\refname}{Tài liệu tham khảo}
\renewcommand{\keywordname}{\textbf{Từ khóa:}}
\renewcommand{\figurename}{Hình}
\renewcommand{\tablename}{Bảng}""")
title=r"""\title{Đánh giá hiệu quả của tạo sinh tăng cường truy hồi trong biên soạn câu hỏi trắc nghiệm từ học liệu tiếng Việt}
\author{Bao Dinh Quoc\inst{1} \and Trung Tran\inst{2}}
\institute{Khoa Công nghệ thông tin, Trường Đại học Kiến trúc Hà Nội, Hà Nội, Việt Nam
\and Khoa Công nghệ thông tin, Trường Đại học Điện lực, Hà Nội, Việt Nam\\
\email{dqbao.dev@gmail.com, trungt@epu.edu.vn}}
\maketitle
\begin{abstract}
Một đoạn học liệu liên quan chưa bảo đảm câu hỏi trắc nghiệm có đáp án duy nhất, đủ căn cứ và phương án nhiễu hợp lý. Nghiên cứu sử dụng HAU EXAM để khảo sát bài toán biên soạn câu hỏi từ học liệu tiếng Việt. Hệ thống tách ba can thiệp: truy hồi theo độ bao phủ khái niệm, kiểm tra trích dẫn và giải thích từng lựa chọn, và ba lượt giải lại để đối chiếu với đáp án đã tạo và kiểm tra độ ổn định khi đảo thứ tự. Mười sáu kiểm thử phần mềm đạt. Trong thử nghiệm cục bộ trên một học liệu lịch sử và một nhiệm vụ, GPT-4.1 mini và Gemini 3.1 Flash-Lite đều trả một câu qua kiểm tra cấu trúc ở cả bảy điều kiện, tổng cộng 14/14 tác vụ. Rà soát sơ bộ bốn câu, khi người chấm biết điều kiện và mô hình, cho điểm từ 8 đến 9 trên 10 và phát hiện lỗi diễn đạt hoặc phương án nhiễu yếu. Kết quả xác nhận khả năng vận hành trên nhiệm vụ đã thử. Cần đánh giá trên nhiều tài liệu với người chấm độc lập và ẩn điều kiện để ước lượng số câu dùng được, công sức xét duyệt và chi phí.
\keywords{Tạo sinh tăng cường truy hồi, học liệu tiếng Việt, câu hỏi trắc nghiệm, độ bao phủ bằng chứng, đánh giá có thể tái lập}
\end{abstract}

"""
conclusion=r"""\section{Kết luận}
HAU EXAM triển khai ba can thiệp có thể đánh giá riêng trong biên soạn câu hỏi trắc nghiệm tiếng Việt: truy hồi theo độ bao phủ khái niệm, ràng buộc bằng chứng từ nguồn và giải lại câu hỏi khi ẩn đáp án đã tạo. Mười sáu kiểm thử xác nhận các hành vi phần mềm đã chọn. Trên một nhiệm vụ lịch sử tiếng Việt, cả 14 tác vụ hoàn tất sau khi hiệu chỉnh bộ tích hợp. Chế độ độ bao phủ cấp một đoạn cho mô hình, trong khi hai phương pháp đối chứng từ vựng cấp ba đoạn. Rà soát bốn câu ghi nhận vấn đề về diễn đạt và phương án nhiễu, kể cả khi đáp án ổn định sau khi đảo thứ tự.

Bước tiếp theo là thực nghiệm theo cặp trên tập học liệu cố định, ghi rõ phiên bản mô hình, tổ chức đánh giá độc lập có ẩn điều kiện và đo lượng sử dụng thực tế. Tỷ lệ câu dùng được trên số câu yêu cầu, thời gian sửa và chi phí trên mỗi câu dùng được là các thước đo cần thiết để đánh giá giá trị của từng can thiệp đối với giảng viên.

"""
blocks[568]=(613,pilot)
blocks[642]=(654,conclusion)
heading_lines={28,74,75,97,111,122,123,138,159,183,184,199,239,287,288,308,330,349,387,388,409,426,459,471,472,492,525,543,544,614}
text=[pre,title]
i=28
while i<655:
    if i in blocks:
        last,content=blocks[i]
        text.extend([content,"\n\n"])
        i=last+1
    elif i in heading_lines:
        number,heading=lines[i-1].split(" ",1)
        heading={"HAU Exam với vai trò hệ thống thực nghiệm":"HAU EXAM và quy trình thực nghiệm",
                 "Ranh giới service và xét duyệt chuyên môn":"Trách nhiệm dịch vụ và xét duyệt chuyên môn",
                 "Luồng tạo sinh và bằng chứng được lưu":"Luồng tạo sinh và dấu vết được lưu",
                 "Tái dựng đáp án khi ẩn thông tin đáp án gốc":"Giải lại câu hỏi khi ẩn đáp án gốc",
                 "Bằng chứng triển khai và diễn giải":"Kết quả kiểm chứng và thử nghiệm thăm dò",
                 "Hạn chế và nguy cơ đối với tính hợp lệ":"Hạn chế của nghiên cứu"}.get(heading,heading)
        command=r"\subsection" if "." in number else r"\section"
        text.append(command+"{"+escape(heading)+"}\n")
        i+=1
    else:
        nxt=min(k for k in set(blocks)|heading_lines|{655} if k>i)
        text.append(prose(i,nxt-1))
        i=nxt
text.append(bib)
(vi/"main.tex").write_text("".join(text),encoding="utf-8")


