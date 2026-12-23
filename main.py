#!/usr/bin/env python3
"""midek: Reads every IPv4 and IPv6 address and CIDR block in an allowlist and reports each one that repeats or overlaps an earlier entry.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import ipaddress
import re

TOKEN = re.compile(r"(?<![\w:.])(\d{1,3}(?:\.\d{1,3}){3}(?![\d.])|[0-9A-Fa-f]*:[0-9A-Fa-f:.]*:[0-9A-Fa-f:.]*)(/\d{1,3})?")


def _tokens(text):
    """Yield (line, token) for each IPv4 or IPv6 address or range, skipping # comments."""
    for n, raw in enumerate(text.splitlines(), 1):
        for m in TOKEN.finditer(raw.split("#", 1)[0]):
            addr = m.group(1).rstrip(".")
            if addr.endswith(":") and not addr.endswith("::"):
                addr = addr[:-1]
            if addr.count(":") == 1:
                continue
            yield n, addr + (m.group(2) or "")


def check(text, base="."):
    """Return (line, message) for entries that repeat or overlap an earlier one."""
    out, seen = [], []
    for n, tok in _tokens(text):
        try:
            net = ipaddress.ip_network(tok, strict=False)
        except ValueError:
            continue
        for m, other, otok in seen:
            if other.version != net.version:
                continue
            if net == other:
                out.append((n, f"{tok} repeats {otok} from line {m}"))
            elif net.subnet_of(other):
                out.append((n, f"{tok} is inside {otok} from line {m}"))
            elif net.supernet_of(other):
                out.append((n, f"{tok} contains {otok} from line {m}"))
            else:
                continue
            break
        seen.append((n, net, tok))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="midek", description="Reads every IPv4 and IPv6 address and CIDR block in an allowlist and reports each one that repeats or overlaps an earlier entry.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            raw = sys.stdin.buffer.read() if path == "-" else open(path, "rb").read()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"midek: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
