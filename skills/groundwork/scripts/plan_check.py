#!/usr/bin/env python3
# Groundwork 1.0.0.0 | Python 3.10+ standard library
"""Check a plan file before any branch is built. Read-only.

  python plan_check.py PLAN.md              # is the plan complete?
  python plan_check.py PLAN.md --ready B2   # may branch B2 start? (every prerequisite ticked)
  python plan_check.py PLAN.md --capture DIR   # a passing plan's research, written to DIR for the notes to keep
  python plan_check.py PLAN.md --legacy     # a plan written before 0.1.2.0 (four-field prior-art rows)
  python plan_check.py PLAN.md --pre-evidence   # a plan written before 0.1.3.0 (no ## Evidence rows)
  python plan_check.py PLAN.md --root DIR --strict-evidence   # where file sources live; fail a quote not checkable here

Exit 0: passes. 1: a finding (the plan or branch is not ready). 2: could not run.
Always ends in one RESULT: line. Never edits the plan.
"""
import os
import re
import sys

SECTIONS = ("Goal", "Prior art", "Branches", "Review log")
FIELDS = ("Prerequisites", "Method", "Resources", "Check", "Owner")
# A version or a date: 2026-10-23, 2026-10, v1.2, 3.13, @abc1234
VERSION = re.compile(r"\b\d{4}-\d{2}(-\d{2})?\b|\bv?\d+\.\d+|@[0-9a-f]{7,}\b")
# A source: a URL, a repo path, owner/repo, or a standard's identifier
# Work that makes media: such a plan also inventories what already exists before anything is made.
MEDIA = re.compile(r"\b(textur\w+|sprites?|animat\w+|rigg?(?:ing|ed|s)?|mesh(?:es)?|spell effects?|vfx|"
                   r"particle effects?|shaders?|3d models?|sound effects?|sfx|voice lines?|blender|armou?r|"
                   r"weapons?|game assets?|art assets?|concept art|illustrations?|icon sets?)\b", re.I)
SOURCE = re.compile(r"https?://|[\w.-]+/[\w./-]+|\b[A-Z]{2,}[ -]?\d+")


def split_sections(text):
    out, name = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            name = m.group(1)
            out[name] = []
        elif name:
            out[name].append(line)
    return out


def parse_branches(lines):
    branches, cur, field = {}, None, None
    for line in lines:
        m = re.match(r"^###\s+(B\d+)\b(.*)$", line)
        if m:
            cur = m.group(1)
            branches[cur] = {"title": m.group(2).strip(), "fields": {}, "prereqs": []}
            field = None
            continue
        if cur is None:
            continue
        f = re.match(r"^- (\w[\w ]*?):\s*(.*)$", line)
        if f and f.group(1) in FIELDS + ("Status",):
            field = f.group(1)
            branches[cur]["fields"][field] = f.group(2).strip()
            continue
        p = re.match(r"^\s+- \[( |x|X)\]\s*(.+)$", line)
        if p and field == "Prerequisites":
            branches[cur]["prereqs"].append((p.group(1).lower() == "x", p.group(2).strip()))
    return branches


