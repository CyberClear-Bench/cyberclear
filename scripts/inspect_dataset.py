import argparse
import json
import sys
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile, ZipFile


DEFAULT_DIRECTORY = Path(__file__).resolve().parents[2] / "cyberclear-data"


def read_index(path):
    seen = set()
    with path.open(encoding="utf-8-sig") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"Invalid record on line {line_number}")
            key = row.get("id")
            if not isinstance(key, str) or not key or key in seen:
                raise ValueError(f"Invalid or repeated ID on line {line_number}")
            seen.add(key)
            if row.get("difficulty") not in ("easy", "medium", "hard"):
                raise ValueError(f"Invalid difficulty for {key}")
            if type(row.get("num_steps")) is not int or row["num_steps"] < 1:
                raise ValueError(f"Invalid step count for {key}")
            for field in ("input_logs", "technique_ids"):
                values = row.get(field)
                if not isinstance(values, list) or not values or not all(isinstance(x, str) and x for x in values):
                    raise ValueError(f"Invalid {field} for {key}")
            yield row
    if not seen:
        raise ValueError("Empty dataset index")


def member_paths(row):
    key = row["id"]
    for name in [*row["input_logs"], row.get("reference_graph"), row.get("reference_graph_image")]:
        if not isinstance(name, str) or not name.startswith(f"samples/{key}/"):
            raise ValueError(f"Unexpected member name for {key}")
        if ".." in PurePosixPath(name).parts or "\\" in name:
            raise ValueError(f"Invalid member path for {key}")
        yield name


def check_archive(path, expected):
    with ZipFile(path) as archive:
        entries = {item.filename: item for item in archive.infolist() if not item.is_dir()}
        for name in sorted(expected):
            if name not in entries or entries[name].file_size == 0:
                raise ValueError(f"Missing or empty member {name}")
        invalid = archive.testzip()
        if invalid is not None:
            raise ValueError(f"CRC check failed for {invalid}")


def inspect(directory, verify):
    rows = list(read_index(directory / "dataset.jsonl"))
    files = [path for row in rows for path in member_paths(row)]
    if len(files) != len(set(files)):
        raise ValueError("Repeated file path in the dataset index")
    levels = Counter(row["difficulty"] for row in rows)
    behaviors = {frozenset(row["technique_ids"]) for row in rows}
    print(f"Cases           {len(rows)}")
    print(f"Input logs      {sum(len(row['input_logs']) for row in rows)}")
    print(f"Technique sets  {len(behaviors)}")
    print()
    print(f"{'Difficulty':<13}{'Cases':>7}{'Steps':>12}{'Logs/case':>14}")
    for level in ("easy", "medium", "hard"):
        group = [row for row in rows if row["difficulty"] == level]
        if not group:
            continue
        steps = [row["num_steps"] for row in group]
        logs = [len(row["input_logs"]) for row in group]
        step_range = str(min(steps)) if min(steps) == max(steps) else f"{min(steps)}-{max(steps)}"
        log_range = f"{min(logs)}-{max(logs)}"
        print(f"{level.title():<13}{levels[level]:>7}{step_range:>12}{log_range:>14}")
    if verify:
        check_archive(directory / "samples.zip", files)
        print(f"\nVerified {len(files)} indexed files and archive CRCs.")


def main():
    parser = argparse.ArgumentParser(description="Summarize a local CyberClear dataset.")
    parser.add_argument("directory", nargs="?", type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument("--verify", action="store_true", help="Check indexed paths and ZIP member CRCs")
    args = parser.parse_args()
    try:
        inspect(args.directory.expanduser(), args.verify)
    except (OSError, ValueError, BadZipFile, RuntimeError) as exc:
        sys.exit(f"Dataset error: {exc}")


if __name__ == "__main__":
    main()
