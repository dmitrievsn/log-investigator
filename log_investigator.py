#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Log Investigator (MVP)")
    parser.add_argument("logfile", help="Path to log file")
    args = parser.parse_args()

    path = Path(args.logfile)
    if not path.exists():
        print(f"File not found: {path}")
        return 2

    total = 0
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for _ in f:
            total += 1

    print(f"Total lines: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
