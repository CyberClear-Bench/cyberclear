import argparse
import hashlib
import os
import re
import sys
import time
from dataclasses import dataclass
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


REVISION = "1bf4fdd47e76c143f5bb4fc36ebf4c69c8de1423"
BASE_URL = f"https://huggingface.co/datasets/CyberClear/CyberClear/resolve/{REVISION}"
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT.parent / "cyberclear-data"
BUFFER_SIZE = 1024 * 1024


@dataclass(frozen=True)
class File:
    name: str
    size: int
    sha256: str


INDEX = File(
    "dataset.jsonl",
    414688,
    "534edabd5432aa8c14f6f375ab7f394458f3b232fb548e561f4d210571678620",
)
SAMPLES = File(
    "samples.zip",
    689145137,
    "59255abdb415b10bfa4150af8a2eb5cbb5977cea43106a10a47feac2f4893f50",
)


class IncompleteTransfer(Exception):
    pass


def matches(path, item):
    if not path.is_file() or path.stat().st_size != item.size:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(BUFFER_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest() == item.sha256


def receive(item, partial, timeout):
    offset = partial.stat().st_size if partial.exists() else 0
    headers = {"Accept-Encoding": "identity", "User-Agent": "CyberClear/1.0"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    request = Request(f"{BASE_URL}/{item.name}", headers=headers)
    with urlopen(request, timeout=timeout) as response:
        if response.status == 206:
            interval = response.headers.get("Content-Range", "")
            match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", interval)
            if not match:
                raise IncompleteTransfer("Missing response range")
            start, end, total = map(int, match.groups())
            if start != offset or total != item.size or not start <= end < total:
                raise IncompleteTransfer("Unexpected response range")
        elif response.status == 200:
            offset = 0
            end = item.size - 1
        else:
            raise IncompleteTransfer(f"Unexpected HTTP status {response.status}")
        length = response.headers.get("Content-Length")
        if length is not None and int(length) != end + 1 - offset:
            raise IncompleteTransfer("Unexpected response size")
        mark = offset // (64 * BUFFER_SIZE)
        with partial.open("ab" if offset else "wb") as destination:
            while chunk := response.read(BUFFER_SIZE):
                if offset + len(chunk) > end + 1:
                    raise IncompleteTransfer("Response exceeds the requested size")
                destination.write(chunk)
                offset += len(chunk)
                if offset // (64 * BUFFER_SIZE) > mark:
                    mark = offset // (64 * BUFFER_SIZE)
                    print(f"{item.name}  {offset / item.size:.0%}", flush=True)
        if offset <= end:
            raise IncompleteTransfer("Connection closed early")


def acquire(item, directory, args):
    target = directory / item.name
    partial = directory / (item.name + ".part")
    if target.is_symlink() or partial.is_symlink():
        raise ValueError(f"Refusing a symbolic link for {item.name}")
    if target.exists():
        if not matches(target, item):
            raise ValueError(f"Check failed for {target}. Move it aside or choose another folder.")
        print(f"Verified {target}", flush=True)
        return
    if args.verify_only:
        raise FileNotFoundError(f"Missing {target}")
    errors = 0
    while True:
        size = partial.stat().st_size if partial.exists() else 0
        if size >= item.size:
            if matches(partial, item):
                if target.exists() or target.is_symlink():
                    raise FileExistsError(f"File already exists at {target}")
                os.replace(partial, target)
                print(f"Verified {target}", flush=True)
                return
            partial.unlink()
            errors += 1
            if errors > args.retries:
                raise ValueError(f"SHA-256 check failed for {item.name}")
            print(f"Checksum mismatch for {item.name}. Restarting.", file=sys.stderr)
            continue
        action = f"Resuming at byte {size}" if size else "Downloading"
        print(f"{action}  {item.name}", flush=True)
        try:
            receive(item, partial, args.timeout)
        except (URLError, HTTPException, ConnectionError, TimeoutError, IncompleteTransfer) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (408, 429, 500, 502, 503, 504):
                raise
            errors += 1
            if errors > args.retries:
                raise
            print(f"Retry {errors} of {args.retries} for {item.name} ({exc})", file=sys.stderr)
            time.sleep(min(2 ** (errors - 1), 20))


def main():
    parser = argparse.ArgumentParser(description="Download and verify the CyberClear benchmark.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Directory for dataset files")
    parser.add_argument("--metadata-only", action="store_true", help="Use only dataset.jsonl")
    parser.add_argument("--verify-only", action="store_true", help="Check local files without a network request")
    parser.add_argument("--timeout", type=int, default=90, help="Socket timeout in seconds")
    parser.add_argument("--retries", type=int, default=3, help="Retries per file")
    args = parser.parse_args()
    if args.timeout <= 0 or args.retries < 0:
        parser.error("Timeout must be positive and retries must be nonnegative.")
    directory = args.output.expanduser().resolve()
    if directory.is_relative_to((ROOT / "docs").resolve()):
        parser.error("Use a data directory outside the public website folder.")
    try:
        if not args.verify_only:
            directory.mkdir(parents=True, exist_ok=True)
        for item in ((INDEX,) if args.metadata_only else (INDEX, SAMPLES)):
            acquire(item, directory, args)
    except (OSError, ValueError, HTTPException, IncompleteTransfer) as exc:
        parser.exit(1, f"Dataset error: {exc}\n")
    except KeyboardInterrupt:
        parser.exit(130, "\nTransfer interrupted. Run the same command to resume.\n")


if __name__ == "__main__":
    main()
