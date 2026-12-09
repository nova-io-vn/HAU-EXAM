from collections import Counter
import csv
from decimal import Decimal
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"
PAPER = RESEARCH / "paper"
ARCHIVE = ROOT / "docs/Bao/15 trang"
MODES = {
    "NO_CONTEXT": "Không ngữ cảnh",
    "FULL_DOCUMENT": "Toàn văn",
    "RAG": "Cosine trên véc-tơ băm",
    "BM25_RAG": "BM25",
    "COVERAGE_RAG": "Theo khía cạnh",
    "EVIDENCE_RAG": "Yêu cầu căn cứ",
}
PROVIDERS = {"OPENAI": "GPT-4.1 mini", "GEMINI": "Gemini 3.1 Flash-Lite"}
MODELS = {"gpt-4.1-mini": PROVIDERS["OPENAI"], "gemini-3.1-flash-lite": PROVIDERS["GEMINI"]}
COMPARISON_SAMPLE = "Thí nghiệm so sánh"
APPLICATION_SAMPLE = "Sinh câu trên HAU EXAM"
VERIFICATION_LABELS = {
    "V0": "Giữ tất cả",
    "V1": "Kiểm tra cấu trúc",
    "V2": "Đối chiếu trích dẫn",
}
POSITIONS = "ABCD"
POSITIONS_SET = set(POSITIONS)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def statistics(name):
    return read_json(RESEARCH / f"statistics/{name}.json")


def number(value, precision=0):
    return f"{value:,.{precision}f}".replace(",", r"\,").replace(".", ",")


def percent(numerator, denominator):
    return number(Decimal(100) * numerator / denominator, 1) + r"\%"


def table(rows, last_is_total=False):
    lines = [" & ".join(str(cell) for cell in row) + r"\\" for row in rows]
    if last_is_total:
        lines.insert(-1, r"\midrule")
    return "\n".join(lines)


def answer_counts(questions, field):
    counts = Counter(question.get(field) for question in questions)
    return [len(questions), *(counts[label] for label in POSITIONS),
            sum(count for key, count in counts.items() if key not in POSITIONS_SET)]


def paired_input_totals(calls):
    pair_modes = ("FULL_DOCUMENT", "COVERAGE_RAG")
    valid_calls = {
        (c["provider"], c["task"], c["contextMode"]): c["tokens"]["input"]
        for c in calls if c["contextMode"] in pair_modes and c.get("candidates")
        and (c.get("tokens") or {}).get("input")
    }
    shared_tasks = sorted({
        task for _, task, _ in valid_calls
        if all((provider, task, mode) in valid_calls for provider in PROVIDERS for mode in pair_modes)
    })
    return len(shared_tasks), {
        provider: [sum(valid_calls[provider, task, mode] for task in shared_tasks) for mode in pair_modes]
        for provider in PROVIDERS
    }


