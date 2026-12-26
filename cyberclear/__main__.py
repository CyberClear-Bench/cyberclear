import argparse
import csv
import json
from pathlib import Path
from zipfile import BadZipFile

from .dataset import Dataset, read_rows
from .metrics import summarize


def rank(model, metric):
    source = Path(__file__).resolve().parents[1] / "data" / "results.csv"
    with source.open(encoding="utf-8", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["Backbone"] == model]
    if not rows:
        raise ValueError("Unknown backbone")
    return [
        {"framework": row["Framework"], "backbone": model, metric: float(row[metric])}
        for row in sorted(rows, key=lambda item: float(item[metric]), reverse=True)
    ]


def main():
    parser = argparse.ArgumentParser(prog="python -m cyberclear")
    commands = parser.add_subparsers(dest="command", required=True)
    info = commands.add_parser("inspect", help="Read a local CyberClear dataset index")
    info.add_argument("directory", type=Path)
    info.add_argument("--verify", action="store_true", help="Decode every log and read each reference graph")
    score = commands.add_parser("score", help="Aggregate assessed graph pairs")
    score.add_argument("file", type=Path)
    results = commands.add_parser("rank", help="Sort published results for one backbone")
    results.add_argument("--model", default="GPT-5.6-Terra")
    results.add_argument("--metric", default="Strict", choices=["BLEU", "ROUGE-L", "CodeBLEU", "Pass@1", "Single", "Loose", "Strict", "Detail", "Scenario"])
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            output = Dataset(args.directory).inspect(args.verify)
        elif args.command == "score":
            output = summarize(read_rows(args.file))
        else:
            output = rank(args.model, args.metric)
    except (KeyError, ValueError, OSError, BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
