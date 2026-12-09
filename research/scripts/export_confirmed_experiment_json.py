"""Export confirmed study data and technical execution logs as a separate JSON bundle."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parents[1]
ARCHIVE = RESEARCH / "Thi_nghiem_JSON"
PACKAGE = RESEARCH / "reproducibility_162"
OUTPUT = RESEARCH / "Thi_nghiem_JSON_Xac_nhan"
sys.path.insert(0, str(PACKAGE / "research/scripts"))

from check_confirmed_162 import WORKBOOK_SHA256, grade_summary, read_evidence  # noqa: E402
from check_final_scientific_audit import grade_workbook, load_workbook  # noqa: E402


RUN_LOGS = ("ket-qua-doi-chung-rag.json", "ket-qua-doi-chung-rag-pdf.json")
TRACE_FIELDS = (
    "contextMode", "retrievalMethod", "chunkSize", "chunkOverlap", "topK",
    "totalChunks", "retrievedChunkCount", "sourceCharacters", "contextCharacters",
    "retrievedChunks", "createdAt",
)
CALL_FIELDS = (
    "provider", "model", "actualModel", "task", "contextMode", "requested",
    "retries", "http", "status", "finishReason", "tokens", "estimatedUsd", "waitMs",
)
GENERATED_FIELDS = ("question", "options", "correctAnswer", "difficulty", "explanation")
HISTORICAL_FIELDS = (
    *CALL_FIELDS, "topicKey", "sourceId", "sourcePages", "course", "chapter", "section",
    "model_sha256", "id", "jobId", "seed", "temperature", "context_token_cap",
    "prompt_hash", "context_hash", "context_chars", "local_context_tokens",
    "requestedItems", "candidateCount", "returned", "retrieval_ids", "mode",
    "elapsed_s", "usage", "provider_cost_usd", "finish_reason", "output_limit",
    "observedWaitMs", "submitHttp", "actualProvider", "errorCode", "terminal",
    "createdAt", "startedAt", "completedAt", "structure_valid",
)
HISTORICAL_SOURCES = {
    "docx/Bao/ket-qua-doi-chung-pdf-20261201.json": ("pilot_pdf", "attempts"),
    "docx/Bao/ket-qua-pilot-rag.json": ("pilot_rag", "attempts"),
    "docx/Bao/ket-qua-truoc-sua-20261130-232328.json": ("pilot_before_fix", "attempts"),
    "docx/Bao/ket-qua-rag-web.json": ("web_pilot", "attempts"),
    "docx/Bao/ket-qua-ai-local-demo-20261201.json": ("local_demo", "cases"),
    "docx/Bao/ket-qua-toan-mon-local-20261201.json": ("local_course", "jobs"),
    "docx/Bao/ket-qua-toan-mon-production-20261201.json": ("production_course", "jobs"),
    "docx/Bao/ket-qua-rag-production-20261201.json": ("production_rag", "trials"),
    "docs/Bao/15 trang/HAU_RAG_Nhat_ky_Production_Hoc_lieu_demo.json": ("production_material_pilot", "jobs"),
    "docs/Bao/15 trang/HAU_RAG_Ket_qua_10_Hoc_Lieu.json": ("production_ten_materials", "jobs"),
    **{
        f"research/experiments/local_20261202/{name}.jsonl": (f"local_{name}", None)
        for name in ("base_cap", "base_generation", "base_verification", "qwen4b_cap", "qwen4b_startup_unready")
    },
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def select(record, names):
    return {name: record[name] for name in names if name in record}


def write(name, data):
    path = OUTPUT / name
    content = (
        "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in data)
        if path.suffix == ".jsonl"
        else json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    )
    path.write_text(content, encoding="utf-8", newline="\n")


def confirmed_data():
    directory = RESEARCH / "Kết quả"
    workbook_path = directory / "Giang_vien_4_Cham_tong_hop.xlsx"
    assert digest(workbook_path) == WORKBOOK_SHA256
    for path in directory.glob("*.xlsx"):
        assert digest(path) == digest(PACKAGE / "research/Kết quả" / path.name)
    workbook = load_workbook(workbook_path, data_only=True)
    issued = load_workbook(PACKAGE / "research/Phiếu/Toan_bo_709_cau_hoi.xlsx", data_only=True)
    mapping = read_json(PACKAGE / "research/evaluation/faculty_review_crosswalk_private.json")
    forms = [grade_workbook(directory / f"Phieu_Giang_vien_{i}.xlsx", issued, mapping) for i in (1, 2, 3)]
    groups = grade_summary(workbook, issued, mapping, forms)
    quotes, facts, _, _ = read_evidence(workbook, forms, mapping)
    return groups, quotes, facts


def export_grade(row):
    return {
        "review_id": row["code"],
        "reference_options": sorted(row["choices"]) if row["resolved"] else None,
        "decision": row["decision"],
        "answer_determined": bool(row["resolved"]),
        "generated_or_stored_key_correct": bool(row["correct"]) if row["resolved"] else None,
        "key_matches_only_correct_option": bool(row["right_unique"]) if row["resolved"] else None,
        "ready_to_use": bool(row["ready_content"]),
    }


def main_experiment(grades):
    by_item = {r["experiment_id"]: r for r in grades.values()}
    calls, items, sessions = [], [], []
    for name in RUN_LOGS:
        relative = Path("docx/Bao") / name
        archive_path = ARCHIVE / relative
        assert digest(archive_path) == digest(PACKAGE / relative)
        source = read_json(archive_path)
        sessions.append({"source_log": relative.as_posix(), "request_count": len(source["attempts"]),
                         **select(source, ("started", "finished"))})
        for index, run in enumerate(source["attempts"], 1):
            call_id = f"{archive_path.stem}:{index}"
            candidates = run.get("candidates", [])
            calls.append({
                "call_id": call_id,
                "source_log": relative.as_posix(),
                "source_row": index,
                **select(run, CALL_FIELDS),
                "returned": len(candidates),
                "structurally_valid": sum(check["valid"] for check in run.get("checks", [])),
                "retrieval_trace": select(run["trace"], TRACE_FIELDS),
            })
            for position, (candidate, check) in enumerate(zip(candidates, run.get("checks", []), strict=True), 1):
                uid = f"A:{call_id}:{position}"
                row = by_item[uid]
                assert check["valid"] == row["structure_valid"]
                assert candidate.get("correctAnswer") == row["original_key"]
                generated = select(candidate, GENERATED_FIELDS)
                if "correctAnswer" in generated:
                    generated["generated_answer_key"] = generated.pop("correctAnswer")
                items.append({
                    "item_id": uid, "call_id": call_id, "position_in_response": position,
                    "task": run["task"], "provider": run["provider"], "condition": run["contextMode"],
                    "generated_item": generated,
                    "technical_checks": select(check, ("valid", "exactQuote", "allRationales")),
                    "faculty_assessment": export_grade(row),
                })
    assert set(by_item) == {row["item_id"] for row in items}
    assert (len(calls), sum(r["requested"] for r in calls), len(items)) == (96, 288, 279)
    assert sum(r["structurally_valid"] for r in calls) == 275
    assert sum(r["faculty_assessment"]["ready_to_use"] for r in items) == 162
    return calls, items, sessions


def export_evidence(quotes, facts):
    quote_rows = [{
        "review_id": code, "context_id": row[1], "quotation_match": row[3],
        "options_supported": row[4], "options_refuted": row[5],
    } for code, row in quotes.items()]
    fact_rows = [{
        "fact_id": code, "topic": row[1], "reference_fact": row[2],
        "faculty_source_status": row[4],
        "status_used_in_table_5": "Một phần" if code == "D22" else row[4],
    } for code, row in facts.items()]
    assert Counter(r["status_used_in_table_5"] for r in fact_rows) == {"Có": 18, "Một phần": 4, "Không tìm thấy": 1}
    return {"quotation_assessments": quote_rows, "reference_facts": fact_rows}


def historical_logs():
    rows, sessions = [], []
    for source, (scope, key) in HISTORICAL_SOURCES.items():
        path = ARCHIVE / source
        if key is None:
            records = [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
            metadata = {}
        else:
            payload = read_json(path)
            records = payload[key]
            metadata = select(payload, ("started", "startedAt", "start", "finished", "finishedAt", "collectedAt", "plannedJobs", "plannedQuestions"))
        sessions.append({"source_log": source, "scope": scope, "record_count": len(records), **metadata})
        for index, record in enumerate(records, 1):
            row = {"source_log": source, "scope": scope, "source_row": index, **select(record, HISTORICAL_FIELDS)}
            if "error" in record:
                row["error_recorded"] = bool(record["error"])
            if isinstance(record.get("candidates"), list):
                row["returned"] = len(record["candidates"])
            if isinstance(record.get("trace"), dict):
                row["retrieval_trace"] = select(record["trace"], TRACE_FIELDS)
            rows.append(row)
    return rows, sessions


def write_manifest(primary_sessions, historical_sessions):
    sources = []
    for path in sorted(ARCHIVE.rglob("*")):
        if path.suffix not in {".json", ".jsonl"}:
            continue
        relative = path.relative_to(ARCHIVE).as_posix()
        if path.name in RUN_LOGS:
            scope = "primary_generation_input"
        elif relative in HISTORICAL_SOURCES:
            scope = "technical_metadata_exported"
        elif relative.endswith("phase07/evidence_units.json"):
            scope = "reference_mapping_used_in_retrieval_replay"
        else:
            scope = "archived_source_not_copied"
        sources.append({"path": relative, "role_in_export": scope, "sha256": digest(path)})
    files = [{"file": p.name, "sha256": digest(p)} for p in sorted(OUTPUT.glob("0[1-7]_*.json*"))]
    write("00_nhat_ky_va_nguon.json", {
        "classification": "internal_research",
        "faculty_summary": "research/Kết quả/Giang_vien_4_Cham_tong_hop.xlsx",
        "faculty_summary_sha256": WORKBOOK_SHA256,
        "controlled_experiment": {"tasks": 8, "conditions": 6, "models": 2, "requests": 96,
                                  "questions_requested": 288, "returned": 279, "structurally_valid": 275,
                                  "faculty_ready_to_use": 162},
        "archive_inventory": sources, "primary_sessions": primary_sessions,
        "historical_sessions": historical_sessions, "artifact_checksums": files,
    })


def main():
    groups, quotes, facts = confirmed_data()
    calls, items, primary_sessions = main_experiment(groups["experiment"])
    rows, sessions = historical_logs()
    stats = json.loads(subprocess.check_output(
        [sys.executable, "-B", "-X", "utf8", str(PACKAGE / "research/scripts/check_confirmed_162.py")],
        cwd=PACKAGE,
    ))
    stats["retrieval"] = stats.pop("retrieval_if_D22_partial")
    stats["screening"]["metrics"] = {
        rule: stats["screening"]["metrics"][code]
        for rule, code in (("keep_all", "V0"), ("structural_validation", "V1"), ("quotation_match_and_rationales", "V2"))
    }
    stats["archived_contexts"] = select(stats["archived_contexts"], ("status", "hashes", "counts"))
    assert stats["totals"]["experiment"]["ready_content"] == 162
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write("01_96_luot_goi_api.jsonl", calls)
    write("02_279_cau_va_danh_gia_giang_vien.jsonl", items)
    write("03_can_cu_va_du_kien_tham_chieu.json", export_evidence(quotes, facts))
    write("04_ket_qua_tong_hop_bai_bao.json", stats)
    write("05_cau_hinh_thi_nghiem.json", read_json(PACKAGE / "generation_config.json"))
    write("06_nhat_ky_ky_thuat_cac_luot_khac.jsonl", rows)
    write("07_430_muc_ngan_hang_giang_vien.jsonl", [export_grade(row) for row in groups["bank"].values()])
    write_manifest(primary_sessions, sessions)
    print(f"Exported {len(calls)} main calls, {len(items)} questions and {len(rows)} historical log records to {OUTPUT}")


if __name__ == "__main__":
    main()
