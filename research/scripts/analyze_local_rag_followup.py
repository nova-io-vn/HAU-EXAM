"""Join frozen blind references, local decisions and historical costs without imputation."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean, median, quantiles, stdev
from audit_retained_data import OUT, load, write_csv, write_json
from run_local_rag_followup import load_rows


def ratio(a, b):
    return a / b if b else None


def timing(values):
    if not values:
        return None
    q = quantiles(values, n=4, method="inclusive") if len(values) > 1 else [values[0]] * 3
    return dict(mean=mean(values), median=median(values), sd=stdev(values) if len(values) > 1 else None,
                iqr=q[2]-q[0], minimum=min(values), maximum=max(values))


def verification(input_file, key_file):
    key_records = load(key_file)
    frozen = OUT / "evaluation/bank430/local_verifier_reference_blind.psv"
    assert sha256(frozen.read_bytes()).hexdigest() == frozen.with_suffix(".sha256").read_text().strip()
    references = [a.split("|", 2) for a in frozen.read_text(encoding="utf-8").splitlines()
                  if a.startswith("V")]
    raw = {x["id"]: x for x in load_rows(input_file)}
    assert len(raw) == len(load_rows(input_file))
    rows = []
    for stored, (verdict_id, solved, explanation) in zip(key_records, references, strict=True):
        assert stored["review_id"] == verdict_id
        uid, key, checks = stored["experiment_id"], stored["key"], stored["checks"]
        truth = None if solved == "?" else [] if solved == "-" else sorted(stored["answer_map"][c] for c in solved)
        detector = {}
        for mode in ("no-source", "with-source", "permuted", "entailment"):
            output = raw.get(uid+"/"+mode)
            parsed = (output.get("parsed") or {}) if output else {}
            code = parsed.get("v") if isinstance(parsed, dict) else None
            if mode != "entailment" and code not in {None, "-", "?"}:
                code = "".join(sorted(output["answer_map"][c] for c in code))
            detector[mode] = code
        v1 = bool(checks["valid"])
        v2 = v1 and checks["exactQuote"] and checks["allRationales"]
        v3 = v2 and detector["entailment"] == "Y"
        v4 = v1 and bool(key) and detector["with-source"] == detector["permuted"] == key
        rows.append(dict(uid=uid, review_id=verdict_id, provider=stored["provider"], key=key,
                         reference_options=None if truth is None else "".join(truth), reference_note=explanation,
                         reference_defective=None if truth is None else truth != [key],
                         no_source=detector["no-source"], with_source=detector["with-source"],
                         permuted=detector["permuted"], entailment=detector["entailment"],
                         V0=True, V1=v1, V2=bool(v2), V3=bool(v3), V4=bool(v4), V5=bool(v3 and v4)))
    assert len(rows) == 48
    metrics = {}
    labeled = [x for x in rows if x["reference_defective"] is not None]
    for mode in [f"V{i}" for i in range(6)]:
        tp = sum(not r[mode] and r["reference_defective"] for r in labeled)
        fp = sum(not r[mode] and not r["reference_defective"] for r in labeled)
        fn = sum(r[mode] and r["reference_defective"] for r in labeled)
        tn = len(labeled) - tp - fp - fn
        metrics[mode] = dict(kept=sum(x[mode] for x in rows), rejected=len(rows)-sum(x[mode] for x in rows),
                             true_defect_detected=tp, good_rejected=fp, defect_kept=fn, good_kept=tn,
                             precision=ratio(tp,tp+fp), recall=ratio(tp,tp+fn), f1=ratio(2*tp,2*tp+fp+fn),
                             correct_unique_among_retained_decidable=ratio(tn,tn+fn))
    variant_matches = {}
    variant_fields = {"no-source": "no_source", "with-source": "with_source", "permuted": "permuted"}
    for label, field in variant_fields.items():
        paired = [x for x in labeled if x[field] is not None]
        matches = sum((x[field] if x[field] != "-" else "") == x["reference_options"] for x in paired)
        variant_matches[label] = dict(matched=matches, observed=len(paired))
    paired = [x for x in labeled if x["with_source"] is not None and x["permuted"] is not None]
    task_timings = {}
    for mode in (*variant_fields, "entailment"):
        measured = [v for k,v in raw.items() if k.endswith("/"+mode)]
        task_timings[mode] = dict(attempts=len(measured), outputs=sum(isinstance(x["parsed"],dict) for x in measured),
                                  elapsed_seconds=timing([x["elapsed_s"] for x in measured]),
                                  total_tokens=sum((x.get("usage") or {}).get("total_tokens",0) for x in measured))
    assert all(x["no_source"] is not None and x["with_source"] is not None and x["permuted"] is not None
               for x in rows if x["V1"]), "Incomplete verifier checkpoint"
    assert all(x["entailment"] is not None for x in rows if x["V2"]), "Incomplete entailment checkpoint"
    write_csv("tables/local_verifier_v0_v5.csv",rows)
    manuscript = dict(solver_model=next(iter(raw.values()))["model"], decided=len(labeled), total=len(rows),
                      metrics=metrics, variant_matches=variant_matches, decisions_answer_order_pairs=len(paired),
                      answer_order_changed=sum(r["with_source"] != r["permuted"] for r in paired),
                      provider_cost_usd=0, local_timings=task_timings)
    write_json("statistics/local_verifier_v0_v5.json",manuscript)
    return manuscript


def generation(input_files):
    raw = [x for file in input_files for x in load_rows(file)]
    by_arm = defaultdict(list)
    for row in raw:
        arm = (row["model"],row.get("context_token_cap",0),row["mode"])
        by_arm[arm].append(row)
    posture = []
    for (model,cap,mode), group in sorted(by_arm.items()):
        usage = [r["usage"] for r in group if r["usage"]]
        total = len(group)
        stems = Counter((r["parsed"] or {}).get("stem", "").strip().casefold()
                        for r in group if r["structure_valid"])
        posture.append(dict(model=model, token_cap=cap, mode=mode, requested=total,
            attempts_with_text=sum(bool(r.get("raw")) for r in group),
            parsed=sum(isinstance(r["parsed"],dict) for r in group),
            valid=sum(r["structure_valid"] for r in group), distinct_valid_stems=len(stems),
            truncated=sum(r.get("finish_reason")=="length" for r in group), errors=sum(bool(r.get("error")) for r in group),
            input_tokens=sum(x.get("prompt_tokens",0) for x in usage), output_tokens=sum(x.get("completion_tokens",0) for x in usage),
            median_seconds=median(r["elapsed_s"] for r in group), local_provider_cost_usd=0))
    write_csv("tables/local_generation_controls.csv",posture)
    write_json("statistics/local_generation_controls.json",dict(attempts=len(raw), groups=posture))
    return dict(rows=len(raw), groups=len(posture))


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--generation", type=Path,nargs="*")
    parser.add_argument("--verification", type=Path)
    parser.add_argument("--private-key", type=Path)
    args=parser.parse_args()
    if args.generation:
        print(generation(args.generation))
    if args.verification:
        result=verification(args.verification,args.private_key)
        print({k:result[k] for k in ("total","decided","variant_matches","answer_order_changed","metrics")})
