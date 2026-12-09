"""Render vector figures for paired question quality and the local verifier."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from audit_retained_data import OUT, load


def main():
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":9, "pdf.fonttype":42})
    out=OUT/"figures"
    out.mkdir(exist_ok=True)
    subset=load(OUT/"statistics/paired_question_quality_a.json")["per_condition"]
    order=("NO_CONTEXT","FULL_DOCUMENT","RAG","BM25_RAG","COVERAGE_RAG","EVIDENCE_RAG")
    labels=("Không\nngữ cảnh","Toàn văn","Cosine\nvéc-tơ băm","BM25","Theo\nkhía cạnh","Yêu cầu\ncăn cứ")
    rows={r["mode"]:r for r in subset}
    fig,ax=plt.subplots(figsize=(5.8,3.1),layout="constrained")
    for j,(key,name,color) in enumerate((("structure_valid","Đạt cấu trúc","#287376"),
        ("right_unique","Đúng, duy nhất","#365d86"),("ready_content","Dùng ngay về nội dung","#cc8647"))):
        bars=ax.bar([i+(j-1)*.24 for i in range(6)],[rows[k][key] for k in order],.22,label=name,color=color)
        ax.bar_label(bars,padding=2,fontsize=7)
    ax.set_xticks(range(6),labels)
    ax.set(ylabel="Số câu trên 16 vị trí", ylim=(0,19),yticks=range(0,17,4))
    ax.grid(axis="y",color="#e1e7eb",linewidth=.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,1.13),ncol=3,fontsize=7)
    fig.savefig(out/"paired_question_quality_a.pdf",bbox_inches="tight")
    plt.close(fig)

    report=load(OUT/"statistics/local_verifier_v0_v5.json")
    metrics=report["metrics"]
    modes=list(metrics)
    fig,ax=plt.subplots(figsize=(5.6,3.1),layout="constrained")
    bottom=[0]*len(modes)
    fields=(("good_kept","Khóa đúng, duy nhất","#287376"),("defect_kept","Lỗi còn giữ","#bd613c"),
            (None,"Chưa có nhãn kết luận","#c0c8ce"))
    for field,label,color in fields:
        values=[metrics[m][field] if field else metrics[m]["kept"]-bottom[i] for i,m in enumerate(modes)]
        ax.bar(modes,values,.62,bottom=bottom,color=color,label=label)
        bottom=[x+y for x,y in zip(bottom,values,strict=True)]
    for i,value in enumerate(bottom):
        ax.text(i,value+.8,str(value),ha="center",fontsize=8)
    ax.set(ylabel="Số câu giữ lại",ylim=(0,52),yticks=range(0,49,12))
    ax.grid(axis="y",color="#e1e7eb",linewidth=.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,1.13),ncol=3,fontsize=7)
    fig.savefig(out/"local_verifier_retention.pdf",bbox_inches="tight")
    plt.close(fig)


if __name__=="__main__":
    main()
