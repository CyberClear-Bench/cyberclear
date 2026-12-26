import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ("results", "tools", "ablation", "variability", "behaviors")


def browser_records():
    data = {}
    for name in TABLES:
        with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as source:
            data[name] = list(csv.reader(source))
    return "const records = " + json.dumps(data, ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    (ROOT / "assets" / "records.js").write_text(browser_records(), encoding="utf-8")
