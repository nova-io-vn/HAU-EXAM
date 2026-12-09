"""Join precommitted blind reviews with the frozen original answer mapping."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from audit_retained_data import OUT, PAPER, load, write_csv, write_json

FOLDER = OUT / "evaluation" / "blind_round_20261202"


def lines(p):
    return [json.loads(i) for i in p.read_text(encoding="utf-8").splitlines()]


def main():
    frozen = FOLDER / "first_pass.jsonl"
    assert sha256(frozen.read_bytes()).hexdigest() == (FOLDER / "first_pass_sha256.txt").read_text().strip()
    s = {x["blind_id"]: x for x in lines(OUT/"evaluation"/"sealed_production_C_mapping.jsonl")}
    previous = {x["question_id"] for x in lines(OUT/"evaluation"/"question_reviews.jsonl") if x["key_correct"] is not None}
    corpus = {x["id"]: x for x in load(PAPER/"HAU_RAG_Ket_qua_10_Hoc_Lieu.json")["questions"]}
    by_book = Counter()
    jobs = set()
    results=[]
    for label in lines(frozen):
        m=s[label["blind_id"]]
        u=m["question_id"]
        assert u not in previous and u!="S10-016"
        assert m["job_id"] not in jobs
        jobs.add(m["job_id"])
        q=corpus[u]
        by_book[q["sourceId"]]+=1
        admissible=sorted(m["option_map"][letter] for letter in label["verified_answer_set"])
        original=m["original_key"]
        assert original == q["key"]
        correct=original in admissible
        unique=len(admissible)==1
        decision=label["editorial_status"] if correct else "MAJOR_REVISION"
        error=[]
        if not admissible: error.append("NO_EXACT_SUPPORTED_OPTION")
        if len(admissible)>1: error.append("MULTIPLE_DEFENSIBLE_OPTIONS")
        if admissible and not correct: error.append("INCORRECT_KEY")
        if label["stem_sufficiency"]!="SUFFICIENT": error.append("STEM_CLARITY_OR_ASSUMPTIONS")
        results.append(dict(question_id=u,source_id=q["sourceId"],job_id=q["jobId"],blind_id=label["blind_id"],
                            original_key=original,independent_answer_set=admissible,key_correct=correct,
                            unique_supported_option=unique,correct_and_unique=correct and unique,
                            structure_passed=q["structurePassed"],editorial_decision=decision,
                            error_codes=error,evidence_anchor=label["anchor"],rationale=label["rationale"]))
    assert len(results)==20 and sorted(by_book.values())==[2]*10
    (FOLDER/"key_comparison.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in results),encoding="utf-8")
    faults=[r for r in results if not r["correct_and_unique"]]
    summary=dict(reviewed=len(results),correct=sum(r["key_correct"] for r in results),
                 correct_unique=sum(r["correct_and_unique"] for r in results),
                 structural_pass=sum(r["structure_passed"] for r in results),
                 decisions=dict(Counter(r["editorial_decision"] for r in results)),
                 false_or_nonunique=len(faults),
                 v1_missed_false_or_nonunique=sum(r["structure_passed"] for r in faults),
                 v1_rejected_correct_unique=sum(not r["structure_passed"] for r in results if r["correct_and_unique"]),
                 reviewer="AI-assisted; same assistant, source review before original keys revealed")
    write_json("statistics/blind_round_20261202.json",summary)
    print(summary)
    for r in faults: print(r["question_id"],r["original_key"],r["independent_answer_set"],r["evidence_anchor"])


if __name__=="__main__":
    main()

