from pathlib import Path
root=Path("docs/Bao/HAU_RAG_Manuscript_Matched")
old=r""" K_E=\mathbf{1}[a_E=a^*],\quad K_0=\mathbf{1}[a_0=a^*],\quad
 S_\pi=\mathbf{1}[a_E\neq\bot\ \land\ a_E=\pi(a_\pi)]."""
new=r""" \begin{aligned}
 K_E&=\mathbf{1}[a_E=a^*],\quad K_0=\mathbf{1}[a_0=a^*],\\
 S_\pi&=\mathbf{1}[a_E\neq\bot\ \land\ a_E=\pi(a_\pi)].
 \end{aligned}"""
for p in root.glob("*/manuscript.tex"):
    t=p.read_text(encoding="utf-8")
    assert t.count(old)==1
    p.write_text(t.replace(old,new),encoding="utf-8")

