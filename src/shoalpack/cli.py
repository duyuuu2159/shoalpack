"""Command-line interface: all progress data goes to stdout as UTF-8 JSON."""

import argparse
import json
from pathlib import Path
import sys

from .demo import demo
from .bundle import BundleError, build, compare, snapshot, verify


def parser():
    p = argparse.ArgumentParser(prog="shoalpack", description="Portable multi-project source handoffs")
    commands = p.add_subparsers(dest="cmd", required=True)
    sample = commands.add_parser("demo", help="Pack two included, runnable Python projects (no Git needed)")
    sample.add_argument("-o", "--output", required=True, type=Path)
    take = commands.add_parser("take", help="Archive a trusted local repository's committed HEAD")
    take.add_argument("directory", type=Path)
    take.add_argument("--name", help="Single portable folder name (defaults to the directory name)")
    take.add_argument("-o", "--output", required=True, type=Path)
    pack = commands.add_parser("pack", help="Merge prefixed Git ZIPs, preserving source bytes")
    pack.add_argument("inputs", type=Path, nargs="+")
    pack.add_argument("-o", "--output", required=True, type=Path)
    pack.add_argument("--title", default="Source collection")
    check = commands.add_parser("verify", help="Validate paths, checksums, index and project metadata")
    check.add_argument("archive", type=Path)
    check.add_argument("--expect", help="External SHA-256 of the entire collection")
    diff = commands.add_parser("diff", help="Compare two verified collections")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.cmd == "demo":
            result = demo(args.output)
        elif args.cmd == "take":
            result = snapshot(args.directory, args.output, args.name or args.directory.resolve().name)
        elif args.cmd == "pack":
            result = build(args.inputs, args.output, args.title)
        elif args.cmd == "diff":
            result = compare(args.before, args.after)
        else:
            result = verify(args.archive, args.expect)
    except (OSError, BundleError, UnicodeError) as exc:
        print(f"shoalpack: {exc}", file=sys.stderr)
        return 2
    data = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
    sys.stdout.buffer.write(data)
    return 1 if args.cmd == "diff" and any(result.values()) else 0
