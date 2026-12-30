# Version 1.1.0 | Deps: Python 3.8+ standard library | Parent: verifox | Path: verifox/scripts | Filename: prove_fail.py
"""Prove a test can fail: run it against the code as it was before your change.

Two steps, one command each. Before you change anything:

    python scripts/prove_fail.py snapshot            # copies the folder aside

After your change, with the test that should catch the bug:

    python scripts/prove_fail.py check --test "python -m pytest -q test_x.py"

`check` copies your CURRENT test files into the snapshot (the old code), runs the
test command there and expects it to FAIL, then runs it here and expects it to
PASS. In a git repository with uncommitted changes, --git does the same without
a snapshot: it stashes the non-test changes, runs, and restores them.

Test files are any file whose name starts with test_ or ends with _test.py,
.test.js, .test.ts or .spec.js/.spec.ts, or that sits under a tests/ folder;
--tests GLOB adds more.

Ends with one RESULT: line. Exit 0: failed before and passes now (proven).
Exit 1: a finding (passed before too, or fails now). Exit 2: could not run.
Never writes outside the folder: the snapshot is .prove_fail_snapshot/ inside it
(dot-folders are skipped by pytest and git status shows it as untracked), and
`check` removes it when done unless --keep. --store DIR puts it elsewhere.
"""
import argparse
import fnmatch
import os
import shutil
import subprocess
import sys

SNAP = ".prove_fail_snapshot"
SKIP = {SNAP, ".git", "node_modules", "__pycache__", ".pytest_cache", ".venv", "venv", "dist-snapshot"}
TEST_GLOBS = ["test_*", "*_test.py", "*.test.js", "*.test.ts", "*.spec.js", "*.spec.ts", "conftest.py"]


def result(code, msg):
    print(f"RESULT: {msg}")
    sys.exit(code)


STORE = None
KEEP = False


def snap_dir(root):
    return os.path.abspath(STORE) if STORE else os.path.join(root, SNAP)


def is_test(rel, extra):
    parts = rel.replace("\\", "/").split("/")
    if "tests" in parts[:-1] or "test" in parts[:-1]:
        return True
    name = parts[-1]
    return any(fnmatch.fnmatch(name, g) for g in TEST_GLOBS + extra)


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP]
        for f in files:
            full = os.path.join(d, f)
            yield os.path.relpath(full, root)


def run(cmd, cwd):
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
    return p.returncode, tail


def do_snapshot(root):
    dst = snap_dir(root)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(root, dst, ignore=shutil.ignore_patterns(*SKIP))
    result(0, f"snapshot of {root} taken at {dst}; change the code, then run check")


def do_check(root, test, extra, use_git):
    if use_git:
        return git_check(root, test, extra)
    snap = snap_dir(root)
    if not os.path.isdir(snap):
        result(2, "no snapshot: run 'snapshot' before changing code, or use --git in a repo with uncommitted changes")
    copied = 0
    for rel in walk(root):
        if is_test(rel, extra):
            dst = os.path.join(snap, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(root, rel), dst)
            copied += 1
    try:
        return judge(test, snap, root, f"{copied} test files copied onto the snapshot")
    finally:
        if not KEEP:
            shutil.rmtree(snap, ignore_errors=True)


def git_check(root, test, extra):
    st = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True)
    if st.returncode != 0:
        result(2, "--git given but this is not a git repository")
    changed = [l[3:] for l in st.stdout.splitlines() if l[:2].strip() in ("M", "MM", "AM")]
    code = [c for c in changed if not is_test(c, extra)]
    if not code:
        result(2, "no uncommitted non-test changes to set aside")
    s = subprocess.run(["git", "stash", "push", "--"] + code, cwd=root, capture_output=True, text=True)
    if s.returncode != 0:
        result(2, f"git stash failed: {s.stderr.strip()}")
    try:
        before, btail = run(test, root)
    finally:
        subprocess.run(["git", "stash", "pop"], cwd=root, capture_output=True, text=True)
    after, atail = run(test, root)
    return verdict(before, btail, after, atail, f"{len(code)} changed code files set aside with git stash")


def judge(test, snap, root, note):
    before, btail = run(test, snap)
    after, atail = run(test, root)
    return verdict(before, btail, after, atail, note)


def verdict(before, btail, after, atail, note):
    print(f"before your change: exit {before}  | " + " / ".join(btail))
    print(f"after your change:  exit {after}  | " + " / ".join(atail))
    print(f"({note})")
    if before == 0 and after == 0:
        result(1, "NOT PROVEN: the test passes on the old code too, so it does not catch the bug")
    if after != 0:
        result(1, "FAILS NOW: the test fails on your changed code")
    result(0, "PROVEN: the test fails on the old code and passes on yours")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["snapshot", "check"])
    ap.add_argument("--root", default=".")
    ap.add_argument("--test", help="the test command, quoted")
    ap.add_argument("--tests", action="append", default=[], help="extra test-file glob")
    ap.add_argument("--git", action="store_true", help="use git stash instead of a snapshot")
    ap.add_argument("--store", help="keep the snapshot in this folder instead of .prove_fail_snapshot/")
    ap.add_argument("--keep", action="store_true", help="do not remove the snapshot after check")
    a = ap.parse_args()
    global STORE, KEEP
    STORE, KEEP = a.store, a.keep
    root = os.path.abspath(a.root)
    try:
        if a.action == "snapshot":
            do_snapshot(root)
        if not a.test:
            result(2, "check needs --test \"<command>\"")
        do_check(root, a.test, a.tests, a.git)
    except SystemExit:
        raise
    except Exception as e:  # any crash still ends in a RESULT line
        result(2, f"could not run: {e}")


if __name__ == "__main__":
    main()
