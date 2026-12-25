#!/usr/bin/env python3
"""Check a fetched checkpoint file against its frozen size and SHA-256.

The caller must obtain this file from an authorized durable destination.
This checker neither authenticates that destination nor performs an upload.
"""
import argparse
import hashlib
import hmac
import re
import stat
from pathlib import Path


def check_checkpoint(path: Path, expected_sha: str, expected_size: int):
    if not isinstance(expected_sha, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha):
        return "invalid frozen SHA-256"
    if not isinstance(expected_size, int) or isinstance(expected_size, bool) or expected_size < 0:
        return "invalid frozen length"
    try:
        if not stat.S_ISREG(path.lstat().st_mode):
            return "checkpoint is not a regular file"
        h = hashlib.sha256()
        size = 0
        with path.open("rb") as f:
            for part in iter(lambda: f.read(1024 * 1024), b""):
                size += len(part)
                h.update(part)
        if size != expected_size:
            return "restored length does not match"
        if not hmac.compare_digest(h.hexdigest(), expected_sha.lower()):
            return "restored SHA-256 does not match"
    except OSError:
        return "checkpoint missing or unreadable"
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path, help="file restored from the destination")
    p.add_argument("expected_sha")
    p.add_argument("expected_size", type=int)
    a = p.parse_args()
    error = check_checkpoint(a.path, a.expected_sha, a.expected_size)
    if error:
        print(error)
        return 2
    print("restored bytes match frozen size and SHA-256")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
