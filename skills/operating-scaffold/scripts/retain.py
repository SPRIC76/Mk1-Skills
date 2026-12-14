# -*- coding: utf-8 -*-
"""WHAT: check that a resource row keeps an original and a layered reading,
and say whether a repeating step should be built as an invocable now.
WHEN: operating-scaffold runs it before that pass is called done.
RETURNS: RESULT: ok, RESULT: BUILD, or RESULT: HOLD on exit 0; RESULT: FAIL
and exit 1 when a required field is missing. A HOLD names the criterion that
said no. It writes nothing.
NEVER: edits the resource log, sends anything off the machine, or treats a
blank field as present.
"""
import argparse
import sys

YES = ("yes", "y", "true", "1")
FLAGS = ("repeating", "portable", "beats", "free", "scaffolding")


def result(code, line):
    print(line)
    return code


def row(args):
    if not (args.original or "").strip() or not (args.layered or "").strip():
        return result(1, "RESULT: FAIL a row needs both the original and the layered reading")
    return result(0, "RESULT: ok original and layered reading are both present")


def qualify(args):
    missing = [name for name in FLAGS if getattr(args, name) is None]
    if missing:
        return result(1, "RESULT: FAIL missing " + ", ".join(missing))
    held = [name for name in FLAGS if str(getattr(args, name)).strip().lower() not in YES]
    if held:
        return result(0, "RESULT: HOLD " + ", ".join(held))
    return result(0, "RESULT: BUILD every criterion is yes")


def main(argv=None):
    p = argparse.ArgumentParser(prog="retain")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("row")
    r.add_argument("--original", default="")
    r.add_argument("--layered", default="")
    r.set_defaults(fn=row)
    q = sub.add_parser("qualify")
    for name in FLAGS:
        q.add_argument("--" + name, default=None)
    q.set_defaults(fn=qualify)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
