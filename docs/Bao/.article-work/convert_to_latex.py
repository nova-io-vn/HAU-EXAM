from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
import re
import shutil
import json

ROOT = Path('D:/Exam/docs/Bao')
SOURCE = ROOT / 'RAG_MCQ_Coverage_Audit_Research.docx'
OUT = ROOT / 'HAU_RAG_LaTeX'
OUT.mkdir(exist_ok=True)
(OUT / 'figures').mkdir(exist_ok=True)
NS = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
z = zipfile.ZipFile(SOURCE)
body = ET.fromstring(z.read('word/document.xml')).find('w:body', NS)
rels = {r.attrib['Id']:r.attrib['Target'] for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
def text(e):
    return ''.join(t.text or '' for t in e.findall('.//w:t',NS)).strip()
def style(e):
    p=e.find('w:pPr/w:pStyle',NS)
    return p.get('{'+NS['w']+'}val','') if p is not None else ''
def esc(s, citations=True):
    s=s.replace('\u00a0',' ').replace('\u2011','-').replace('\u2013','--').replace('\u2014','---')
    chars={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    tokens=re.split(r'(https?://[^\s]+)',s)
    result=''
    for token in tokens:
        if token.startswith(('http://','https://')):
            token=token.rstrip('.')
            result+=r'\url{'+token+'}'
        else:
            result+=''.join(chars.get(c,c) for c in token)
    if citations:
        result=re.sub(r'\[(\d+)\]',lambda m:r'\cite{ref'+m[1]+'}',result)
    return result

abstract=text(body[5]).removeprefix('Abstract. ').strip()
keywords=text(body[6]).removeprefix('Keywords:').strip()
head=r'''% HAU Exam manuscript converted from the current Word draft.
% Compile main.tex with XeLaTeX in Overleaf (Menu / Settings / Compiler).
% Tables 5 and 6 are SIMULATED examples, not measured results.
\documentclass[runningheads]{llncs}
\usepackage{iftex}
\ifPDFTeX
  \usepackage[T5,T1]{fontenc}
  \usepackage[utf8]{inputenc}
\else
  \usepackage{fontspec}
  \setmainfont{Latin Modern Roman}
\fi
\usepackage[english]{babel}
\usepackage{graphicx,booktabs,tabularx,array,amsmath,amssymb}
\usepackage{microtype}
\usepackage{placeins}
\usepackage{xurl}
\usepackage[hidelinks]{hyperref}
\urlstyle{same}
\setlength{\emergencystretch}{1.5em}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\begin{document}
\title{Evaluating Retrieval-Augmented Generation for Multiple-Choice Question Generation from Vietnamese Educational Materials}
\titlerunning{RAG for Vietnamese Multiple-Choice Question Generation}
\author{Bao Dinh Quoc\inst{1} \and Trung Tran\inst{2}}
\authorrunning{B. Dinh Quoc and T. Tran}
\institute{Faculty of Information Technology, Hanoi Architectural University, Hanoi, Vietnam\\
\email{dqbao.dev@gmail.com}
\and Faculty of Information Technology, Electric Power University, Hanoi, Vietnam\\
\email{trungt@epu.edu.vn}}
\maketitle
\begin{abstract}
'''
parts=[head,esc(abstract),r'\keywords{'+esc(keywords.rstrip('.'))+'}',r'\end{abstract}']
pending_caption=None
refs=[]
figure_count=0
table_count=0
section_count=0
for i,e in enumerate(body):
    if i<7: continue
    s=text(e)
    st=style(e)
    if e.tag.endswith('}tbl'):
        table_count+=1
        rows=[[text(c) for c in row.findall('w:tc',NS)] for row in e.findall('w:tr',NS)]
        n=len(rows[0])
        caption=re.sub(r'^Table\s+\d+\.\s*','',pending_caption or '')
        pending_caption=None
        if n>=6:
            sizes=[1.0]*n
            sizes[1]=1.25
            sizes[-1]=0.85
            if n==7: sizes[2]=0.65
            scale=n/sum(sizes)
            cols=''.join(r'>{\hsize='+f'{v*scale:.3f}'+r'\hsize\linewidth=\hsize}Y' for v in sizes)
        else:
            cols='Y'*n
        tab=[r'\begin{table}[!htbp]',r'\caption{'+esc(caption)+r'}\label{tab:'+str(table_count)+'}',r'\centering',r'\footnotesize',r'\setlength{\tabcolsep}{3pt}',r'\renewcommand{\arraystretch}{1.15}',r'\begin{tabularx}{\textwidth}{@{}'+cols+r'@{}}',r'\toprule']
        for j,row in enumerate(rows):
            vals=[esc(c) for c in row]
            if j==0:
                vals=[c.replace('Grounding',r'Ground\-ing').replace('Difficulty',r'Diffi\-culty').replace('Correctness',r'Correct\-ness') for c in vals]
                vals=[r'\textbf{'+c+'}' for c in vals]
            tab.append(' & '.join(vals)+r' \\')
            if j==0: tab.append(r'\midrule')
        tab.extend([r'\bottomrule',r'\end{tabularx}',r'\end{table}'])
        parts.append('\n'.join(tab)); continue
    if st=='Caption' and s.startswith('Table '):
        pending_caption=s; continue
    blip=e.find('.//a:blip',NS)
    if blip is not None:
        figure_count+=1
        target=rels[blip.get('{'+NS['r']+'}embed')]
        name=f'figure-{figure_count}.png'
        (OUT/'figures'/name).write_bytes(z.read('word/'+target))
        caption=text(body[i+1]) if i+1<len(body) and style(body[i+1])=='Caption' else ''
        caption=re.sub(r'^Fig\.\s*\d+\.\s*','',caption)
        parts.append('\n'.join([r'\begin{figure}[!htbp]',r'\centering',r'\includegraphics[width=\textwidth,height=0.32\textheight,keepaspectratio]{figures/'+name+'}',r'\caption{'+esc(caption)+r'}\label{fig:'+str(figure_count)+'}',r'\end{figure}']))
        continue
    if st=='Caption' or not s: continue
    if st=='Heading1':
        if s=='References': continue
        section_count+=1
        parts.append(r'\FloatBarrier'+'\n'+r'\section{'+esc(re.sub(r'^\d+\s+','',s))+r'}\label{sec:'+str(section_count)+'}')
        continue
    if st=='Heading2':
        parts.append(r'\subsection{'+esc(re.sub(r'^\d+(?:\.\d+)*\s+','',s))+'}')
        continue
    if st=='Reference' or re.match(r'^\[\d+\]',s):
        m=re.match(r'^\[(\d+)\]\s*(.*)',s)
        if m: refs.append(r'\bibitem{ref'+m[1]+'} '+esc(m[2],False))
        continue
    s=s.replace('Sections 9 and 10 discuss interpretation and validity threats, and Section 11 concludes.',
                'Section 9 presents the planned analysis, Sections 10 and 11 discuss interpretation and validity threats, and Section 12 concludes.')
    if s.startswith('the deterministic hash'): s='T'+s[1:]
    parts.append(esc(s))
parts.extend([r'\FloatBarrier',r'\begin{thebibliography}{99}',*refs,r'\end{thebibliography}',r'\end{document}'])
(OUT/'main.tex').write_text('\n\n'.join(parts)+'\n',encoding='utf-8')
shutil.copy(ROOT/'.article-work/llncs-template/llncs/llncs.cls',OUT/'llncs.cls')
shutil.copy(ROOT/'.article-work/llncs-template/llncs/README.md',OUT/'LLNCS-LICENSE-README.md')
(OUT/'README.txt').write_text('HAU Exam research manuscript\n\nOpen main.tex in Overleaf. Choose XeLaTeX as Compiler.\nThe official Springer LNCS class is included without modifications.\nSource: https://ctan.org/pkg/llncs\n\nThe manuscript is converted from RAG_MCQ_Coverage_Audit_Research.docx.\nThe original Word document is unchanged. Section numbering and citations are automatic.\nTables 5 and 6 contain explicitly simulated examples, not empirical results.\nReplace them with audited measurements before scientific submission.\n',encoding='utf-8')
archive=ROOT/'HAU_RAG_LaTeX_Overleaf.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as out:
    for p in OUT.rglob('*'):
        if p.is_file() and p.suffix.lower() in ('.tex','.cls','.md','.txt','.png'): out.write(p,p.relative_to(OUT))
print(json.dumps({'tex':str(OUT/'main.tex'),'zip':str(archive),'figures':figure_count,'tables':table_count,'references':len(refs),'sections':section_count,'paragraphs':len(body)},indent=2))
