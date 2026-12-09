"""Audit retained HAU EXAM research records without network requests or database writes."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research"
PAPER = ROOT / "docs/Bao/15 trang"
LOGS = ROOT / "docx/Bao"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def signature(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def normalized(text):
    return " ".join(re.sub(r"[^\w\s]", " ", unicodedata.normalize("NFC", text).casefold()).split())


def write_json(relative, data):
    path = OUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(relative, rows):
    path = OUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def repo_commit():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--verify-snapshot", action="store_true")
    opts = args.parse_args()
    benchmark_paths = [LOGS / name for name in ("ket-qua-doi-chung-rag.json", "ket-qua-doi-chung-rag-pdf.json")]
    legacy_path = LOGS / "ket-qua-toan-mon-production-20261201.json"
    corpus_path = PAPER / "HAU_RAG_Ket_qua_10_Hoc_Lieu.json"
    reviewed_path = PAPER / "HAU_RAG_Nhat_ky_va_cham_69_cau.json"
    evidence_path = PAPER / "HAU_RAG_Mau_Du_Lieu_Doi_Chieu.json"
    paper_path = PAPER / "HAU_RAG_LNCS_VI_Phan_Tich_AI_Bo_Sung_Minh_Chung.pdf"
    inputs = [*benchmark_paths, legacy_path, corpus_path, reviewed_path, evidence_path, paper_path, paper_path.with_suffix(".zip")]
    raw = [{"path": p.relative_to(ROOT).as_posix(), "sha256": digest(p)} for p in inputs]
    version = "historical-v1-" + signature(raw)[:12]
    snap = OUT / "data" / "dataset_manifest.json"
    if snap.exists():
        old = load(snap)
        if old["version"] != version:
            raise SystemExit("Inputs changed. Preserve the previous manifest before choosing a new dataset version.")
    if opts.verify_snapshot and not snap.exists():
        raise SystemExit("No saved manifest to verify.")
    attempts = [(p, index, row) for p in benchmark_paths
                for index, row in enumerate(load(p)["attempts"], 1)]
    evidence = load(evidence_path)["comparisonRuns"]
    assert [{k: v for k, v in row.items() if k not in ("sourceLog", "logRow")}
            for row in evidence] == [row for _, _, row in attempts]
    corpus = load(corpus_path)
    legacy_jobs = load(legacy_path)["jobs"]
    by_job = defaultdict(list)
    for item in corpus["questions"]:
        by_job[item["jobId"]].append(item)
    legacy_ids = {job["jobId"] for job in legacy_jobs if job.get("jobId")}
    for job in legacy_jobs:
        output = job.get("output") or []
        assert isinstance(output, list)
        pool = sorted(by_job[job.get("jobId")], key=lambda item: item["index"])
        assert [(row["question"], row["correctAnswer"]) for row in output] == [
            (item["stem"], item["key"]) for item in pool]
    assert len({(r["provider"],r["task"],r["contextMode"]) for _,_,r in attempts}) == len(attempts)
    assert len({x["id"] for x in corpus["questions"]}) == len(corpus["questions"])
    assert all(len(by_job[j["jobId"]]) == j["returned"] for j in corpus["jobs"])
    reviewed = load(reviewed_path)["items"]
    a_reviewed = {normalized(item["stem"]) for item in reviewed if item["study"] == "original"}
    rows = []
    for path, log_row, run in attempts:
        candidates = run.get("candidates", [])
        checks = run.get("checks", [])
        assert len(candidates) == len(checks)
        for n, (q, check) in enumerate(zip(candidates, checks), 1):
            stem = normalized(q["question"])
            rows.append(dict(question_id=f"A:{path.stem}:{log_row}:{n}", sets="A",
                             source_id=run["task"], model=run.get("actualModel"), condition=run["contextMode"],
                             job_id=run.get("trace", {}).get("jobId"), output_ordinal=n,
                             db_question_id=None, stem_sha256=signature(stem),
                             raw_question_sha256=signature(q), structure_passed=check["valid"],
                             previous_assisted_review_stem_match=stem in a_reviewed))
    for q in corpus["questions"]:
        rows.append(dict(question_id=q["id"],sets="B;C" if q["jobId"] in legacy_ids else "C",
                         source_id=q["sourceId"], model=q["model"], condition=q["condition"],
                         job_id=q["jobId"], output_ordinal=q["index"], db_question_id=None,
                         stem_sha256=signature(normalized(q["stem"])), raw_question_sha256=signature(q),
                         structure_passed=q["structurePassed"], previous_assisted_review_stem_match=bool(q["review"])))
    docs = []
    for source in corpus["sources"]:
        path = ROOT / "demo" / source["filename"]
        local_hash = digest(path)
        assert local_hash == source["sha256"].lower(), source["id"]
        docs.append(dict(document_id=source["id"], file=path.relative_to(ROOT).as_posix(),
                         title=source["short"], sha256=local_hash, bytes=path.stat().st_size,
                         language="vi", format=path.suffix.lower().lstrip("."), requested=source["requested"],
                         returned=source["returned"], structure_passed=source["formatPassed"],
                         sharing_status="UNVERIFIED"))
    a, c = rows[:sum(len(r.get("candidates", [])) for _,_,r in attempts)], [r for r in rows if "C" in r["sets"]]
    b = [r for r in c if r["sets"] == "B;C"]
    duplicate_c = Counter((r["source_id"], r["stem_sha256"]) for r in c)
    a_stems = {r["stem_sha256"] for r in a}
    stats = dict(
        A=dict(calls=len(attempts), requested=sum(r["requested"] for _,_,r in attempts), returned=len(a),
               structure_passed=sum(r["structure_passed"] for r in a),
               exact_stem_matches_to_historical_ratings=sum(r["previous_assisted_review_stem_match"] for r in a)),
        B=dict(jobs=len(legacy_jobs), requested=sum(j["requested"] for j in legacy_jobs), returned=len(b)),
        C=dict(jobs=len(corpus["jobs"]), requested=sum(j["requested"] for j in corpus["jobs"]),
               returned=len(c), structure_passed=sum(r["structure_passed"] for r in c),
               reviewed=sum(r["previous_assisted_review_stem_match"] for r in c),
               duplicate_stem_rows_within_source=sum(n for n in duplicate_c.values() if n > 1),
               duplicate_stem_groups_within_source=sum(n > 1 for n in duplicate_c.values())),
        D=dict(status="UNVERIFIED", confirmed_rows=None),
        cross_a_to_c_exact_stem_rows=sum(r["stem_sha256"] in a_stems for r in c),
        current_database_count=None, documents=len(docs))
    manifest = dict(version=version, source_commit=repo_commit(), inputs=raw,
                    scope="Historical snapshots. Database identities remain unverified.",
                    stats=stats, sources=docs)
    if snap.exists():
        assert old["stats"] == stats
    if not opts.verify_snapshot:
        write_json("data/dataset_manifest.json", manifest)
        if not (OUT / "data/dataset_version_history.json").exists():
            write_json("data/dataset_version_history.json", [{"version": version, "basis": "Retained local records", "new_question_dataset": "UNVERIFIED"}])
        write_csv("data/question_inventory.csv", rows)
        if not (OUT / "data/document_inventory.csv").exists():
            write_csv("data/document_inventory.csv", docs)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

