"""Prepare a per-bank-item review ledger, retaining the provenance of each assessment."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
from audit_retained_data import OUT, load, write_csv, write_json


def read_lines(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def rubric_round(folder, packet_file, key_file):
    if packet_file is None:
        return {}
    annotations = folder / "rubric_review_blind_20261202.psv"
    temporary_packet = load(packet_file)
    key = load(key_file)
    assert sha256(annotations.read_bytes()).hexdigest() == annotations.with_suffix(".sha256").read_text().strip()
    evaluated = [line.split("|") for line in annotations.read_text(encoding="utf-8").splitlines()
                 if line and not line.startswith("#")]
    citations = load(folder / "source_anchor_checks.json")
    reviewed = {}
    for blind, original, judgment in zip(temporary_packet, key, evaluated, strict=True):
        uid, choices, proposal, bloom, distractors, clarity, reason, suggestion = judgment
        assert blind["blind_id"] == original["blind_id"] == uid
        assert choices in {"?", "-"} or set(choices) <= set(blind["options"])
        solved = None if choices == "?" else [] if choices == "-" else list(choices)
        key_options = original["original_key"]
        mark_right = None if solved is None else bool(key_options) and set(key_options) <= set(solved)
        answer_unique = None if solved is None else len(solved) == 1
        reference = citations.get(uid)
        errors = []
        if solved is None:
            errors.append("E19")
        elif not solved:
            errors.append("E03")
        elif len(solved) > 1:
            errors.append("E02")
        if mark_right is False and solved:
            errors.append("E01")
        if int(clarity) == 0:
            errors.append("E12")
        if int(distractors) == 0:
            errors.append("E11")
        if reference and reference["source_support"] == "CONTRADICTS":
            errors.append("SOURCE_CONTRADICTION")
        if uid in {"P084", "P302"}:
            errors.append("E06")
        if uid in {"P123", "P150", "P160", "P228"}:
            errors.append("E10")
        if uid in {"P014", "P027", "P045", "P102", "P190", "P230", "P263"}:
            errors.append("E04")
        if proposal == "ACCEPT" and not (mark_right and answer_unique):
            proposal = "MAJOR_REVISION" if solved is not None else "NEEDS_HUMAN_REVIEW"
        status = proposal
        if proposal == "ACCEPT" and (not reference or reference["source_support"] != "SUPPORTS"):
            status = "NEEDS_HUMAN_REVIEW"
        reviewed[original["bank_id"]] = dict(status=status, editorial_decision=proposal, answer_correct=mark_right,
            answer_unique=answer_unique, correct_and_unique=None if mark_right is None else mark_right and answer_unique,
            review_type="RUBRIC_AI_ASSISTED_BLIND_TWO_STAGE", blind_id=uid, expected=solved, original_key=key_options,
            source_groundedness=reference, source_window=blind["source"], option_analysis=reason, proposed_revision=suggestion,
            error_codes=errors, distractor_score=int(distractors), clarity_score=int(clarity), bloom=bloom,
            difficulty_estimate={"Nhớ":"Dễ", "Hiểu":"Vừa", "Vận dụng":"Vừa", "Phân tích":"Khó"}[bloom],
            repair_time_minutes=None, explanation_quality=None, novelty=None,
            label_order="seed 202612024 (blinded)")
    assert len(reviewed) == 311
    return reviewed


def main():
    p=ArgumentParser()
    p.add_argument("manual_key",type=Path)
    p.add_argument("--rubric-packet",type=Path)
    p.add_argument("--rubric-key",type=Path)
    args=p.parse_args()
    if bool(args.rubric_packet) != bool(args.rubric_key):
        p.error("--rubric-packet and --rubric-key must be supplied together")
    folder=OUT/"evaluation/bank430"
    extended = rubric_round(folder, args.rubric_packet, args.rubric_key)
    frozen=folder/"manual_blind_first_pass.json"
    assert sha256(frozen.read_bytes()).hexdigest()==(folder/"manual_blind_first_pass.sha256").read_text().strip()
    manual={}
    for response,x in zip(load(frozen),load(args.manual_key),strict=True):
        blind=x["blind"]
        assert blind["n"]==response["number"]
        right=x["mapped_key"]
        expected=list(response["solver"])
        valid=bool(expected) and set(expected)==set(right)
        original_valid=valid and len(expected)==1
        verdict=response["verdict"]
        if not original_valid and verdict=="ACCEPT":
            verdict="MAJOR_REVISION"
        manual[blind["id"]]=dict(status=verdict,answer_correct=valid,correct_and_unique=original_valid,
                                  source_groundedness=None,expected=expected,original_key=right,
                                  reason=response["reason"],distractors=response["distractors"],
                                  label_order="seed 202612021 (blinded)")
    assert len(manual)==27
    source=OUT/"data/production_bank_inventory_430.csv"
    rows=list(csv.DictReader(source.open(encoding="utf-8-sig")))
    reviews={}
    for x in read_lines(OUT/"evaluation/question_reviews.jsonl"):
        if x["dataset"]=="C" and x["key_correct"] is not None:
            reviews[x["question_id"]]=dict(status=x["decision"],answer_correct=x["key_correct"],
                correct_and_unique=x["key_correct"] and x["unique_correct"],
                review_type="HISTORICAL_C_REVIEW",source_groundedness=None)
    for path in sorted((OUT/"evaluation").glob("blind_round_*/key_comparison.jsonl")):
        for x in read_lines(path):
            assert x["question_id"] not in reviews
            reviews[x["question_id"]]=dict(status=x["editorial_decision"],answer_correct=x["key_correct"],
                correct_and_unique=x["correct_and_unique"],review_type="BLIND_C_REVIEW",
                source_groundedness=None)
    for x in read_lines(OUT/"evaluation/followup_production_verification.jsonl"):
        assert x["question_id"] not in reviews
        reviews[x["question_id"]]=dict(status=x["decision"],answer_correct=x["key_correct"],
                correct_and_unique=x["key_correct"] and x["unique_correct_within_options"],
                review_type="TARGETED_C_REVIEW",source_groundedness=None)

    pilot={}
    path=folder/"pilot_blind_key_comparison.csv"
    if path.exists():
        with path.open(encoding="utf-8-sig") as stream:
            for x in csv.DictReader(stream):
                pilot.setdefault(x["normalized_content_sha256"],[]).append(
                    dict(status=x["decision"],answer_correct=x["answer_correct"]=="True",
                         correct_and_unique=x["unique_correct"]=="True",
                         review_type="REPEATED_PILOT_BLIND_REVIEW",source_groundedness=None))
    severity={"ACCEPT":0,"MINOR_REVISION":1,"MAJOR_REVISION":2,"REJECT":3,"NEEDS_HUMAN_REVIEW":4}
    verdicts=[]
    for r in rows:
        bank_id=r["bank_id"]
        if bank_id in extended:
            verdict = extended[bank_id]
        elif bank_id in manual:
            verdict={**manual[bank_id],"review_type":"MANUAL_BLIND_CONTENT_WITHOUT_SOURCE_PROVENANCE"}
        else:
            ids=[i for i in r["candidate_c_ids"].split("|") if i in reviews]
            matches=[reviews[i] for i in ids]+pilot.get(r["normalized_content_sha256"],[])
            if matches and len({(x["answer_correct"],x["correct_and_unique"]) for x in matches})==1:
                selected=max(matches,key=lambda x:severity[x["status"]])
                verdict={**selected,"matched_review_ids":ids,"matched_by":"normalized content and answer",
                         "review_count":len(matches)}
            else:
                verdict=dict(status="NEEDS_HUMAN_REVIEW",answer_correct=None,correct_and_unique=None,
                             review_type="DIVERGENT_PRIOR_ASSESSMENTS" if matches else "PENDING")
        verdicts.append(dict(bank_id=bank_id,source=r["source"],bank_status=r["status"],**verdict))
    assert len(verdicts)==430
    with (folder/"question_reviews.jsonl").open("w",encoding="utf-8") as f:
        for r in verdicts: f.write(json.dumps(r,ensure_ascii=False)+"\n")
    report={}
    for scope in ("AI","MANUAL","ALL"):
        records=[r for r in verdicts if scope=="ALL" or r["source"]==scope]
        assessed=[r for r in records if r["review_type"] not in {"PENDING", "DIVERGENT_PRIOR_ASSESSMENTS"}]
        reviewed=[r for r in records if r["answer_correct"] is not None]
        report[scope]=dict(total=len(records), reviewed=len(assessed), resolved_keys=len(reviewed),
                           no_review=len(records)-len(assessed),
                           unreconciled=len(records)-len(reviewed),
                           correct=sum(r["answer_correct"] for r in reviewed),
                           correct_unique=sum(r["correct_and_unique"] for r in reviewed),
                           reviewed_decisions=dict(Counter(r["status"] for r in assessed)),
                           editorial_decisions=dict(Counter(r.get("editorial_decision",r["status"]) for r in assessed)))
    report["distinct_assessed_contents"]=len({row["normalized_content_sha256"] for row,verdict in zip(rows,verdicts,strict=True)
                                               if verdict["review_type"] not in {"PENDING", "DIVERGENT_PRIOR_ASSESSMENTS"}})
    report["distinct_resolved_contents"]=len({row["normalized_content_sha256"] for row,verdict in zip(rows,verdicts,strict=True)
                                               if verdict["answer_correct"] is not None})
    write_json("statistics/production_bank_review_430.json",report)
    fields = tuple("bank_id source bank_status status editorial_decision review_type blind_id expected original_key answer_correct "
                   "answer_unique correct_and_unique error_codes source_window source_groundedness option_analysis proposed_revision "
                   "clarity_score distractor_score bloom difficulty_estimate novelty explanation_quality repair_time_minutes".split())
    def flatten(row):
        return {k: json.dumps(row[k], ensure_ascii=False) if isinstance(row.get(k), (dict, list)) else row.get(k) for k in fields}

    flat=[flatten(row) for row in verdicts]
    write_csv("evaluation/bank430/question_reviews.csv",flat)
    if extended:
        stage = [r for r in verdicts if r["bank_id"] in extended]
        stage.sort(key=lambda r: r["blind_id"])
        write_json("evaluation/bank430/rubric_review_completed_20261202.json", stage)
        write_csv("evaluation/bank430/rubric_review_completed_20261202.csv", [flatten(r) for r in stage])
        write_csv("evaluation/bank430/ambiguous_questions.csv", [flatten(r) for r in stage if r["answer_unique"] is False])
        write_csv("evaluation/bank430/grounding_errors.csv", [flatten(r) for r in stage if "SOURCE_CONTRADICTION" in r["error_codes"]])
        write_csv("evaluation/bank430/rejected_questions.csv", [flatten(r) for r in verdicts if r["status"] == "REJECT"])
        with (folder / "corrected_question_proposals.jsonl").open("w", encoding="utf-8") as stream:
            for row in stage:
                if row["proposed_revision"] not in (None, "—"):
                    stream.write(json.dumps({k: row[k] for k in ("bank_id", "expected", "original_key", "error_codes", "proposed_revision")},
                                            ensure_ascii=False) + "\n")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()

