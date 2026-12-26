import copy
import unittest

from cyberclear import detail, evaluate, loose, strict, summarize
from cyberclear.build import ROOT
from cyberclear.dataset import read_rows


def group(reference, predicted, *weights):
    return {"reference": reference, "predicted": predicted, "matches": list(weights)}


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.rows = list(read_rows(ROOT / "examples" / "assessments.jsonl"))

    def test_loose(self):
        self.assertEqual(loose([0, 1, 0.5]), 0.5)
        for bad in ([], [True], [-0.1], [float("nan")], [1.2]):
            with self.assertRaises(ValueError):
                loose(bad)

    def test_strict(self):
        self.assertEqual(strict(4, 2), 0.5)
        self.assertEqual(strict(3, 0), 0)
        self.assertEqual(strict(3, 3), 1)
        self.assertEqual(strict(3, 3, 2), 0.75)

    def test_invalid_counts(self):
        for values in ((0, 0), (2, 3), (3, 1, 1), (2, 1.5), (3, 2, -1)):
            with self.assertRaises(ValueError):
                strict(*values)

    def test_unequal_inventories(self):
        groups = {"entities": group(2, 3, 1, 0.5), "relations": group(1, 1, 1), "attributes": group(2, 0)}
        self.assertAlmostEqual(detail(groups), 0.66)
        groups["attributes"] = group(0, 0)
        self.assertAlmostEqual(detail(groups), 0.825)

    def test_invalid_matches(self):
        groups = {key: group(0, 0) for key in ("entities", "relations", "attributes")}
        for bad in (group(0, 0), group(1, 1, 0.8), group(1, 1, 1, 1), group(-1, 1), group(2, 1, 1, 0)):
            with self.assertRaises(ValueError):
                detail({**groups, "relations": bad})

    def test_aggregation(self):
        self.assertNotIn("Single", evaluate(self.rows[1]))
        self.assertNotIn("Strict", evaluate(self.rows[0]))
        self.assertIsNone(summarize(self.rows[:1])["Loose"]["mean"])
        self.rows[1]["compiled"] = False
        result = summarize(self.rows)
        self.assertEqual(result["Pass@1"], {"n": 2, "mean": 0.5})
        self.assertEqual(result["Single"], {"n": 1, "mean": 0.95})
        self.assertAlmostEqual(result["Loose"]["mean"], 5 / 6)
        self.assertAlmostEqual(result["Strict"]["mean"], 1 / 3)
        self.assertAlmostEqual(result["Detail"]["mean"], 0.74375)

    def test_malformed_assessments(self):
        for values in ({"scenario": 2}, {"compiled": 1}, {"prefix": 1}, {"id": ""}, {"steps": []}):
            with self.assertRaises(ValueError):
                evaluate({**self.rows[0], **values})
        with self.assertRaises(ValueError):
            summarize([self.rows[0], copy.deepcopy(self.rows[0])])
        with self.assertRaises(ValueError):
            summarize([])
