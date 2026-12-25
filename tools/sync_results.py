"""Regenerate the cropped table, CSV and browser data from the supplied paper.

Run with Python 3 and PyMuPDF. Page positions are specific to this edition.
Check the page, table layout and method order before using a revised PDF.
"""
from pathlib import Path
import csv
import json
import re

import fitz

ROOT = Path(__file__).resolve().parents[1] / "static"
PDF = ROOT / "pdfs"
METHODS = [
    "OpenClaw (Single)", "OpenClaw (Multiple)", "AgentVerse", "LLM-Debate",
    "MultiPersona", "LLM-Blender", "DyLAN", "MacNet", "CAMEL", "AgentScope-V2",
    "CyberProvenance",
]
MODELS = ["DeepSeek-V4-Flash", "Qwen3.8-Max", "GPT-5.6-Terra"]
METRICS = ["BLEU", "ROUGE-L", "CodeBLEU", "Pass@1", "Single", "Loose", "Strict", "Detail", "Scenario"]
CLIP = fitz.Rect(108, 170, 504, 680)
PAGE = 7

def read_table(page):
    # Cluster the printed numbers by their vertical centers, then left to right.
    numbers = [w for w in page.get_text("words", clip=CLIP)
               if re.fullmatch(r"[01]\.\d{4}", w[4])]
    rows = []
    for word in sorted(numbers, key=lambda w: (w[1] + w[3]) / 2):
        if not rows or abs(word[1] - rows[-1][0][1]) > 3:
            rows.append([])
        rows[-1].append(word)
    if len(rows) != len(METHODS) * len(MODELS) or not all(len(r) == len(METRICS) for r in rows):
        raise ValueError("Table geometry has changed. Check the page, cropping and metric columns.")
    text = page.get_text(clip=CLIP)
    positions = [text.find(method) for method in METHODS]
    if min(positions) < 0 or positions != sorted(positions):
        raise ValueError("Check the order and names of the methods.")
    return [[METHODS[i // len(MODELS)], MODELS[i % len(MODELS)],
             *[w[4] for w in sorted(row, key=lambda w: w[0])]] for i, row in enumerate(rows)]

def main():
    with fitz.open(PDF / "paper.pdf") as paper, fitz.open() as crop:
        page = paper[PAGE - 1]
        rows = read_table(page)
        out = crop.new_page(width=CLIP.width, height=CLIP.height)
        out.show_pdf_page(out.rect, paper, PAGE - 1, clip=CLIP)
        crop.set_metadata({"title": "CyberClear | Main results (Table 3)"})
        crop.save(PDF / "figures/table-03-main-results.pdf", garbage=4, deflate=True)
    with (ROOT / "data/results.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Framework", "Backbone", *METRICS])
        writer.writerows(rows)
    data = {"metrics": METRICS, "models": MODELS, "rows": rows}
    # A classic script also works when the reader opens index.html directly.
    (ROOT / "js/results.js").write_text(
        "// Generated from Table 3 by tools/sync_results.py. Precision follows the paper.\n"
        "window.CYBERCLEAR_RESULTS = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8")
    print(f"Exported {len(rows)} rows and {len(rows) * len(METRICS)} values.")

if __name__ == "__main__":
    main()
