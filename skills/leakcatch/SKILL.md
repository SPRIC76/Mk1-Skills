---
name: leakcatch
description: >-
  Leakcatch scans what a project shows the public (git history, pages, scripts,
  headers) for secrets, private paths, and missing security headers, and fails
  on a new finding against its ledger. Use when asked for an exposure check or
  to see what is public. Not for searching private notes.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.9+ and git, nothing else
---

# Leakcatch

Finds what your public face shouldn't show.

Reads only what the public can read, and reports what should not be there.

## Run

```text
python scripts/exposure_scan.py --repo <public clone> ... --url <page> ... \
    --private-terms <file outside every tracked tree> --baseline <ledger.json> [--write-baseline] [--out <report.json>]
```

1. List the public repositories live and clone each to a scratch folder; pass every public page as `--url`.
2. Keep the private-terms file (a login, host labels, private repository names, a personal email and name, one per line) outside every tracked tree. Its values are matched and never printed: a hit shows as `****`, an email only by its domain.
3. First run: `--write-baseline`, then give every finding a `verdict` (`accepted` with a reason, `open` with its fix, `fixed` once it is gone) and a `reason`.
4. Every later run exits 1 on a NEW finding or one marked `fixed` that is BACK. Lower the ledger's `CEILING` as findings are fixed; never raise it to pass.
5. A commit address on a machine's local domain (`name@<pc>.local`) names that machine and is a finding; the host's no-reply address (on GitHub, `<id>+<login>@users.noreply.github.com`) is neutral and quiet, so agents committing to a public repository sign with it; an address on the reserved `.invalid` domain is quiet too, for a repository with no such host.
6. Where gitleaks is installed, run `gitleaks git <clone> --redact` as well and add what it finds.

## Handling

An active leak (a live key or credential, private data served now) goes to the owner at once with its fix. Removing anything public or rewriting history is destructive and waits for the owner's yes; anything else that changes a public face goes as one staged batch for the owner's go.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
