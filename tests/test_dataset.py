import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from cyberclear import Dataset


class DatasetTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.index = self.root / "dataset.jsonl"
        self.row = {
            "id": "demo",
            "difficulty": "easy",
            "input_logs": ["samples/demo/input_logs/one.txt", "samples/demo/input_logs/two.txt"],
            "reference_graph": "samples/demo/attack_graph.dot",
            "attack_scenario": "Reference only",
        }
        self.files = {
            self.row["input_logs"][0]: "line one\r\n".encode("utf-8-sig"),
            self.row["input_logs"][1]: "Ωβτ".encode("utf-16"),
            self.row["reference_graph"]: b"digraph G {}",
        }
        self.index.write_text(json.dumps(self.row), encoding="utf-8")

    def check_reading(self):
        ds = Dataset(self.root)
        self.assertEqual(list(ds), ["demo"])
        self.assertEqual(len(ds), 1)
        self.assertEqual(ds.inspect(True), {"cases": 1, "logs": 2, "difficulty": {"easy": 1}, "verified": True})
        self.assertEqual(ds.reference("demo"), "digraph G {}")
        self.assertEqual(list(ds.chunks("demo", 4)), [(0, "line"), (0, " one"), (0, "\r\n"), (1, "Ωβτ")])
        with self.assertRaises(ValueError):
            list(ds.chunks("demo", 0))

    def test_archive(self):
        with ZipFile(self.root / "samples.zip", "w") as archive:
            for name, raw in self.files.items():
                archive.writestr(name, raw)
        self.check_reading()

    def test_directory(self):
        for name, raw in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        self.check_reading()

    def test_missing_source(self):
        ds = Dataset(self.root)
        self.assertFalse(ds.inspect()["verified"])
        with self.assertRaises(FileNotFoundError):
            ds.inspect(True)

    def test_duplicate_and_invalid_paths(self):
        self.index.write_text((json.dumps(self.row) + "\n") * 2, encoding="utf-8")
        with self.assertRaises(ValueError):
            Dataset(self.root)
        for member in ("samples/demo/input_logs/../attack_graph.dot", "/a", "samples/other/input_logs/a", self.row["reference_graph"]):
            self.index.write_text(json.dumps({**self.row, "input_logs": [member]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                Dataset(self.root)
