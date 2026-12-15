import json
from pathlib import Path
import unittest

from challenge import compare


def fixture(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8"))


class ChallengeTests(unittest.TestCase):
    def test_fresh_corpus_and_valid_labels(self):
        original = fixture("dataset-v1.json")
        new = fixture("challenge-v1.json")
        self.assertTrue(set(original["documents"]).isdisjoint(new["documents"]))
        self.assertTrue(set(original["documents"].values()).isdisjoint(new["documents"].values()))
        queries = {row["query"] for row in new["cases"]}
        self.assertEqual(len(queries), len(new["cases"]))
        self.assertTrue(queries.isdisjoint(row["query"] for row in original["cases"]))
        for row in new["cases"]:
            self.assertLessEqual(set(row["expected"]), new["documents"].keys())

    def test_report_matches_all_rows(self):
        self.assertEqual(compare(fixture("challenge-v1.json")), fixture("results-challenge-v1.json"))

    def test_misses_and_unwanted_results_are_separate(self):
        dataset = {
            "documents": {"x": "port move"},
            "cases": [
                {"query": "transfer", "expected": ["x"], "category": "miss"},
                {"query": "port move fee", "expected": [], "category": "unsupported"},
            ],
        }
        for report in compare(dataset).values():
            self.assertEqual(report["false_abstentions"], 1)
            self.assertEqual(report["false_retrievals"], 1)
            self.assertEqual(report["correct_abstentions"], 0)
            self.assertEqual(report["by_category"]["miss"], {"exact": 0, "cases": 1})