def main():
    source_files = ("ket-qua-doi-chung-rag", "ket-qua-doi-chung-rag-pdf")
    calls = [
        call for name in source_files
        for call in read_json(ROOT / f"docx/Bao/{name}.json")["attempts"]
    ]
    corpus = read_json(ARCHIVE / "HAU_RAG_Ket_qua_10_Hoc_Lieu.json")
    with (RESEARCH / "tables/comparison_cost_and_latency.csv").open(encoding="utf-8-sig") as source:
        usage = {(row["provider"], row["condition"]): row for row in csv.DictReader(source)}
    faculty = statistics("returned_review_709")
    bank = faculty["bank"]
    effects = statistics("paired_usage_effects")
    budgets = faculty["retrieval"]["fixed"]
    coverage = faculty["retrieval"]["natural"]
    chunks = statistics("ten_sources_local_retrieval")
    verifier = faculty["verification"]
    keyed_cost = verifier["gpt_cost"]

    yield_rows, cost_rows, key_rows, audit_rows = [], [], [], []
    provider_totals = {provider: Counter() for provider in PROVIDERS}
    for mode, label in MODES.items():
        result = []
        for provider, name in PROVIDERS.items():
            group = [c for c in calls if c["provider"] == provider and c["contextMode"] == mode]
            questions = [q for call in group for q in call.get("candidates", [])]
            returned = len(questions)
            passed = sum(check["valid"] for call in group for check in call.get("checks", []))
            row = usage[provider, mode]
            assert (len(group), sum(c["requested"] for c in group), returned, passed) == (
                int(row["calls"]), int(row["requested"]), int(row["returned"]),
                int(row["structurally_valid"]),
            )
            reported = [call["tokens"] for call in group if call.get("tokens") is not None]
            assert len(reported) == int(row["usage_available"])
            for field in ("input", "output"):
                assert sum(tokens[field] for tokens in reported) == int(row[f"{field}_tokens"])
            provider_totals[provider].update(returned=returned, valid=passed)
            result.extend((returned, passed))
            audit_rows.append((COMPARISON_SAMPLE, name, label, *answer_counts(questions, "correctAnswer")))
        yield_rows.append((label, *result, result[0] + result[2], result[1] + result[3]))
        gpt, gemini = (usage[provider, mode] for provider in PROVIDERS)
        cost_rows.append((label, *(number(int(r[k])) for r in (gpt, gemini)
                                   for k in ("input_tokens", "output_tokens")),
                          number(Decimal(gpt["estimated_usd"]), 6)))
    result_totals = [v for counts in provider_totals.values() for v in (counts["returned"], counts["valid"])]
    a_return = sum(counts["returned"] for counts in provider_totals.values())
    a_valid = sum(counts["valid"] for counts in provider_totals.values())
    yield_rows.append(("Tổng", *result_totals, a_return, a_valid))

    cost = sum(Decimal(row["estimated_usd"]) for row in usage.values() if row["estimated_usd"])
    assert cost == Decimal(effects["total_gpt_estimated_usd"])
    tokens = {provider: [sum(int(usage[provider, mode][k]) for mode in MODES)
                         for k in ("input_tokens", "output_tokens")]
              for provider in PROVIDERS}
    usage_calls = {provider: sum(int(usage[provider, mode]["usage_available"]) for mode in MODES)
                   for provider in PROVIDERS}
    cost_rows.append(("Tổng", *(number(v) for pair in tokens.values() for v in pair), number(cost, 6)))

    control_keys, corpus_keys, corpus_rows = {}, {}, []
    for provider, name in PROVIDERS.items():
        questions = [q for call in calls if call["provider"] == provider for q in call.get("candidates", [])]
        counts = answer_counts(questions, "correctAnswer")
        control_keys[provider] = counts
        key_rows.append((name, *counts[:-1]))
        audit_rows.append((COMPARISON_SAMPLE, name, "Tổng", *counts))
    for model, name in MODELS.items():
        jobs = [job for job in corpus["jobs"] if job["model"] == model]
        questions = [q for q in corpus["questions"] if q["model"] == model]
        requested = sum(job["requested"] for job in jobs)
        valid = sum(q["structurePassed"] for q in questions)
        assert sum(job["returned"] for job in jobs) == len(questions)
        corpus_rows.append((name, len(jobs), requested, len(questions), valid, percent(valid, requested)))
        counts = answer_counts(questions, "key")
        corpus_keys[model] = counts
        audit_rows.append((APPLICATION_SAMPLE, name, "Tổng", *counts))
    assert all(row[-1] == 0 for row in audit_rows)
    assert sum(row[3] for row in corpus_rows) == len(corpus["questions"])
    c_jobs, c_request, c_return, c_valid = [sum(row[i] for row in corpus_rows) for i in range(1, 5)]
    corpus_rows.append(("Tổng", c_jobs, c_request, c_return, c_valid, percent(c_valid, c_request)))
    with (RESEARCH / "tables/manuscript_answer_positions.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["population", "model", "condition", "returned", *POSITIONS, "other"])
        writer.writerows(audit_rows)

    checks = {
        provider: [check for call in calls if call["provider"] == provider
                   and call["contextMode"] == "EVIDENCE_RAG" for check in call.get("checks", [])]
        for provider in PROVIDERS
    }
    evidence = verifier["evidence_by_provider"]
    quote_counts = {provider: values["matched"] for provider, values in evidence.items()}
    complete = {provider: sum(check["exactQuote"] and check["valid"] and check["allRationales"]
                              for check in rows) for provider, rows in checks.items()}
    metrics = ("right_unique", "ready_content")
    quality = faculty["quality_by_condition"]
    quality_totals = [faculty["quality_by_model"][p][m] for p in PROVIDERS for m in metrics]
    exp = faculty["experiment"]
    assert exp["returned"] == a_return
    assert quality_totals[0] + quality_totals[2] == exp["right_unique"]
    assert quality_totals[1] + quality_totals[3] == exp["ready_content"]

    def pooled(mode, metric):
        return sum(quality[mode][p][metric] for p in PROVIDERS)

    def quality_cell(mode, metric):
        interval = faculty["condition_intervals"][mode][metric]
        lo, hi = (number(interval[bound], 0) for bound in ("low", "high"))
        return rf"\shortstack[r]{{{pooled(mode, metric)}/48\\{{}}({lo}--{hi})}}"

    quality_rows = []
    for mode, label in MODES.items():
        quality_rows.append((label, *(f"{quality[mode][p][m]}/24" for p in PROVIDERS for m in metrics),
                             *(quality_cell(mode, m) for m in metrics)))
    quality_rows.append(("Tổng", *(f"{v}/144" for v in quality_totals),
                         *(f"{exp[m]}/288" for m in metrics)))
    decisions = Counter()
    for counts in faculty["decision_counts"].values():
        decisions.update(counts)
    agreement = faculty["agreement_earlier_labels"]
    shared_task_count, shared_input = paired_input_totals(calls)
    bank_rows = [(label, *(bank[kind][k] for k in ("returned", "resolved", "correct", "right_unique")))
                 for kind, label in (("AI", "Sinh bằng AI"), ("MANUAL", "Nhập thủ công"), ("ALL", "Tổng"))]
    retrieval_rows = [
        (label, *(f"{budgets[cap][method]}/18 ({budgets[cap][method]}/23)" for cap in ("128", "192", "256")))
        for method, label in [
            ("RAG", MODES["RAG"]), ("BM25_RAG", "BM25"), ("COVERAGE_RAG", "Theo khía cạnh"),
            ("MMR", "MMR"), ("BGE-M3", "BGE-M3"), ("BM25+BGE-M3-RRF", "BM25 + BGE-M3 (RRF)"),
        ]
    ]
    verification_rows = []
    for method, name in VERIFICATION_LABELS.items():
        values = verifier["metrics"][method]
        caught, false = (values[key] for key in ("true_defect_detected", "good_rejected"))
        verification_rows.append((
            name, values["kept"], f'{caught}/{verifier["defects"]} ({percent(caught, verifier["defects"])})',
            f'{false}/{verifier["good"]} ({percent(false, verifier["good"])})',
            percent(caught + false, verifier["decided"]),
        ))
    with (RESEARCH / "tables/offline_ablation_summary.csv").open(encoding="utf-8-sig") as source:
        sensitivity = {(row["word_cap"], row["method"]): row for row in csv.DictReader(source)}
    ablation_rows = [
        (limit, label, *(number(float(sensitivity[cap, method][key]), 3)
                         for key in ("median_proxy", "median_redundancy")))
        for cap, limit in (("0", "Tự nhiên"), ("150", "150 đơn vị"))
        for method, label in (("FULL", r"$G+R-D$"), ("G+R", r"$G+R$"), ("MMR", "MMR"))
    ]

    def effect_percent(key):
        return number(effects[key]["percent_reduction"], 1)

    def effect_interval(key):
        return " đến ".join(number(effects[key][k], 1) for k in ("percentile_low", "percentile_high"))

    a_request = sum(call["requested"] for call in calls)
    bank_all = bank["ALL"]
    corpus_gpt = corpus_keys["gpt-4.1-mini"]
    corpus_gemini = corpus_keys["gemini-3.1-flash-lite"]
    display = {
        "A_REQUEST": a_request, "A_RETURN": a_return, "A_VALID": a_valid, "A_CALLS": len(calls),
        "C_RETURN_RATE": percent(c_return, c_request), "C_VALID_RATE": percent(c_valid, c_request),
        "C_VALID_AMONG_RETURNED": percent(c_valid, c_return),
        "INPUT_REDUCTION": effect_percent("full_to_facet_input"),
        "COST_REDUCTION": effect_percent("full_to_facet_cost"),
        "BM25_REDUCTION": effect_percent("bm25_to_facet_cost"),
        "INPUT_CI": effect_interval("full_to_facet_input"),
        "COST_CI": effect_interval("full_to_facet_cost"),
        "GPT_A_CONTROL": percent(control_keys["OPENAI"][1], control_keys["OPENAI"][0]).removesuffix(r"\%"),
        "GPT_A_CONTROL_COUNT": control_keys["OPENAI"][1],
        "GEMINI_B_CONTROL": percent(control_keys["GEMINI"][2], control_keys["GEMINI"][0]),
        "C_GPT_COUNT": corpus_gpt[0], "C_GEMINI_COUNT": corpus_gemini[0],
        "C_GPT_LABELS": ", ".join(map(str, corpus_gpt[1:4])) + f" và {corpus_gpt[4]}",
        "C_GEMINI_LABELS": ", ".join(map(str, corpus_gemini[1:4])) + f" và {corpus_gemini[4]}",
        "GPT_COST": number(cost, 6),
        "GPT_UNIT_COST": number(cost / provider_totals["OPENAI"]["returned"], 6),
        "GPT_INPUT_TOKENS": number(tokens["OPENAI"][0]),
        "GPT_OUTPUT_TOKENS": number(tokens["OPENAI"][1]),
        "GPT_TOTAL_TOKENS": number(sum(tokens["OPENAI"])),
        "GPT_USAGE_CALLS": usage_calls["OPENAI"],
        "GEMINI_INPUT_TOKENS": number(tokens["GEMINI"][0]),
        "GEMINI_OUTPUT_TOKENS": number(tokens["GEMINI"][1]),
        "GEMINI_TOTAL_TOKENS": number(sum(tokens["GEMINI"])),
        "GEMINI_USAGE_CALLS": usage_calls["GEMINI"],
        "BANK_TOTAL": bank_all["returned"],
        "BANK_RESOLVED": bank_all["resolved"],
        "BANK_CORRECT_RATE": percent(bank_all["correct"], bank_all["resolved"]),
        "BANK_UNIQUE_RATE": percent(bank_all["right_unique"], bank_all["resolved"]),
        "BANK_DISTINCT": faculty["bank_unique_content"],
        "EXP_RESOLVED": exp["resolved"], "EXP_CORRECT": exp["correct"],
        "EXP_UNIQUE": exp["right_unique"], "EXP_READY": exp["ready_content"],
        "EXP_READY_LABEL": decisions["Dùng ngay"], "EXP_MINOR": decisions["Sửa nhẹ"],
        "EXP_MAJOR_REJECT": decisions["Sửa nhiều"] + decisions["Loại"],
        "EXP_UNSURE": decisions["Cần xác minh"],
        "AGREE_N": agreement["comparable"], "AGREE_COUNT": agreement["matches"],
        "AGREE_DIFF": agreement["mismatches"], "AGREE_SHARED": agreement["shared"],
        "AGREE_RATE": percent(agreement["matches"], agreement["comparable"]),
        "AGREE_KAPPA": number(agreement["kappa"], 3),
        "GPT_UNIQUE": quality_totals[0], "GPT_READY": quality_totals[1],
        "GEMINI_UNIQUE": quality_totals[2], "GEMINI_READY": quality_totals[3],
        "GPT_RETURN": provider_totals["OPENAI"]["returned"],
        "GEMINI_RETURN": provider_totals["GEMINI"]["returned"],
        "GPT_VALID": provider_totals["OPENAI"]["valid"],
        "GEMINI_VALID": provider_totals["GEMINI"]["valid"],
        "SHARED_TASKS": shared_task_count,
        "GPT_SHARED_INPUT_REDUCTION": percent(
            shared_input["OPENAI"][0] - shared_input["OPENAI"][1], shared_input["OPENAI"][0]),
        "GEMINI_SHARED_INPUT_REDUCTION": percent(
            shared_input["GEMINI"][0] - shared_input["GEMINI"][1], shared_input["GEMINI"][0]),
        "GEMINI_SHARED_FULL_INPUT": number(shared_input["GEMINI"][0]),
        "GEMINI_SHARED_FACET_INPUT": number(shared_input["GEMINI"][1]),
        "FACET_UNIQUE": pooled("COVERAGE_RAG", "right_unique"),
        "FULL_UNIQUE": pooled("FULL_DOCUMENT", "right_unique"),
        "NO_UNIQUE": pooled("NO_CONTEXT", "right_unique"),
        "FACET_READY": pooled("COVERAGE_RAG", "ready_content"),
        "FULL_READY": pooled("FULL_DOCUMENT", "ready_content"),
        "BM25_READY": pooled("BM25_RAG", "ready_content"),
        "HASH_READY": pooled("RAG", "ready_content"),
        "FACET_MINOR": faculty["unique_minor_facet"],
        "FACET_DELTA": number(faculty["quality_effects"]["FULL_DOCUMENT"]["points"], 1),
        "FACET_P_FULL": number(faculty["quality_effects"]["FULL_DOCUMENT"]["exact_p"], 2),
        "FACET_P_BM25": number(faculty["quality_effects"]["BM25_RAG"]["exact_p"], 2),
        "FACET_COST": number(Decimal(usage["OPENAI", "COVERAGE_RAG"]["estimated_usd"]), 6),
        "FULL_COST": number(Decimal(usage["OPENAI", "FULL_DOCUMENT"]["estimated_usd"]), 6),
        "BM25_COST": number(Decimal(usage["OPENAI", "BM25_RAG"]["estimated_usd"]), 6),
        "GPT_QUOTES": quote_counts["OPENAI"], "GEM_QUOTES": quote_counts["GEMINI"],
        "TOTAL_QUOTES": sum(quote_counts.values()),
        "SUPPORTED_QUOTES": sum(r["matched_and_supports_key"] for r in evidence.values()),
        "GPT_SUPPORTED": evidence["OPENAI"]["matched_and_supports_key"],
        "GEM_SUPPORTED": evidence["GEMINI"]["matched_and_supports_key"],
        "GPT_TRIPLE": complete["OPENAI"], "GEM_TRIPLE": complete["GEMINI"],
        "POOL_SMALL": number(chunks["100/FULL"]["pool"]),
        "UNITS_SMALL": number(chunks["100/FULL"]["selected_units"]),
        "POOL_LARGE": number(chunks["350/FULL"]["pool"], 1),
        "UNITS_LARGE": number(chunks["350/FULL"]["selected_units"]),
        "NAT_BM25": coverage["BM25_RAG"],
        "NAT_FACET": coverage["COVERAGE_RAG"],
        "NAT_RRF": coverage["BM25+BGE-M3-RRF"],
        "COST_CORRECT": keyed_cost["correct_unique"],
        "COST_PER_CORRECT": number(Decimal(keyed_cost["usd_per_correct_unique"]), 7),
        "COST_PER_READY": number(cost / faculty["quality_by_model"]["OPENAI"]["ready_content"], 7),
        "VERIFY_TOTAL": verifier["total"], "VERIFY_RESOLVED": verifier["decided"],
        "VERIFY_GOOD": verifier["good"], "VERIFY_DEFECT": verifier["defects"],
        "CITE_CAUGHT": verifier["metrics"]["V2"]["true_defect_detected"],
        "CITE_FALSE": verifier["metrics"]["V2"]["good_rejected"],
        "YIELD_ROWS": table(yield_rows, last_is_total=True),
        "CORPUS_ROWS": table(corpus_rows, last_is_total=True),
        "COST_ROWS": table(cost_rows, last_is_total=True),
        "KEY_ROWS": table(key_rows), "QUALITY_ROWS": table(quality_rows, last_is_total=True),
        "BANK_ROWS": table(bank_rows, last_is_total=True),
        "RETRIEVAL_ROWS": table(retrieval_rows), "VERIFY_ROWS": table(verification_rows),
        "ABLATION_ROWS": table(ablation_rows),
    }
    body = (PAPER / "manuscript_body.tex").read_text(encoding="utf-8-sig")
    for key in ("GPT_SHARED_INPUT_REDUCTION", "GEMINI_SHARED_INPUT_REDUCTION", "COST_REDUCTION"):
        display[f"EN_{key}"] = display[key].replace(",", ".")
    manuscript = re.sub(r"@@([A-Z0-9_]+)@@", lambda match: str(display[match[1]]), body)
    with ZipFile(ARCHIVE / "HAU_RAG_LNCS_VI_Phan_Tich_AI_Bo_Sung_Minh_Chung.zip") as archive:
        original = archive.read("main.tex").decode("utf-8-sig")
    header = original.split(r"\begin{abstract}", 1)[0]
    bib_source = (PAPER / "bibliography_entries.tex").read_text(encoding="utf-8-sig")
    references = {m[1]: m[0] for m in re.finditer(r"^\\bibitem\{([^}]+)\} .+$", bib_source, re.M)}
    used = dict.fromkeys(key for m in re.finditer(r"\\cite\{([^}]+)\}", manuscript)
                         for key in m[1].split(","))
    end = "\n\n" + rf"\begin{{thebibliography}}{{{len(used)}}}" + "\n\\raggedright\n"
    end += "\\fontsize{9}{10}\\selectfont\n\\setlength{\\itemsep}{0pt}\n\\setlength{\\parsep}{0pt}\n"
    end += "\n".join(references[key] for key in used) + "\n"
    end += "\\end{thebibliography}\n\\end{document}\n"
    (PAPER / "HAU_RAG_LNCS_VI_REVISED.tex").write_text(header + manuscript + end, encoding="utf-8")


if __name__ == "__main__":
    main()
