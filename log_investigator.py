#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable, TextIO, Tuple, Optional

UUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
HEX_RE = re.compile(r"\b0x[0-9a-fA-F]+\b|\b[0-9a-fA-F]{16,}\b")
NUM_RE = re.compile(r"\b\d+\b")

# Типичный формат journalctl по умолчанию:
# "Feb  3 06:00:00 host service[123]: message..."
JOURNAL_RE = re.compile(
    r"^(?P<ts>[A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<host>\S+)\s+"
    r"(?P<svc>[^:\[]+)(?:\[(?P<pid>\d+)\])?:\s+"
    r"(?P<msg>.*)$"
)


def normalize(text: str) -> str:
    """Убираем динамику, чтобы одинаковые события считались одним ключом."""
    s = text.strip()
    s = UUID_RE.sub("<uuid>", s)
    s = IP_RE.sub("<ip>", s)
    s = HEX_RE.sub("<hex>", s)
    s = NUM_RE.sub("<num>", s)
    s = re.sub(r"\s+", " ", s)
    return s


def iter_lines(stream: TextIO) -> Iterable[str]:
    for line in stream:
        yield line.rstrip("\n")


def open_input(path: str) -> TextIO:
    """'-' = stdin, иначе файл."""
    if path == "-":
        return sys.stdin
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(str(p))
    return p.open("r", encoding="utf-8", errors="replace")


def parse_journal_line(line: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Возвращает (service, message) если строка похожа на journalctl format,
    иначе (None, None).
    """
    m = JOURNAL_RE.match(line)
    if not m:
        return None, None
    svc = (m.group("svc") or "").strip()
    msg = (m.group("msg") or "").strip()
    return svc or None, msg or None


def make_key(line: str, key_mode: str, no_normalize: bool) -> str:
    svc, msg = parse_journal_line(line)

    if key_mode == "line":
        base = line
    elif key_mode == "msg":
        base = msg if msg is not None else line
    elif key_mode == "svc":
        base = svc if svc is not None else "unknown_service"
    elif key_mode == "svcmsg":
        if svc is not None and msg is not None:
            base = f"{svc}: {msg}"
        elif svc is not None:
            base = svc
        else:
            base = line
    else:
        base = line

    return base if no_normalize else normalize(base)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Log Investigator: filters + top frequent events (v0.3)"
    )
    parser.add_argument("logfile", help="Path to log file or '-' for stdin")
    parser.add_argument("--top", type=int, default=10, help="Top N frequent events")
    parser.add_argument("--contains", help="Keep only lines containing substring")
    parser.add_argument("--exclude", help="Drop lines containing substring")
    parser.add_argument("--no-normalize", action="store_true", help="Count raw keys (no normalization)")
    parser.add_argument(
        "--key",
        choices=["line", "msg", "svc", "svcmsg"],
        default="svcmsg",
        help="How to build key for counting (default: svcmsg)",
    )
    parser.add_argument("--out", help="Write filtered lines to file (optional)")
    args = parser.parse_args()

    total = 0
    matched = 0
    counts = Counter()

    out_f = None
    if args.out:
        out_f = open(args.out, "w", encoding="utf-8")

    try:
        with open_input(args.logfile) as f:
            for line in iter_lines(f):
                total += 1

                low = line.lower()
                if args.contains and args.contains.lower() not in low:
                    continue
                if args.exclude and args.exclude.lower() in low:
                    continue

                matched += 1
                key = make_key(line, args.key, args.no_normalize)
                counts[key] += 1

                if out_f:
                    out_f.write(line + "\n")

    except FileNotFoundError as e:
        print(f"File not found: {e}", file=sys.stderr)
        return 2
    finally:
        if out_f:
            out_f.close()

    print("=== Log Investigator report ===")
    print(f"Total lines:   {total}")
    print(f"Matched lines: {matched}")
    print("")
    print(f"Top {args.top} frequent events (key={args.key}):")
    for i, (evt, cnt) in enumerate(counts.most_common(args.top), 1):
        print(f"{i:>2}. {cnt:>6}  {evt}")

    if args.out:
        print(f"\nFiltered lines saved to: {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
