"""Recalculate archived usage and descriptive paired effects without provider calls."""
from collections import defaultdict
from decimal import Decimal
from random import Random
from statistics import median, mean, quantiles, stdev
from audit_retained_data import LOGS, load, write_json, write_csv

rates = tuple(map(Decimal, ("0.40", "0.10", "1.60")))
paths = ["ket-qua-doi-chung-rag.json", "ket-qua-doi-chung-rag-pdf.json"]
groups = defaultdict(list)
for path in paths:
    for run in load(LOGS / path)["attempts"]:
        groups[(run["provider"], run["contextMode"])].append(run)


def estimated_cost(usage):
    noncached = usage["input"] - usage["cached"]
    return sum(value * rate for value, rate in zip((noncached, usage["cached"], usage["output"]), rates)) / 1_000_000


rows = []
for (provider, condition), runs in sorted(groups.items()):
    billed = [x["tokens"] for x in runs if x.get("tokens")]
    cost = sum(estimated_cost(x) for x in billed) if provider == "OPENAI" else None
    returned = sum(len(x.get("candidates", [])) for x in runs)
    passed = sum(c["valid"] for x in runs for c in x.get("checks", []))
    requested = sum(x["requested"] for x in runs)
    wait = [x["waitMs"] / 1000 for x in runs if x.get("waitMs") is not None]
    q1, _, q3 = quantiles(wait, n=4, method="inclusive")
    rows.append(dict(provider=provider, condition=condition, calls=len(runs), usage_available=len(billed),
                     requested=requested, returned=returned, structurally_valid=passed,
                     input_tokens=sum(x["input"] for x in billed), cached_tokens=sum(x["cached"] for x in billed),
                     output_tokens=sum(x["output"] for x in billed), wait_mean_s=mean(wait), wait_sd_s=stdev(wait),
                     wait_median_s=median(wait), wait_min_s=min(wait), wait_max_s=max(wait), wait_iqr_s=q3-q1,
                     estimated_usd=str(cost) if cost is not None else None,
                     usd_per_requested=str(cost/requested) if cost is not None else None,
                     usd_per_returned=str(cost/returned) if cost is not None and returned else None,
                     usd_per_structure_pass=str(cost/passed) if cost is not None and passed else None))

def by_task(mode):
    return {x["task"]: x for x in groups[("OPENAI", mode)]}


base, facet, bm25 = map(by_task, ["FULL_DOCUMENT", "COVERAGE_RAG", "BM25_RAG"])
tasks = sorted(base)
rng = Random(38671)
pairs = [[rng.choice(tasks) for _ in tasks] for _ in range(10000)]
assert all(a[t].get("tokens") for a in (base, facet, bm25) for t in tasks)

def effect(a, b, field):
    measure = (lambda x: x["tokens"]["input"]) if field == "input" else (lambda x: estimated_cost(x["tokens"]))
    def reduction(sample):
        return 100 * (1 - float(sum(measure(b[t]) for t in sample)/sum(measure(a[t]) for t in sample)))
    boot = sorted(reduction(x) for x in pairs)
    return dict(percent_reduction=reduction(tasks), percentile_low=boot[249], percentile_high=boot[9749])

total = sum(Decimal(row["estimated_usd"]) for row in rows if row["estimated_usd"] is not None)
stats = dict(total_gpt_estimated_usd=str(total), seed=38671, bootstrap_samples=len(pairs),
             unit="task (eight paired GPT observations, one call each); exploratory interval",
             full_to_facet_input=effect(base, facet, "input"),
             full_to_facet_cost=effect(base, facet, "cost"),
             bm25_to_facet_cost=effect(bm25, facet, "cost"))
write_csv("tables/comparison_cost_and_latency.csv", rows)
write_json("statistics/paired_usage_effects.json", stats)
print(stats)

