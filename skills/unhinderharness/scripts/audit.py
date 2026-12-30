# -*- coding: utf-8 -*-
# Version 0.1.0.0 | Deps: python 3.9+ stdlib only; each stage's own skill, optional | Parent: unhinderharness/SKILL.md | Path: unhinderharness/scripts | Filename: audit.py | Created: 2026-12-08 18:46 ET
"""Runs a whole-platform audit end to end: every stage in stages.json, one report, one RESULT line.

WHAT: for each stage, finds the skill that covers it in the skills home, runs that skill's own
read-only script against the project, and keeps its last RESULT line. A stage with no script is
listed as READ BY HAND with the page to work from. A stage whose skill is not installed is listed
as NOT RUN, so a gap in coverage is visible instead of silent.
WHEN: a full audit of an agent setup, on request or on a schedule; --only for one stage.
RETURNS: a report on stdout (or --out FILE as Markdown) ending in
  RESULT: <OK|FLAGGED> ran=N flagged=N not_run=N by_hand=N seconds=N
Exit 0; exit 1 only with --fail-on-flag when a stage flagged or a stage's script crashed.
NEVER: edits the project, installs a skill, or judges a finding. Each stage's script is read-only
by its own contract; this runner adds no write of its own beyond --out. Every stage is given the
time limit in seconds (--stage-seconds, default 300) and is stopped at it.
"""
from __future__ import annotations

import argparse, datetime, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {".git", "node_modules", "__pycache__", "_archive", "_drafts", "archive", "retired", "worktrees", "rollback"}


def last_line(text):
    lines = [l for l in text.strip().splitlines() if l.strip()]
    for l in reversed(lines):
        if l.lstrip().startswith("RESULT"):
            return l.strip()
    return lines[-1].strip() if lines else "(no output)"


def each_dirs(root, name, cap=300):
    out = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP]
        if name in fs:
            out.append(d)
            if len(out) >= cap:
                break
    return sorted(out)


def run_stage(st, root, skills, limit):
    home = os.path.join(skills, st["skill"])
    if not os.path.isdir(home):
        return "NOT RUN", "skill '%s' is not in %s" % (st["skill"], skills)
    if "script" not in st:
        return "BY HAND", "read %s" % os.path.join(home, *st.get("read", ["SKILL.md"]))
    script = os.path.join(home, "scripts", st["script"])
    if not os.path.isfile(script):
        return "NOT RUN", "%s has no %s" % (st["skill"], st["script"])
    if st.get("needs") and not os.path.exists(os.path.join(root, st["needs"])):
        return "NOT RUN", "the project has no %s, which this stage needs" % st["needs"]
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
    targets = each_dirs(root, st["each"]) if st.get("each") else [root]
    if not targets:
        return "NOT RUN", "no %s under the project" % st["each"]
    flagged, lines, deadline = 0, [], time.time() + limit
    for t in targets:
        left = deadline - time.time()
        if left <= 0:
            return "STOPPED", "time limit of %d s reached after %d of %d; %d flagged" % (limit, len(lines), len(targets), flagged)
        args = [a.format(root=root, skills=skills, since=since, dir=t) for a in st.get("args", [])]
        try:
            p = subprocess.run([sys.executable, script, *args], capture_output=True, text=True, timeout=left, cwd=root)
        except subprocess.TimeoutExpired:
            return "STOPPED", "time limit of %d s reached" % limit
        tail = last_line(p.stdout or p.stderr)
        if "Traceback (most recent call last)" in (p.stderr or ""):
            return "CRASHED", last_line(p.stderr)
        hit = p.returncode != 0 or bool(re.search(st.get("flag", "FAIL"), (p.stdout or "") + (p.stderr or "")))
        flagged += hit
        lines.append(tail)
    if st.get("each"):
        return ("FLAGGED" if flagged else "OK"), "%d of %d flagged" % (flagged, len(targets))
    return ("FLAGGED" if flagged else "OK"), lines[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run every stage of a whole-platform audit (read-only).")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--skills-home", default=os.path.dirname(os.path.dirname(HERE)), help="folder holding the skills (default: beside this skill)")
    ap.add_argument("--stages", default=os.path.join(HERE, "stages.json"))
    ap.add_argument("--only", action="append", help="run just this stage id (repeatable)")
    ap.add_argument("--stage-seconds", type=int, default=300)
    ap.add_argument("--out", help="also write the report here as Markdown")
    ap.add_argument("--fail-on-flag", action="store_true")
    a = ap.parse_args(argv)
    root, skills = os.path.abspath(a.root), os.path.abspath(a.skills_home)
    try:
        stages = json.load(open(a.stages, encoding="utf-8"))["stages"]
    except (OSError, ValueError, KeyError) as e:
        print("RESULT: FAIL the stage list could not be read (%s): %s" % (a.stages, e))
        return 1
    if a.only:
        unknown = [o for o in a.only if o not in {s["id"] for s in stages}]
        if unknown:
            print("RESULT: FAIL no stage named %s; stages: %s" % (", ".join(unknown), ", ".join(s["id"] for s in stages)))
            return 1
        stages = [s for s in stages if s["id"] in a.only]
    t0, rows = time.time(), []
    print("Whole-platform audit of %s; %d stage(s), each stopped at %d s" % (root, len(stages), a.stage_seconds))
    for st in stages:
        state, note = run_stage(st, root, skills, a.stage_seconds)
        rows.append((st["id"], state, st["skill"], st["aspect"], note))
        print("%-13s %-8s %s" % (st["id"], state, note[:200]))
    n = lambda s: sum(1 for r in rows if r[1] == s)
    bad = n("FLAGGED") + n("CRASHED") + n("STOPPED")
    result = "RESULT: %s ran=%d flagged=%d not_run=%d by_hand=%d seconds=%d" % (
        "FLAGGED" if bad else "OK", n("OK") + n("FLAGGED"), bad, n("NOT RUN"), n("BY HAND"), time.time() - t0)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write("# Whole-platform audit\n\nProject: `%s`\n\n| Stage | State | Skill | What it covers | Result |\n|---|---|---|---|---|\n" % root)
            for r in rows:
                f.write("| %s | %s | %s | %s | %s |\n" % (r[0], r[1], r[2], r[3], r[4].replace("|", "/")))
            f.write("\n%s\n" % result)
    print(result)
    return 1 if (bad and a.fail_on_flag) else 0


if __name__ == "__main__":
    sys.exit(main())
