import json
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from semantic_search import ROOT, cosine, jaccard, lexical_score, search, semantic_score


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads((ROOT / "data/workshops.json").read_text(encoding="utf-8"))
        cls.queries = json.loads((ROOT / "data/search_queries.json").read_text(encoding="utf-8"))

    def test_eight_records_have_required_fields_and_unique_ids(self):
        self.assertEqual(len(self.records), 8)
        self.assertEqual(len({r["id"] for r in self.records}), 8)
        self.assertTrue(all({"title", "category", "date", "description"} <= r.keys() for r in self.records))

    def test_paraphrase_retrieves_semantic_match_better_than_lexical_match(self):
        target = next(r for r in self.records if r["id"] == "WS01")
        q = "How can I make charts tell a compelling story?"
        self.assertGreater(semantic_score(q, target), lexical_score(q, target))
        self.assertEqual(search(q, self.records)["best"]["id"], "WS01")

    def test_three_related_queries_display_expected_workshops(self):
        for item in self.queries[:3]:
            result = search(item["query"], self.records)
            self.assertEqual(result["best"]["id"], item["expected_id"])
            self.assertTrue(result["display"])

    def test_unrelated_query_is_hidden(self):
        result = search(self.queries[3]["query"], self.records)
        self.assertFalse(result["display"])

    def test_cosine_and_euclidean_example(self):
        self.assertAlmostEqual(cosine({"x": 1, "y": 0}, {"x": 1, "y": 1}), 1 / math.sqrt(2))
        self.assertAlmostEqual(cosine({"x": 1, "y": 0}, {"x": 0, "y": 1}), 0.0)
        self.assertAlmostEqual(math.dist((1, 0), (1, 1)), 1.0)
        self.assertAlmostEqual(math.dist((1, 0), (0, 1)), math.sqrt(2))

    def test_empty_query_has_no_display_match(self):
        self.assertFalse(search("", self.records)["display"])


if __name__ == "__main__":
    unittest.main()
