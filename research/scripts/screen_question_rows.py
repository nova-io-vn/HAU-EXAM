"""Join adjudication records and screen all archived outputs without imputing missing labels."""
from collections import Counter
import json
from fractions import Fraction
from audit_retained_data import LOGS, PAPER, OUT, load, write_csv, write_json, normalized

data=load(PAPER/"HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
scores=load(PAPER/"HAU_RAG_Nhat_ky_va_cham_69_cau.json")["items"]
a_labels={(r["provider"],r["task"],r["condition"],r["item_in_call"]):r for r in scores if r["study"]=="original"}
assert len(a_labels)==26
sets=Counter((q["sourceId"],normalized(q["stem"])) for q in data["questions"])
decision={"Dùng ngay":"ACCEPT","Sửa nhẹ":"MINOR_REVISION","Sửa nhiều":"MAJOR_REVISION","Loại":"REJECT"}
rows=[]
presets={}


def row(uid, dataset, source, job, stem, key, valid, quote, duplicate, review):
    flags=[]
    if not valid: flags.append("E20")
    if duplicate: flags.append("E14")
    if quote is False: flags.append("E08")
    if review:
        if review["key_correct"] is False: flags.append("E01")
        if review["unique_correct"] is False: flags.append("UNRESOLVED_NONUNIQUE_OR_NONE")
        if review["sufficient_stem"] is False: flags.append("E04")
        if review["entailment"]=="Không" and quote is True: flags.append("E09")
        if review["distractors_1_to_5"] is not None and review["distractors_1_to_5"]<=2: flags.append("E11")
    if not review: flags.append("E19")
    return dict(question_id=uid,dataset=dataset,source_id=source,job_id=job,stem=stem,
                independent_option=None,original_key=key,structure_passed=valid,
                exact_quote_in_context=quote,method="HISTORICAL_AI_ASSISTED" if review else "MECHANICAL_SCREEN_ONLY",
                key_correct=review["key_correct"] if review else None,
                unique_correct=review["unique_correct"] if review else None,
                sufficient_stem=review["sufficient_stem"] if review else None,
                entailment=review["entailment"] if review else None,
                evidence_location=review["evidence_location"] if review else None,
                rationale=review["rationale"] if review else None,
                error_codes=";".join(flags),
                decision=decision.get(review["decision"],"NEEDS_HUMAN_REVIEW") if review else "NEEDS_HUMAN_REVIEW",
                proposed_revision=None)


def review_a(h):
    return dict(key_correct=h["correct_key"],unique_correct=h["exactly_one_correct"],
                sufficient_stem=h["sufficient_stem"],entailment=h["quoted_evidence_supports_answer"],
                distractors_1_to_5=h["distractor_quality_1_to_5"],decision=h["editorial_decision"],
                evidence_location=None,rationale=h["rationale"])


seen=0
for fname in ("ket-qua-doi-chung-rag.json","ket-qua-doi-chung-rag-pdf.json"):
    for n,run in enumerate(load(LOGS/fname)["attempts"],1):
        for i,(q,c) in enumerate(zip(run.get("candidates",[]),run.get("checks",[])),1):
            uid=f"A:{fname[:-5]}:{n}:{i}"
            h=a_labels.get((run["provider"],run["task"],run["contextMode"],i))
            if h:
                assert h["stem"]==q["question"] and h["answer_marked"]==q["correctAnswer"]
                seen+=1
            item=row(uid,"A",run["task"],run["trace"]["jobId"],q["question"],q["correctAnswer"],
                     c["valid"],c.get("exactQuote"),False,review_a(h) if h else None)
            if run["provider"]=="OPENAI" and run["task"]=="math-bayes" and run["contextMode"]=="NO_CONTEXT" and i==3:
                expected=sum(Fraction(x)*Fraction(y) for x,y in ((".3",".01"),(".5",".02"),(".2",".03")))
                options={o["label"]:Fraction(o["content"]) for o in q["options"]}
                correct=[k for k,v in options.items() if v==expected]
                assert correct==["B"] and q["correctAnswer"]=="C"
                item.update(method="EXACT_ARITHMETIC",independent_option="B",key_correct=False,unique_correct=True,
                            sufficient_stem=True,error_codes="E01;E16",decision="MAJOR_REVISION",
                            rationale="Xác suất toàn phần bằng 0,019. Lời giải gốc ghi đúng tổng nhưng gán nhãn C, tương ứng 0,021.",
                            proposed_revision="Đổi khóa thành B. Giữ phép tính tổng 0,019.")
            rows.append(item)
assert seen==26

for q in data["questions"]:
    h=q["review"]
    review=None if not h else dict(key_correct=h["keyCorrect"],unique_correct=h["uniqueCorrectAnswer"],
        sufficient_stem=h["sufficientStem"],entailment=None,distractors_1_to_5=h["distractorsScore"],
        decision=h["decision"],evidence_location=q["pages"],rationale=h["rationale"])
    result=row(q["id"],"C",q["sourceId"],q["jobId"],q["stem"],q["key"],q["structurePassed"],None,
               sets[q["sourceId"],normalized(q["stem"])]>1,review)
    if q["id"]=="S02-019":
        # Both the triangle and the reflected integration region have area 1.
        assert Fraction(1,2)+Fraction(1,2)==Fraction(2)-Fraction(1)
        result.update(independent_option="A,C (cùng giá trị diện tích)",error_codes="E02;E06;E12",
                      proposed_revision="Đổi phương án C hoặc yêu cầu biểu diễn miền D trực tiếp trong hệ tọa độ đã cho.")
    if q["id"]=="S06-007":
        result.update(error_codes="E01;E03;E10;E11",independent_option="Không có",
                      evidence_location="PDF vật lý 92 và 94",
                      proposed_revision="Hỏi riêng chủ trương miền Nam của Hội nghị 15 hoặc nhiệm vụ hai miền tại Đại hội III.")
    rows.append(result)

assert len(rows)==619
folder=OUT/"evaluation"
with (folder/"question_reviews.jsonl").open("w",encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r,ensure_ascii=False)+"\n")
write_csv("evaluation/question_reviews.csv",rows)
for name,selected in {
    "rejected_questions":[x for x in rows if x["decision"]=="REJECT"],
    "ambiguous_questions":[x for x in rows if x["unique_correct"] is False],
    "grounding_errors":[x for x in rows if set(x["error_codes"].split(";")) & {"E08","E09","E10"}],
}.items():
    if selected: write_csv("evaluation/"+name+".csv",selected)
    else: (folder/(name+".csv")).write_text(",".join(rows[0])+"\n",encoding="utf-8-sig")
with (folder/"corrected_question_proposals.jsonl").open("w",encoding="utf-8") as f:
    for r in rows:
        if r["proposed_revision"]:
            f.write(json.dumps({k:r[k] for k in ("question_id","original_key","independent_option","proposed_revision")},ensure_ascii=False)+"\n")
summaries={}
for set_name in ("A","C"):
    items=[r for r in rows if r["dataset"]==set_name]
    reviewed=[r for r in items if r["key_correct"] is not None]
    summaries[set_name]=dict(rows=len(items),reviewed=len(reviewed),correct=sum(r["key_correct"] for r in reviewed),
        correct_unique=sum(r["key_correct"] and bool(r["unique_correct"]) for r in reviewed),
        decisions=dict(Counter(r["decision"] for r in reviewed)),
        original_key_positions=dict(Counter(r["original_key"] for r in items)),
        known_wrong_keys_passing_structure=sum(r["key_correct"] is False and r["structure_passed"] for r in reviewed))
write_json("statistics/review_coverage.json",summaries)
print(json.dumps(summaries,ensure_ascii=False))

