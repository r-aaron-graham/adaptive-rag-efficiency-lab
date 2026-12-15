"""Run the frozen retrieval strategies on a separate synthetic support corpus."""

from collections import Counter
import json
from pathlib import Path

from benchmark import evaluate


def compare(dataset):
    strategies = {
        "fixed": (False, False),
        "adaptive": (True, False),
        "guarded_adaptive": (True, True),
    }
    results = {}
    for name, (adaptive, guard) in strategies.items():
        report = evaluate(dataset, adaptive, repeats=1, require_term_coverage=guard)
        # A single run is enough for deterministic citations, never for timing.
        del report["retrieval_latency_ns"]
        rows = report["rows"]
        report["false_abstentions"] = sum(
            bool(row["expected"]) and not row["citations"] for row in rows
        )
        report["false_retrievals"] = sum(
            not row["expected"] and bool(row["citations"]) for row in rows
        )
        totals = Counter(row["category"] for row in rows)
        hits = Counter(row["category"] for row in rows if row["exact"])
        report["by_category"] = {
            category: {"exact": hits[category], "cases": count}
            for category, count in totals.items()
        }
        results[name] = report
    return results


if __name__ == "__main__":
    path = Path(__file__).with_name("challenge-v1.json")
    print(json.dumps(compare(json.loads(path.read_text(encoding="utf-8"))), indent=2))