def check(text, legacy=False, evidence=True, root=".", strict=False):
    errors = []
    sec = split_sections(text)
    for s in SECTIONS:
        if s not in sec:
            errors.append(f"E1 missing section: ## {s}")
    goal = "\n".join(sec.get("Goal", []))
    if "Goal" in sec and not re.search(r"^Bar:\s*\S", goal, re.M):
        errors.append("E2 Goal has no 'Bar:' line (how a finished result is checked)")
    if "Goal" in sec and not legacy and not re.search(r"^Reuse:\s*(skill\b.*\S|none:\s*\S)", goal, re.M):
        errors.append("E15 Goal has no 'Reuse:' line: 'skill <working name>: what it would do again' when this "
                      "workflow will recur, or 'none: why' (a skill's final name is the user's pick)")
    ids = set()
    rows = [l for l in sec.get("Prior art", []) if l.startswith("- ")]
    if "Prior art" in sec and not rows:
        errors.append("E3 Prior art is empty: research what already reaches the best result first")
    want = 4 if legacy else 5
    for row in rows:
        if re.match(r"^- Own notes:\s*\S", row):
            continue
        m = re.match(r"^- (P\d+):\s*(.+)$", row)
        parts = [x.strip() for x in m.group(2).split("|")] if m else []
        if len(parts) != want or not all(parts):
            errors.append("E3 prior-art row needs 'P<n>: what | source | version or date | "
                          + ("" if legacy else "read or summary | adopt, adapt or skip: why")
                          + ("what we take" if legacy else "") + f"': {row}")
            continue
        ids.add(m.group(1))
        if not SOURCE.search(parts[1]):
            errors.append(f"E4 {m.group(1)} has no checkable source (URL, path, owner/repo, standard id)")
        if not VERSION.search(parts[2]):
            errors.append(f"E4 {m.group(1)} has no version or date, so nobody can tell it is the latest")
        if legacy:
            continue
        v = re.match(r"(adopt|adapt|skip):\s*\S", parts[4])
        if parts[3] not in ("read", "summary"):
            errors.append(f"E12 {m.group(1)} does not say whether the source was read or only summarized")
        if not v:
            errors.append(f"E12 {m.group(1)} has no verdict (adopt, adapt or skip, with the reason)")
        elif v.group(1) != "skip" and parts[3] == "summary":
            errors.append(f"E12 {m.group(1)} is built on ({v.group(1)}) but was only summarized: open the source "
                          "before building on it")
    if rows and not legacy and not any(re.match(r"^- Own notes:", r) or re.search(r"\|[^|]*\b(knowledge|wiki|notes)/[^|]*\|", r)
                                       for r in rows):
        errors.append("E13 no row asks what is already known: a row whose source is the user's notes "
                      "(knowledge/..., wiki/..., notes/...), or '- Own notes: none kept on this machine'")
    body = goal + "\n" + "\n".join(sec.get("Branches", []))
    if not legacy and MEDIA.search(body):
        arows = [l for l in sec.get("Existing assets", []) if l.startswith("- ")]
        if not arows:
            errors.append("E14 this plan makes media but has no '## Existing assets' rows: existing assets and "
                          "references (in the product and from real life) are found before anything is made")
        for row in arows:
            m = re.match(r"^- (A\d+):\s*(.+)$", row)
            parts = [x.strip() for x in m.group(2).split("|")] if m else []
            if len(parts) != 4 or not all(parts):
                errors.append(f"E14 assets row needs 'A<n>: what | where | license | use, reference or skip: why': {row}")
                continue
            v = re.match(r"(use|reference|skip):\s*\S", parts[3])
            if not v:
                errors.append(f"E14 {m.group(1)} has no verdict (use, reference or skip, with the reason)")
            elif v.group(1) == "use" and re.fullmatch(r"(unknown|none|n/a|\?|-)", parts[2], re.I):
                errors.append(f"E14 {m.group(1)} is to be used but names no license")
    branches = parse_branches(sec.get("Branches", []))
    if "Branches" in sec and not branches:
        errors.append("E5 no branches (### B1 ...)")
    log = "\n".join(sec.get("Review log", []))
    for bid, b in branches.items():
        for f in FIELDS:
            if not b["fields"].get(f) and not (f == "Prerequisites" and b["prereqs"]):
                errors.append(f"E6 {bid} has no '{f}:'")
        if not b["prereqs"]:
            errors.append(f"E8 {bid} lists no prerequisite items (- [ ] ...)")
        cited = set(re.findall(r"\bP\d+\b", b["fields"].get("Method", "")))
        if b["fields"].get("Method") and not (cited & ids):
            errors.append(f"E7 {bid} Method cites no prior-art row (P<n>)")
        if b["fields"].get("Status", "").lower().startswith("done") and not re.search(rf"\b{bid}\b", log):
            errors.append(f"E9 {bid} is done but the Review log never reviewed it")
    if evidence and not legacy and "Prior art" in sec:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import research_evidence
        findings, notes = research_evidence.verify(text, None, root, strict)
        errors += ["E16 " + f for f in findings]
        for n in notes:
            print("NOTE " + n)
    return errors, branches


def capture(text):
    """The plan's research as a note for the user's knowledge store: what was found, with each verdict."""
    sec = split_sections(text)
    title = re.search(r"^# Plan:\s*(.+)$", text, re.M)
    out = [f"# Research for: {title.group(1).strip() if title else 'a plan'}", ""]
    for name in ("Prior art", "Evidence", "Existing assets"):
        rows = [l for l in sec.get(name, []) if l.startswith("- ")]
        if rows:
            out += [f"## {name}", ""] + rows + [""]
    reuse = re.search(r"^Reuse:\s*(.+)$", "\n".join(sec.get("Goal", [])), re.M)
    if reuse:
        out += ["## Reuse", "", reuse.group(1), ""]
    return "\n".join(out)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        print("RESULT: ERROR no plan file given")
        return 2
    try:
        text = open(argv[1], encoding="utf-8").read()
    except OSError as e:
        print(f"RESULT: ERROR cannot read {argv[1]}: {e}")
        return 2
    root = argv[argv.index("--root") + 1] if "--root" in argv and argv.index("--root") + 1 < len(argv) else os.path.dirname(os.path.abspath(argv[1]))
    errors, branches = check(text, legacy="--legacy" in argv, evidence="--pre-evidence" not in argv, root=root,
                             strict="--strict-evidence" in argv)
    ready = None
    if "--ready" in argv:
        i = argv.index("--ready")
        ready = argv[i + 1] if i + 1 < len(argv) else ""
        b = branches.get(ready)
        if b is None:
            errors.append(f"E10 no branch named {ready!r}")
        else:
            for done, item in b["prereqs"]:
                if not done:
                    errors.append(f"E11 {ready} prerequisite open: {item}")
    if "--capture" in argv and not errors:
        import time
        i = argv.index("--capture")
        d = os.path.expanduser(argv[i + 1]) if i + 1 < len(argv) else ""
        try:
            os.makedirs(d, exist_ok=True)
            name = time.strftime("%Y-%m-%d") + "-research-" + re.sub(r"[^a-z0-9]+", "-", os.path.basename(argv[1]).lower()).strip("-") + ".md"
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(capture(text))
            print(f"CAPTURE: {name} written for the notes to keep")
        except OSError as e:
            print(f"RESULT: ERROR cannot write the capture: {e}")
            return 2
    for e in errors:
        print(e)
    what = f"branch {ready}" if ready else "plan"
    if errors:
        print(f"RESULT: FAIL {what} not ready, {len(errors)} finding(s)")
        return 1
    print(f"RESULT: PASS {what} ready ({len(branches)} branch(es))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
