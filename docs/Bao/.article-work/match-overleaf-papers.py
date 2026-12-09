from pathlib import Path
from shutil import copyfile, copytree
import re
root=Path('docs/Bao')
old=root/'HAU_RAG_Overleaf_Cost'
new=root/'HAU_RAG_Manuscript_Matched'
canonical=(old/'LNCS_EN/main.tex').read_text(encoding='utf-8')
header,body=canonical.split(r'\begin{abstract}',1)
body=r'\begin{abstract}'+body
body=body.removesuffix('\n').removesuffix(r'\end{document}').rstrip()+'\n'
body=body.replace('Sections 6 and 7',r'Sections~\ref{sec:protocol} and~\ref{sec:outcomes}')
body=body.replace(r'\section{Controlled GPT and Gemini Evaluation}',r'\section{Controlled GPT and Gemini Evaluation}\label{sec:protocol}')
body=body.replace(r'\section{Outcome Measures and Statistical Analysis}',r'\section{Outcome Measures and Statistical Analysis}\label{sec:outcomes}')
for lang in ('LNCS_EN','CSNT_EN'):
    dst=new/lang
    dst.mkdir(parents=True,exist_ok=True)
    copytree(old/'LNCS_EN/figures',dst/'figures',dirs_exist_ok=True)
    (dst/'manuscript.tex').write_text(body,encoding='utf-8')
    if lang=='LNCS_EN':
        for name in ['llncs.cls','LLNCS-LICENSE-README.md']:
            copyfile(old/lang/name,dst/name)
        start=header
    else:
        source=(old/lang/'main.tex').read_text(encoding='utf-8')
        start=source.split(r'\noindent{\fontsize{9}',1)[0]
        title=re.search(r'\\title\{([^}]+)\}',header)[1]
        start=re.sub(r'(\\fontsize\{24\}\{28\}\\selectfont )[^\\]*(\\par\})',lambda m:m[1]+title+m[2],start,count=1)
        start=start.replace(r'\usepackage{amsmath,booktabs,array,balance}',r'''\usepackage[english]{babel}
\usepackage{amsmath,amssymb,graphicx,booktabs,tabularx,array}
\usepackage{microtype,xurl}
\usepackage{ragged2e}
\usepackage{dblfloatfix}''')
        add=r'''
% Disable word division without enlarging interword spacing in narrow columns.
\hyphenpenalty=10000
\exhyphenpenalty=10000
\setlength{\RaggedRightParindent}{1em}
\setlength{\RaggedRightRightskip}{0pt plus 2em}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\renewcommand{\arraystretch}{1.08}
\urlstyle{same}
\renewenvironment{abstract}
  {\par\noindent\begingroup\fontsize{9}{10.8}\selectfont\bfseries\setlength{\parindent}{0pt}\textit{Abstract}\enspace\ignorespaces}
  {\par\endgroup}
\newcommand{\keywords}[1]{\par\vspace{5pt}\noindent\textit{Keywords}\enspace #1}
% Full-width floats keep tables and the original figures legible.
\RenewDocumentEnvironment{table}{O{tbp}}{\csname table*\endcsname[#1]}{\csname endtable*\endcsname}
\RenewDocumentEnvironment{figure}{O{tbp}}
  {\csname figure*\endcsname[#1]\setlength{\textwidth}{5in}}
  {\csname endfigure*\endcsname}
'''
        start=start.replace(r'\begin{document}',add+'\n'+r'\begin{document}')
        start+=r'\RaggedRight'+'\n'
    (dst/'main.tex').write_text(start.rstrip()+'\n\n'+r'\input{manuscript}'+'\n'+r'\end{document}'+'\n', encoding='utf-8')
    (dst/'README.md').write_text(
        '# HAU EXAM RAG\n\nCompile main.tex with XeLaTeX. The editable manuscript is in manuscript.tex. '
        'The LNCS and CSNT editions use the same manuscript and figure files.\n',encoding='utf-8')
assert (new/'CSNT_EN/manuscript.tex').read_bytes()==(new/'LNCS_EN/manuscript.tex').read_bytes()

