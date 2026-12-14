#!/usr/bin/env python3
# Native fit 1.0.0.0 | Python 3.9+ standard library
"""Keep a custom agent system calibrated against what its platform does natively.

WHAT    check  <ledger.json> [--today YYYY-MM-DD]
            The original five checks, plus: every family has a factor (file, native, what moved, efficacy,
            efficiency), the four floor items are present and their wired paths exist, every live non-scaffold
            part has a discover path that exists, a scanned always-on file is in the ledger, and an id in any
            other native-fit ledger in the same folder is still in this one.
        watch  <ledger.json> [--today YYYY-MM-DD] [--log PATH]
            Cheap. Prints QUIET or MATERIAL. MATERIAL when a part was added or removed, the platform string
            changed, the always-on token total moved by the ledger's bar (1500 unless the ledger sets another),
            or a review date has passed. A smaller edit is named and left. On MATERIAL, copies the ledger into
            the rollback folder and appends one swing line.
        gate   --role R --native-covers yes|partly|no [--natives a,b] [--watch TEXT] [--review-by DATE] [--ledger L]
            Answers "may I build this mechanism?" before it exists: USE-NATIVE, BUILD or HOLD, with the reason.
        report <ledger.json>
            Markdown summary: roles, verdicts, scaffolds with their review dates, dates already due.
RETURNS One line per check and a RESULT line. check: exit 0 pass, 1 fail. watch: exit 0, RESULT QUIET or MATERIAL.
        gate: exit 0 with its decision; a missing or unknown argument exits 2. report: exit 0, or 1 when the
        ledger cannot be read.
NEVER   Decides a role. Sends a transcript off the machine. Writes a transcript. On every watch it appends one
        reading of counts. On MATERIAL it copies the ledger and the files that moved, after a cloak check.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys

ROLES = {
    "intent": "what only the operator holds: goals, taste, standing orders, the backlog",
    "verifier": "a check, eval or second pass; gains value as models get stronger",
    "bridge": "carries work across platforms, vendors or sessions no single platform spans",
    "native": "the platform's own feature, used as it ships",
    "ops": "upkeep of the runtime itself",
    "view": "a human-facing view of the system",
    "scaffold": "compensates for a model or platform gap; goes to zero as the gap closes",
}
DURABLE = ("intent", "verifier", "bridge", "ops", "view")
VERDICTS = ("keep", "keep-thin", "re-home", "sunset-candidate", "already-off")
OFF = ("retired", "auto-disabled")
STATUS = ("Verified", "Reported")
FLOOR = ("readback", "completion", "self-check", "harness")
FACTOR_KEYS = ("file", "native", "moved", "efficacy", "efficiency")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def rows(L):
    """Every classified row: family members inherit role and verdict; a member that is off is already-off."""
    out = []
    for f in L.get("families", []):
        for m in f.get("members", []):
            off = m.get("verdict") == "already-off" or m.get("lifecycle") in OFF
            out.append({"id": m["id"], "family": f.get("id"), "role": f.get("role"),
                        "verdict": "already-off" if off else (m.get("verdict") or f.get("verdict"))})
    return out


def live_scaffolds(L):
    n = sum(1 for r in rows(L) if r["role"] == "scaffold" and r["verdict"] != "already-off")
    return n + sum(1 for s in L.get("self", []) if s.get("role") == "scaffold" and s.get("verdict") != "already-off")


def holders(L):
    """Families and self rows: the places that carry role, verdict, natives, watch and review date."""
    return [dict(f, id=f.get("id") or f.get("path")) for f in L.get("families", []) + L.get("self", [])]


def expand(root, rel, ledger_path):
    rel = (rel or "").replace("/", os.sep)
    if root == "ledger":
        return os.path.join(os.path.dirname(os.path.abspath(ledger_path)), rel)
    if root == "bb":
        return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(ledger_path))), rel)
    return os.path.join(os.path.expanduser("~"), rel)


def path_list(item, ledger_path):
    root = item.get("root") or "user"
    raw = item.get("wired") if "wired" in item else item.get("path")
    if raw is None:
        return []
    if isinstance(raw, str):
        raw = [raw]
    return [expand(root, r, ledger_path) for r in raw]


def factor_faults(holders_):
    bad = []
    for h in holders_:
        f = h.get("factor")
        if not isinstance(f, dict) or any(not str(f.get(k) or "").strip() for k in FACTOR_KEYS):
            bad.append(str(h.get("id") or h.get("path") or "?"))
    return bad


def floor_faults(L, ledger_path):
    items = L.get("floor") or []
    have = {i.get("id") for i in items}
    bad = [f"floor lacks {n}" for n in FLOOR if n not in have]
    for i in items:
        if i.get("successor"):
            continue
        paths = path_list(i, ledger_path)
        if not paths:
            bad.append(f"{i.get('id')} has no wired path")
        for p in paths:
            if not os.path.exists(p):
                bad.append(f"{i.get('id')} wiring missing")
    return bad


def discover_rows(L):
    return list(L.get("discover") or [])


def discover_faults(L, ledger_path):
    bad = []
    inv = set(L.get("inventory") or [])
    listed = set()
    for row in discover_rows(L):
        i = row.get("id")
        if i not in inv:
            bad.append(f"discovered {i} is not in the inventory")
        rel = (row.get("path") or "").replace("\\", "/")
        listed.add((row.get("root") or "user", rel))
        paths = path_list({"root": row.get("root"), "path": row.get("path")}, ledger_path)
        if not paths or not os.path.exists(paths[0]):
            bad.append(f"{i} wiring missing")
    live = {r["id"] for r in rows(L) if r["verdict"] != "already-off" and r["role"] != "scaffold"}
    have = {r.get("id") for r in discover_rows(L)}
    bad += [f"{i} has no wired path" for i in sorted(live - have)]
    for spec in (L.get("watch") or {}).get("scan") or []:
        root = spec.get("root") or "user"
        base = expand(root, spec.get("dir") or "", ledger_path)
        if not os.path.isdir(base):
            continue
        for fn in sorted(os.listdir(base)):
            if spec.get("suffix") and not fn.endswith(spec["suffix"]):
                continue
            rel = "/".join(x for x in ((spec.get("dir") or "").replace("\\", "/"), fn) if x)
            path = os.path.join(base, fn)
            if spec.get("alwaysApply"):
                try:
                    head = open(path, encoding="utf-8", errors="replace").read(2500)
                except OSError:
                    continue
                if not re.search(r"(?m)^alwaysApply:\s*true\s*$", head):
                    continue
            if (root, rel) not in listed:
                bad.append(f"discovered part not in the ledger: {fn}")
    return bad


def union_faults(L, ledger_path):
    mine = set(L.get("inventory") or [])
    folder = os.path.dirname(os.path.abspath(ledger_path))
    bad = []
    try:
        names = os.listdir(folder)
    except OSError:
        return bad
    for name in names:
        if not (name.startswith("native-fit-") and name.endswith(".json")):
            continue
        other = os.path.join(folder, name)
        if os.path.abspath(other) == os.path.abspath(ledger_path):
            continue
        try:
            o = load(other)
        except (OSError, ValueError, json.JSONDecodeError):
            continue
        bad += [i for i in (o.get("inventory") or []) if i not in mine]
    return sorted(set(bad))


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:16]


def token_total(L, ledger_path):
    n = 0
    for row in discover_rows(L):
        if not row.get("tokens"):
            continue
        paths = path_list(row, ledger_path)
        if paths and os.path.isfile(paths[0]):
            with open(paths[0], encoding="utf-8", errors="replace") as f:
                n += len(f.read()) // 4
    return n


def platform_now(L):
    w = L.get("watch") or {}
    pf = w.get("platform_file")
    if pf and os.path.isfile(pf):
        with open(pf, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    try:
        import subprocess
        p = subprocess.run(["cursor", "--version"], capture_output=True, text=True, timeout=20)
        lines = [ln.strip() for ln in (p.stdout or "").splitlines() if ln.strip()]
        return lines[0] if lines else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def swing_log_path(ledger_path):
    """Beside the ledger, except a seats/ ledger writes sources/ so it is not a seat file and not a ignored log."""
    folder = os.path.dirname(os.path.abspath(ledger_path))
    if os.path.basename(folder) == "seats":
        sources = os.path.join(os.path.dirname(folder), "sources")
        if os.path.isdir(sources):
            return os.path.join(sources, "native-fit-swings.md")
    return os.path.join(folder, "native-fit-swings.md")


def rollback_dir(ledger_path):
    folder = os.path.dirname(os.path.abspath(ledger_path))
    if os.path.basename(folder) == "seats":
        d = os.path.join(folder, "mirrors", "rollback")
        if os.path.isdir(d):
            return d
    d = os.path.join(folder, "rollback")
    os.makedirs(d, exist_ok=True)
    return d


def check(args):
    L = load(args.ledger)
    today = args.today or datetime.date.today().isoformat()
    results = []

    def say(name, ok, detail=""):
        results.append(ok)
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f"  -> {detail}"))

    got = [r["id"] for r in rows(L)]
    inv = L.get("inventory")
    twice = sorted({g for g in got if got.count(g) > 1})
    if inv is None:
        say("coverage: no part classified twice (no inventory: coverage unbounded)", not twice, f"twice: {twice}")
    else:
        miss, extra = sorted(set(inv) - set(got)), sorted(set(got) - set(inv))
        say(f"coverage: every inventory part classified exactly once ({len(inv)} parts)", not (miss or extra or twice),
            f"unclassified: {miss[:10]} not in inventory: {extra[:10]} twice: {twice[:10]}")

    H = holders(L)
    bad = [f"{h['id']}: role {h.get('role')}" for h in H if h.get("role") not in ROLES]
    bad += [f"{h['id']}: verdict {h.get('verdict')}" for h in H if h.get("verdict") not in VERDICTS]
    say("roles and verdicts are known", not bad, "; ".join(bad[:10]))

    nat = L.get("native", {})
    bad = []
    for h in H:
        if h.get("role") == "scaffold":
            need = [k for k, v in (("native counterpart", h.get("natives")), ("watch", h.get("watch")),
                                   ("review date", h.get("review_by"))) if not v]
            if need:
                bad.append(f"{h['id']} lacks {', '.join(need)}")
        bad += [f"{h['id']} names unknown {x}" for x in h.get("natives") or [] if x not in nat]
    bad += [f"{k}: status {v.get('status')}" for k, v in nat.items() if v.get("status") not in STATUS]
    bad += [f"{k}: no evidence" for k, v in nat.items() if not v.get("evidence")]
    say("every scaffold names a native counterpart, a watch and a review date; every native feature carries "
        "evidence and a Verified/Reported status", not bad, "; ".join(bad[:10]))

    live, ceil = live_scaffolds(L), L.get("scaffold_ceiling")
    claimed = L.get("scaffold_live")
    ok = ceil is not None and live == ceil and (claimed is None or claimed == live)
    if ceil is None:
        why = "the ledger has no scaffold_ceiling"
    elif claimed is not None and claimed != live:
        why = f"the ledger says {claimed} live, the rows give {live}"
    elif live > ceil:
        why = f"{live} live, ceiling {ceil}: a new scaffold needs the gate first, then a deliberate ceiling raise"
    else:
        why = f"{live} live, ceiling {ceil}: lower the ceiling to {live}"
    say(f"ratchet: live scaffolds equal the ceiling ({live} live)", ok, why)

    due = sorted({f"{h['id']} ({h['review_by']})" for h in H if h.get("review_by") and h["review_by"] < today})
    top = L.get("review_by")
    if top and top < today:
        due.insert(0, f"ledger ({top})")
    say(f"no review date has passed (today {today}): re-measure against the native platform", not due,
        "; ".join(due[:10]))

    missing = factor_faults(H)
    say("every family has a factor (file, native, what moved, efficacy, efficiency)", not missing,
        "missing: " + ", ".join(missing[:10]))
    floor_bad = floor_faults(L, args.ledger)
    say("the floor is present and still wired", not floor_bad, "; ".join(floor_bad[:10]))
    disc_bad = discover_faults(L, args.ledger)
    say("every live part is wired, and every scanned part is in the ledger", not disc_bad, "; ".join(disc_bad[:10]))
    dropped = union_faults(L, args.ledger)
    say("no other machine's ledger id was dropped", not dropped, "kept elsewhere: " + ", ".join(dropped[:10]))

    print(f"RESULT: CALIBRATION {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)} checks, "
          f"{live} live scaffolds")
    return 0 if all(results) else 1


def readings_dir(ledger_path):
    folder = os.path.dirname(os.path.abspath(ledger_path))
    if os.path.basename(folder) == "seats":
        sources = os.path.join(os.path.dirname(folder), "sources")
        if os.path.isdir(sources):
            return os.path.join(sources, "native-fit-readings")
    return os.path.join(folder, "native-fit-readings")


def readings_path(ledger_path, L):
    folder = readings_dir(ledger_path)
    os.makedirs(folder, exist_ok=True)
    plat = re.sub(r"[^A-Za-z0-9]+", "-", str(L.get("platform") or "platform")).strip("-") or "platform"
    mach = re.sub(r"[^A-Za-z0-9]+", "-", str(L.get("machine") or "machine")).strip("-") or "machine"
    return os.path.join(folder, "%s-%s.md" % (plat, mach))


def last_efficacy(path):
    if not os.path.isfile(path):
        return None
    found = None
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.search(r"efficacy (\d+)", line)
        if m:
            found = int(m.group(1))
    return found


def cloak_hit(text):
    if re.search(r"\b\d{3}-\d{2}-\d{4}\b", text or ""):
        return True
    if re.search(r"\b\d{3}-\d{3}-\d{4}\b", text or ""):
        return True
    return False


def snapshot_files(ledger_path, changed_paths, stamp_dir):
    """Copy the ledger and each moved file. Refuse if a copy carries a cloak class."""
    os.makedirs(stamp_dir, exist_ok=True)
    copied = []
    for src in [ledger_path] + list(changed_paths):
        if not os.path.isfile(src):
            continue
        text = open(src, encoding="utf-8", errors="replace").read()
        if cloak_hit(text):
            return None
        dest = os.path.join(stamp_dir, os.path.basename(src))
        shutil.copy2(src, dest)
        copied.append(dest)
    return copied


def _pairs(path):
    user = assistant = ""
    saw_tool = done_after_tool = False
    done = False
    raw = open(path, encoding="utf-8", errors="replace").read()[:200000]
    todos_open = '"in_progress"' in raw and '"completed"' not in raw and ('"cancel' 'led"') not in raw  # the status word as the transcript writes it
    for line in raw.splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        role = str(obj.get("role") or "")
        body = str(obj.get("text") or obj.get("content") or "")
        if role == "user" and not user:
            user = body
        elif role == "assistant" and not assistant:
            assistant = body
        if role == "tool" or "RESULT:" in body:
            saw_tool = True
        if role == "assistant" and "done" in body.lower():
            done = True
            done_after_tool = saw_tool
    return user, assistant, todos_open, done, done_after_tool


def text_readback(user, assistant):
    words = re.findall(r"[A-Za-z]{4,}", (user or "").lower())[:8]
    opening = (assistant or "").lower()[:400]
    return bool(words) and sum(1 for w in words if w in opening) >= 2


def efficacy_score(folder):
    """Counts only. The transcript text is not returned."""
    if not folder or not os.path.isdir(folder):
        return None
    files = []
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            files.append(path)
    files = sorted(files, key=os.path.getmtime)[-20:]
    if not files:
        return None
    rb = comp = sc = 0
    method = "text"
    for i, path in enumerate(files):
        user, assistant, todos_open, done, done_after_tool = _pairs(path)
        hit = text_readback(user, assistant)
        rb += 1 if hit else 0
        comp += 0 if todos_open else 1
        sc += 1 if (not done or done_after_tool) else 0
    n = len(files)
    score = int(round(100 * (rb + comp + sc) / (3 * n)))
    return score, method, "Reported"


def append_reading(ledger_path, L, verdict, tokens, parts, scaffolds, floor_yes, efficacy):
    path = readings_path(ledger_path, L)
    eff = "efficacy %s %s %s" % efficacy if efficacy else "efficacy none"
    line = "%s | %s | %s | %s | tokens %s | parts %s | scaffolds %s | floor %s | %s | %s\n" % (
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M ET"),
        L.get("platform") or "platform", L.get("machine") or "machine",
        platform_now(L) or "-", tokens, parts, scaffolds,
        "yes" if floor_yes else "no", verdict, eff)
    with open(path, "a", encoding="utf-8") as f:
        f.write(line)
    return path


def watch(args):
    """Cheap comparison. QUIET, or MATERIAL plus one swing line and a rollback copy."""
    L = load(args.ledger)
    today = args.today or datetime.date.today().isoformat()
    w = L.get("watch") or {}
    bar = int(w.get("bar") or 1500)
    reasons = []
    top = L.get("review_by")
    if top and top < today:
        reasons.append(f"review date {top} has passed")
    for h in holders(L):
        if h.get("review_by") and h["review_by"] < today:
            reasons.append(f"{h.get('id')} review {h['review_by']} has passed")
    now_tokens = token_total(L, args.ledger)
    then_tokens = w.get("tokens")
    if then_tokens is None:
        reasons.append(f"token total unmeasured -> {now_tokens}")
    elif abs(int(now_tokens) - int(then_tokens)) >= bar:
        reasons.append(f"token total {then_tokens} -> {now_tokens}")
    now_plat = platform_now(L)
    then_plat = (w.get("platform") or "").strip()
    if now_plat and then_plat and now_plat != then_plat:
        reasons.append(f"platform {then_plat} -> {now_plat}")
    now_fp = {}
    for row in discover_rows(L):
        paths = path_list(row, args.ledger)
        if paths and os.path.isfile(paths[0]):
            now_fp[row.get("id")] = file_hash(paths[0])
        elif row.get("id"):
            reasons.append(f"part removed: {row.get('id')}")
    stored = w.get("fingerprints") or {}
    for i in sorted(set(stored) - set(now_fp)):
        if f"part removed: {i}" not in reasons:
            reasons.append(f"part removed: {i}")
    for i in sorted(set(now_fp) - set(stored)):
        reasons.append(f"part added: {i}")
    for spec_bad in discover_faults(L, args.ledger):
        if spec_bad.startswith("discovered part not in the ledger"):
            reasons.append(spec_bad)
    small = []
    for i, h in sorted(now_fp.items()):
        if i in stored and stored[i] != h and not any(i in r for r in reasons):
            small.append(i)
    transcripts = args.transcripts if getattr(args, "transcripts", None) is not None else ""
    efficacy = efficacy_score(transcripts) if transcripts else None
    if efficacy:
        prev = last_efficacy(readings_path(args.ledger, L))
        if prev is not None and efficacy[0] <= prev - 20:
            reasons.append("efficacy %s -> %s" % (prev, efficacy[0]))
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M ET")
    floor_yes = not floor_faults(L, args.ledger)
    verdict = "QUIET" if not reasons else "MATERIAL"
    append_reading(args.ledger, L, verdict, now_tokens, len(discover_rows(L)), live_scaffolds(L), floor_yes, efficacy)
    if not reasons:
        note = (" recorded " + ", ".join(small)) if small else ""
        print("QUIET" + note)
        print("RESULT: QUIET")
        return 0
    dest_dir = rollback_dir(args.ledger)
    stamp_name = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    moved = []
    for i, h in sorted(now_fp.items()):
        if i in stored and stored[i] != h:
            for row in discover_rows(L):
                if row.get("id") == i:
                    paths = path_list(row, args.ledger)
                    if paths:
                        moved.append(paths[0])
    snap = os.path.join(dest_dir, "native-fit", stamp_name)
    copied = snapshot_files(args.ledger, moved, snap)
    if copied is None:
        print("RESULT: FAIL a snapshot file carries a cloak class")
        return 1
    dest = os.path.join(snap, os.path.basename(args.ledger))
    source = reasons[0]
    before = str(then_tokens if then_tokens is not None else then_plat or "-")
    after = str(now_tokens if then_tokens is not None and "token" in source else (now_plat or now_tokens))
    log = args.log or swing_log_path(args.ledger)
    line = f"{stamp} | {source} | {before} | {after} | {dest}\n"
    with open(log, "a", encoding="utf-8") as f:
        f.write(line)
    print("MATERIAL " + source)
    print("RESULT: MATERIAL")
    return 0


def gate(args):
    today = datetime.date.today().isoformat()
    natives = [x.strip() for x in (args.natives or "").split(",") if x.strip()]
    if args.native_covers == "yes" or args.role == "native":
        print("RESULT: USE-NATIVE the platform already does this: use its feature as it ships and record it as "
              "role native. Build nothing.")
        return 0
    if args.role in DURABLE:
        part = " Build only the part the native feature lacks." if args.native_covers == "partly" else ""
        print(f"RESULT: BUILD durable role {args.role} ({ROLES[args.role]}).{part}")
        return 0
    hold = []
    if not natives:
        hold.append("name the native counterpart that will replace it (--natives)")
    if not args.watch:
        hold.append("name what to watch for its retirement (--watch)")
    if not args.review_by:
        hold.append("give a review date (--review-by)")
    elif args.review_by < today:
        hold.append(f"the review date {args.review_by} has already passed")
    ceil = None
    if args.ledger:
        L = load(args.ledger)
        hold += [f"{x} is not in the ledger's native list: verify it first" for x in natives
                 if x not in L.get("native", {})]
        ceil = L.get("scaffold_ceiling")
    if hold:
        print("RESULT: HOLD a scaffold must expire: " + "; ".join(hold))
        return 0
    raise_to = f"raise the scaffold ceiling to {ceil + 1}" if ceil is not None else "raise the scaffold ceiling by one"
    print(f"RESULT: BUILD scaffold, replaced later by {', '.join(natives)}: record it in the ledger and {raise_to} "
          f"in the same change; re-measure by {args.review_by}.")
    return 0


def report(args):
    L = load(args.ledger)
    R = rows(L)
    today = datetime.date.today().isoformat()
    out = ["# Native calibration report", "",
           f"{len(R)} parts classified. {live_scaffolds(L)} live scaffolds (ceiling {L.get('scaffold_ceiling')}).", "",
           "| Role | Parts |", "|---|--:|"]
    out += [f"| {r} | {sum(1 for x in R if x['role'] == r)} |" for r in ROLES]
    out += ["", "| Verdict | Parts |", "|---|--:|"]
    out += [f"| {v} | {sum(1 for x in R if x['verdict'] == v)} |" for v in VERDICTS]
    out += ["", "## Scaffolds", "", "| Holder | Verdict | Live / parts | Native counterpart | Review by |",
            "|---|---|--:|---|---|"]
    for f in L.get("families", []):
        if f.get("role") == "scaffold":
            mem = [r for r in R if r["family"] == f.get("id")]
            live = sum(1 for r in mem if r["verdict"] != "already-off")
            out.append(f"| {f['id']} | {f.get('verdict')} | {live} / {len(mem)} | {', '.join(f.get('natives') or [])} "
                       f"| {f.get('review_by')} |")
    for s in L.get("self", []):
        if s.get("role") == "scaffold":
            out.append(f"| {s['path']} | {s.get('verdict')} | 1 / 1 | {', '.join(s.get('natives') or [])} "
                       f"| {s.get('review_by')} |")
    due = sorted(h["id"] for h in holders(L) if h.get("review_by") and h["review_by"] < today)
    out += ["", "Due for re-measure: " + (", ".join(due) if due else "none")]
    print("\n".join(out))
    return 0


def restore(args):
    folder = os.path.join(rollback_dir(args.ledger), "native-fit", args.date)
    if not os.path.isdir(folder):
        print("RESULT: FAIL no snapshot %s" % args.date)
        return 1
    print("diff:")
    for name in sorted(os.listdir(folder)):
        src = os.path.join(folder, name)
        dst = args.ledger if name == os.path.basename(args.ledger) else os.path.join(
            os.path.dirname(os.path.abspath(args.ledger)), name)
        old = open(dst, encoding="utf-8", errors="replace").read() if os.path.isfile(dst) else ""
        new = open(src, encoding="utf-8", errors="replace").read()
        if old != new:
            print("%s would change" % name)
    if not args.yes:
        print("RESULT: REFUSED")
        return 1
    for name in sorted(os.listdir(folder)):
        src = os.path.join(folder, name)
        dst = args.ledger if name == os.path.basename(args.ledger) else os.path.join(
            os.path.dirname(os.path.abspath(args.ledger)), name)
        shutil.copy2(src, dst)
    code = check(argparse.Namespace(ledger=args.ledger, today=None))
    print("RESULT: %s restore" % ("PASS" if code == 0 else "FAIL"))
    return code


def export_ledger(args):
    os.makedirs(args.folder, exist_ok=True)
    L = load(args.ledger)
    shutil.copy2(args.ledger, os.path.join(args.folder, os.path.basename(args.ledger)))
    reads = readings_path(args.ledger, L)
    if os.path.isfile(reads):
        shutil.copy2(reads, os.path.join(args.folder, os.path.basename(reads)))
    snap_root = os.path.join(rollback_dir(args.ledger), "native-fit")
    if os.path.isdir(snap_root) and os.listdir(snap_root):
        latest = sorted(os.listdir(snap_root))[-1]
        dest = os.path.join(args.folder, "snapshot")
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        shutil.copytree(os.path.join(snap_root, latest), dest)
    print("RESULT: PASS export")
    return 0


def import_ledger(args):
    incoming = None
    for name in sorted(os.listdir(args.folder)):
        if name.endswith(".json"):
            incoming = os.path.join(args.folder, name)
            break
    if not incoming:
        print("RESULT: FAIL import")
        return 1
    L = load(incoming)
    probe = os.path.join(os.path.dirname(os.path.abspath(args.ledger)), "incoming-check.json")
    dropped = union_faults(L, probe)
    if dropped:
        print("RESULT: REFUSED import would drop " + ", ".join(dropped))
        return 1
    shutil.copy2(incoming, args.ledger)
    print("RESULT: PASS import")
    return 0


def efficacy(args):
    scored = efficacy_score(args.transcripts)
    if not scored:
        print("RESULT: FAIL efficacy")
        return 1
    score, method, label = scored
    print("efficacy: %s" % score)
    print("method: %s" % method)
    print("label: %s" % label)
    print("RESULT: PASS efficacy")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Keep a custom agent system calibrated against its native platform.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check a calibration ledger")
    c.add_argument("ledger")
    c.add_argument("--today", help="YYYY-MM-DD; defaults to the system date")
    g = sub.add_parser("gate", help="may I build this mechanism?")
    g.add_argument("--role", required=True, choices=sorted(ROLES))
    g.add_argument("--native-covers", required=True, choices=["yes", "partly", "no"])
    g.add_argument("--natives", help="comma-separated native feature ids")
    g.add_argument("--watch")
    g.add_argument("--review-by", help="YYYY-MM-DD")
    g.add_argument("--ledger")
    r = sub.add_parser("report", help="markdown summary of a ledger")
    r.add_argument("ledger")
    w = sub.add_parser("watch", help="cheap: QUIET, or MATERIAL plus one swing line")
    w.add_argument("ledger")
    w.add_argument("--today", help="YYYY-MM-DD; defaults to the system date")
    w.add_argument("--log", help="swing log; default native-fit-swings.md beside the ledger")
    w.add_argument("--transcripts", default=None, help="folder of transcript files; omit to use this seat's own")
    e = sub.add_parser("efficacy", help="count read-back, completion and self-check; no text is kept")
    e.add_argument("transcripts")
    rs = sub.add_parser("restore", help="show a snapshot diff; write only with --yes")
    rs.add_argument("ledger")
    rs.add_argument("date")
    rs.add_argument("--yes", action="store_true")
    ex = sub.add_parser("export", help="copy the ledger, its readings and its last snapshot")
    ex.add_argument("ledger")
    ex.add_argument("folder")
    im = sub.add_parser("import", help="bring an export back; refuse if a part would be lost")
    im.add_argument("ledger")
    im.add_argument("folder")
    a = p.parse_args(argv)
    try:
        return {"check": check, "gate": gate, "report": report, "watch": watch,
                "efficacy": efficacy, "restore": restore, "export": export_ledger,
                "import": import_ledger}[a.cmd](a)
    except (OSError, ValueError, KeyError) as e:
        print(f"RESULT: FAIL cannot read the ledger: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
