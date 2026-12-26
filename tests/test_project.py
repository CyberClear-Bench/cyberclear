import csv
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit

from cyberclear.__main__ import rank
from cyberclear.build import ROOT, browser_records


class ProjectHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.local = []
        self.anchors = []
        self.figures = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("src", "href"):
            value = attrs.get(key, "")
            link = urlsplit(value)
            if value and not link.scheme:
                if link.path:
                    self.local.append(link.path)
                elif link.fragment:
                    self.anchors.append(link.fragment)
        if "data-open" in attrs:
            self.anchors.append(attrs["data-open"])
        for key in ("data-figure", "data-analysis"):
            if key in attrs:
                self.figures.add(attrs[key])


def table(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class ProjectTests(unittest.TestCase):
    def test_assets(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        parser = ProjectHTML()
        parser.feed(html)
        self.assertEqual(len(parser.ids), len(set(parser.ids)))
        self.assertFalse(set(parser.anchors) - set(parser.ids))
        for path in parser.local:
            self.assertTrue((ROOT / path).is_file(), path)
        for name in parser.figures:
            self.assertTrue((ROOT / "assets" / "figures" / (name + ".png")).is_file(), name)
        css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
        for link in re.findall(r"url\(([^)]+)\)", css):
            self.assertTrue((ROOT / "assets" / link).is_file(), link)
        self.assertIn((ROOT / "paper" / "CyberClear.bib").read_text(encoding="utf-8").strip(), html)
        self.assertEqual(browser_records(), (ROOT / "assets" / "records.js").read_text(encoding="utf-8"))

    def test_scores(self):
        rows = table("results")
        self.assertEqual(len(rows), 55)
        self.assertEqual(len({(r["Framework"], r["Backbone"]) for r in rows}), 55)
        self.assertEqual(len({r["Framework"] for r in rows}), 11)
        self.assertEqual(len({r["Backbone"] for r in rows}), 5)
        for name, count in (("results",55),("tools",9),("ablation",4),("variability",9)):
            data = table(name)
            self.assertEqual(count, len(data))
            for row in data:
                for field in list(row.values())[2:]:
                    self.assertRegex(field, r"^0\.\d{4}$")
        self.assertEqual(table("ablation")[0], rows[32])
        self.assertEqual(table("tools")[-3:], rows[30:33])
        self.assertEqual(rank("Qwen3.8-Max", "Loose")[0]["framework"], "DyLAN")
        self.assertEqual(rank("GPT-5.6-Terra", "Strict")[0]["Strict"], 0.6337)

    def test_catalog(self):
        behaviors = table("behaviors")
        coverage = table("coverage")
        ids = [f"B{i:02d}" for i in range(1, 90)]
        self.assertEqual([r["ID"] for r in behaviors], ids)
        self.assertEqual([r["ID"] for r in coverage], ids)
        self.assertEqual(sum("+" not in r["Techniques"] for r in behaviors), 46)
        for row in coverage:
            self.assertEqual(len(row), 12)
            self.assertLessEqual(set(list(row.values())[1:]), {"1", "0"})
        self.assertEqual(sum(int(r["Cases"]) for r in table("splits")), 450)
        for row in table("usage"):
            self.assertEqual(sum(int(v) for v in list(row.values())[1:4]), int(row["Total tokens (M)"]))
