# -*- coding: utf-8 -*-
"""Measure instruction files that load on every turn.

WHAT: prints an on/off token estimate for .mdc, CLAUDE.md, and AGENTS.md,
and flags an always-on file over the cap and files with identical text.
WHEN: before and after a Leanload pass. Pass the folders and
files to measure. With no arguments, measures ~/.cursor/rules.
RETURNS: exit 0 and a table. Exit 1 when --fail-over N and an always-on
file exceeds N tokens. Tokens are characters divided by 4.
NEVER: edits, deletes, or moves a file. Does not decide a rule is unused.
"""
from __future__ import annotations

import argparse
import os
import sys

SKIP = {".git", "node_modules", "__pycache__", ".claude", "worktrees", "rollback"}
CAP = 1500


def tokens(text: str) -> int:
    return len(text) // 4


def always_on(path: str, text: str) -> bool:
    name = os.path.basename(path).lower()
    if name in ("claude.md", "agents.md"):
        return True
    if not path.lower().endswith(".mdc"):
        return False
    if not text.lstrip().startswith("---"):
        return False
    end = text.find("\n---", 3)
    if end < 0:
        return False
    head = text[:end]
    return "alwaysApply: true" in head or "alwaysApply:true" in head.replace(" ", "")


def collect(paths: list[str]) -> list[str]:
    found = []
    for raw in paths:
        if os.path.isfile(raw):
            found.append(raw)
            continue
        if not os.path.isdir(raw):
            print("MISSING", raw)
            continue
        for dirpath, dirs, files in os.walk(raw):
            dirs[:] = [d for d in dirs if d not in SKIP]
            for fn in files:
                low = fn.lower()
                if low.endswith(".mdc") or low in ("claude.md", "agents.md"):
                    found.append(os.path.join(dirpath, fn))
    return found


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Measure always-on instruction load.")
    ap.add_argument("paths", nargs="*", help="files or folders")
    ap.add_argument("--fail-over", type=int, default=0,
                    help="exit 1 if an always-on file exceeds this many tokens")
    args = ap.parse_args(argv)
    paths = args.paths or [os.path.join(os.path.expanduser("~"), ".cursor", "rules")]
    rows = []
    texts = {}
    for path in collect(paths):
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print("UNREADABLE", path, e)
            continue
        on = always_on(path, text)
        rows.append((on, tokens(text), path, text))
        texts.setdefault(text, []).append(path)
    rows.sort(key=lambda r: (not r[0], -r[1], r[2]))
    always = 0
    over = []
    for on, n, path, _text in rows:
        mark = "ON " if on else "off"
        print(f"{mark} {n:6d} tok  {path}")
        if on:
            always += n
            if n > CAP:
                over.append((n, path))
    print(f"ALWAYS {always} tok  files {sum(1 for on, *_ in rows if on)}")
    for n, path in over:
        print(f"FLAG essay-on-every-turn {n} tok  {path}")
    for text, group in texts.items():
        if len(group) < 2 or not text.strip():
            continue
        print("FLAG identical")
        for path in group:
            print(f"  {path}")
    if args.fail_over and any(n > args.fail_over for n, _p in ((r[1], r[2]) for r in rows if r[0])):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
