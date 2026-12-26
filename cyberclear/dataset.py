import io
import json
from collections import Counter
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def read_rows(source):
    with Path(source).open(encoding="utf-8-sig") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"Expected a JSON object on line {line_no}")
            yield row


def safe_member(name, prefix):
    if not isinstance(name, str) or "\\" in name or ":" in name:
        raise ValueError("Invalid member name")
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not name.startswith(prefix) or name != str(path):
        raise ValueError("Member outside the case directory")
    return name


class Dataset:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self._rows = {}
        for row in read_rows(self.root / "dataset.jsonl"):
            case = row.get("id")
            if not isinstance(case, str) or not case or "/" in case or case in (".", ".."):
                raise ValueError("Invalid case ID")
            if case in self._rows:
                raise ValueError(f"Duplicate case ID {case}")
            prefix = f"samples/{case}/"
            members = row.get("input_logs")
            if not isinstance(members, list) or not members:
                raise ValueError(f"Missing log list for {case}")
            for member in members:
                safe_member(member, prefix + "input_logs/")
            if len(set(members)) != len(members):
                raise ValueError(f"Duplicate log entry for {case}")
            reference = safe_member(row.get("reference_graph"), prefix)
            if not reference.endswith(".dot"):
                raise ValueError(f"Missing DOT reference for {case}")
            self._rows[case] = row
        if not self._rows:
            raise ValueError("The dataset index is empty")

    def __len__(self):
        return len(self._rows)

    def __iter__(self):
        return iter(self._rows)

    @contextmanager
    def _reader(self):
        zipped = self.root / "samples.zip"
        if zipped.is_file():
            with ZipFile(zipped) as archive:
                yield archive.open
        else:
            def open_local(member):
                path = (self.root / member).resolve()
                if not path.is_relative_to(self.root):
                    raise ValueError("Member outside the dataset directory")
                return path.open("rb")
            yield open_local

    def chunks(self, case, size=65536):
        if type(size) is not int or size <= 0:
            raise ValueError("Chunk size must be a positive integer")
        with self._reader() as read:
            for index, member in enumerate(self._rows[case]["input_logs"]):
                with read(member) as source:
                    with io.BufferedReader(source) as buffered:
                        prefix = buffered.peek(2)[:2]
                        encoding = "utf-16" if prefix in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
                        with io.TextIOWrapper(buffered, encoding=encoding, newline="") as stream:
                            while chunk := stream.read(size):
                                yield index, chunk

    def reference(self, case):
        with self._reader() as read:
            with read(self._rows[case]["reference_graph"]) as source:
                return source.read().decode("utf-8-sig")

    def inspect(self, verify=False):
        tiers = Counter()
        log_count = 0
        for case, row in self._rows.items():
            tiers[row.get("difficulty", "unknown")] += 1
            log_count += len(row["input_logs"])
            if verify:
                for _ in self.chunks(case):
                    pass
                if not self.reference(case).strip():
                    raise ValueError(f"Empty graph for {case}")
        return {"cases": len(self), "difficulty": dict(tiers), "logs": log_count, "verified": verify}
