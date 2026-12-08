# -*- coding: utf-8 -*-
# Version 0.1.0.0 | Deps: python 3.9+ stdlib only | Parent: promptaudit/SKILL.md | Path: promptaudit/scripts | Filename: harness_scan.py | Created: 2026-12-08 18:42 ET
"""First pass of a harness audit: the code that launches agents, not the text they read. Read-only.

WHAT: finds every line that starts an agent run (a headless CLI call, an SDK request, an agent
exec) and every limit set near it (a spend cap, a token cap, a turn cap, a timeout). Then asks
three questions of the project: is each limit also told to the agent in the prompt it is given;
is there an elapsed-time clock where there is a timeout; is there a way for an unattended run to
report a broken environment (a missing file, a failed credential, a tool that returned nothing).
Prints one candidate per line with file:line and ends in a RESULT line.
WHEN: the harness step of a prompt audit, and again after each change, so the count only falls.
RETURNS: exit 0 and candidates; exit 1 with --fail-over N when candidates exceed N.
NEVER: edits, runs or judges anything it reads. A candidate is a place to look, not a verdict.
"""
from __future__ import annotations

import argparse, os, re, sys

SKIP = {".git", "node_modules", "__pycache__", "worktrees", "rollback", "upstream", "archive", "retired", "dist", "build", ".venv", "venv"}
CODE = (".py", ".ps1", ".sh", ".bash", ".js", ".mjs", ".ts", ".yml", ".yaml", ".cmd", ".bat")
TEXT = (".md", ".mdc", ".txt")
LAUNCH = r"\bclaude(\.exe)?['\"]?\s+(-p|--print)\b|&\s*\$\w+\s+-p\s|\bagent exec\b|\bcodex exec\b|\bgemini\s+-p\b|messages\.create\(|responses\.create\(|chat\.completions\.create\(|\bquery\(\s*prompt="
LIMITS = [
    ("spend-cap", r"--max-budget-usd|max_budget_usd"),
    ("token-cap", r"\bmax_tokens\b|--max-tokens|max_output_tokens|task_budget"),
    ("turn-cap", r"--max-turns|max_turns"),
    ("timeout", r"--timeout\b|\btimeout\s*=|TimeoutSec|ExecutionTimeLimit|timeout-minutes"),
]
# A limit counts as shown only when text addresses the agent about it ("you have", "your", "this pass has"),
# since a README that documents the cap for people tells the agent nothing.
YOU = r"(you have|your|this (pass|run|session|job) (has|is capped|is limited|may spend|may use))[^\\n]{0,80}"
SHOWN = {
    "spend-cap": YOU + r"(\$\s?\d|budget|dollars?)",
    "token-cap": YOU + r"tokens?",
    "turn-cap": YOU + r"turns?",
    "timeout": YOU + r"(minutes?|hours?|time limit|deadline)",
}
PROBLEM = r"report[_ -]?(a )?problem|--problem\b|report_issue|report (a )?(missing|broken)|environment problem"


def files(root, exts):
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f.lower().endswith(exts):
                yield os.path.join(d, f)


def read(p):
    try:
        if os.path.getsize(p) > 2_000_000:
            return ""
        return open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def scan(root):
    out, launches = [], 0
    prompt_text = "\n".join(read(p) for p in files(root, TEXT))
    code_text = {p: read(p) for p in files(root, CODE)}
    has_problem = bool(re.search(PROBLEM, prompt_text, re.I)) or any(re.search(PROBLEM, t, re.I) for t in code_text.values())
    for p, t in sorted(code_text.items()):
        rel = os.path.relpath(p, root).replace("\\", "/")
        lines = t.splitlines()
        for n, line in enumerate(lines, 1):
            if line.lstrip().startswith(("#", "//")) or not re.search(LAUNCH, line):
                continue
            launches += 1
            near = "\n".join(lines[max(0, n - 6): n + 5])
            found = [lid for lid, rx in LIMITS if re.search(rx, near)]
            if not found:
                out.append((rel, n, "no-backstop", "an agent run starts here with no spend, token, turn or time limit nearby; keep one hard limit as a backstop"))
            for lid in found:
                if not re.search(SHOWN[lid], prompt_text, re.I):
                    out.append((rel, n, "hidden-" + lid, "this run has a " + lid + " but no prompt text in the project tells the agent about it; show the real limit and say whether to finish quickly or use it"))
            if "timeout" in found and not re.search(r"elapsed|minutes? (left|remaining)|clock", prompt_text, re.I):
                out.append((rel, n, "no-clock", "a timeout with no elapsed-time signal the agent can read; it cannot pace work it cannot time"))
    if launches and not has_problem:
        out.append((".", 0, "no-problem-report", "unattended runs start here, and nothing lets a run report a missing file, a failed credential or a tool that returned nothing"))
    return out, launches


def main(argv=None):
    ap = argparse.ArgumentParser(description="First pass of a harness audit (read-only).")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--fail-over", type=int)
    a = ap.parse_args(argv)
    found, launches = scan(os.path.abspath(a.root))
    for f, n, i, w in found:
        print(f"{f}:{n} [{i}] {w}")
    bad = a.fail_over is not None and len(found) > a.fail_over
    print(f"RESULT: {'FAIL' if bad else 'OK'} launches={launches} candidates={len(found)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
