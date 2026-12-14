#!/usr/bin/env python3
# Promptaudit 1.2.0.0 | Python 3.8+ standard library
"""List the hooks an agent host runs, and name the ones that run on every message.

A hook is a harness rule that never appears in the instruction file. One on the
prompt or the stop event runs on every turn, whatever the turn is about, so it is
the first place to look for a ritual the instruction text no longer asks for.

  python hook_scan.py <root> [--home] [--settings FILE ...]

Reads settings.json, settings.local.json and hooks.json found in .claude, .cursor
and .codex folders under <root>; --home adds the same folders in the user's home.
Read-only. Prints one line per hook and ends with a RESULT line.
"""
import argparse, json, os, sys

EVERY_TURN = {"userpromptsubmit", "stop", "subagentstop", "beforesubmitprompt", "afteragentresponse"}
FOLDERS = (".claude", ".cursor", ".codex")
NAMES = ("settings.json", "settings.local.json", "hooks.json")


def files(root, home, extra):
    seen, out = set(), []
    bases = [root] + ([os.path.expanduser("~")] if home else [])
    for b in bases:
        for f in FOLDERS:
            for n in NAMES:
                p = os.path.join(b, f, n)
                if os.path.isfile(p):
                    out.append(p)
    for p in out + list(extra):
        r = os.path.realpath(p)
        if r not in seen:
            seen.add(r)
            yield p


def commands(entry):
    """One host nests {matcher, hooks:[{command}]}; another lists {command} directly."""
    if not isinstance(entry, dict):
        return
    inner = entry.get("hooks")
    if isinstance(inner, list):
        for h in inner:
            if isinstance(h, dict):
                yield entry.get("matcher") or "", str(h.get("command") or h.get("prompt") or h.get("type") or "?")
    else:
        yield entry.get("matcher") or "", str(entry.get("command") or entry.get("prompt") or "?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--home", action="store_true")
    ap.add_argument("--settings", nargs="*", default=[])
    a = ap.parse_args()
    n = every = bad = 0
    for path in files(a.root, a.home, a.settings):
        try:
            data = json.load(open(path, encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            bad += 1
            print("unreadable  %s  (%s)" % (path, type(e).__name__))
            continue
        if not isinstance(data, dict):
            continue
        if data.get("model"):
            print("default-model  %s  model=%s effort=%s" % (path, data.get("model"), data.get("effortLevel", "not set")))
        hooks = data.get("hooks")
        if not isinstance(hooks, dict):
            continue
        for event, entries in hooks.items():
            for entry in entries if isinstance(entries, list) else []:
                for matcher, cmd in commands(entry):
                    n += 1
                    hit = event.lower() in EVERY_TURN and not matcher
                    every += hit
                    print("%s  %s  %s%s  %s" % ("every-turn" if hit else "hook      ", path, event,
                                                ("[" + matcher + "]") if matcher else "", cmd[:160]))
    print("RESULT: OK hooks=%d every_turn=%d unreadable=%d" % (n, every, bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
