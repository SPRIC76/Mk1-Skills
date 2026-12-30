---
name: leakproof
description: >-
  Leakproof scans what a project shows the public (git history, pages, scripts,
  headers) for secrets, private paths, and missing security headers, and fails
  on a new finding against its ledger. Use when asked for an exposure check or
  to see what is public. Not for searching private notes.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-30"
  works-with: any agent that reads SKILL.md and can search files and open web pages
---

# Leakproof

Finds what your public face shouldn't show.

Reads only what the public can read, and reports what should not be there.

## What to read

1. List the public repositories live and clone each to a scratch folder. Read every file
   at the latest commit, and the whole history: added lines, commit messages and author
   addresses. A value removed today can still sit in history.
2. Open every public page, then its same-site links, scripts and downloads (open a
   package and read each file in it), and read the response headers.
3. Keep the list of private terms (a login, computer names, private repository names, a
   personal email and name) outside every tracked folder. Match them; never print them.

## What counts as a finding

| Kind | Look for |
|---|---|
| Secret | private key blocks; cloud, code host, AI, chat and payment service keys in their known shapes; sign-in tokens; any long quoted value assigned to a name that says it is secret |
| Backend | home folder paths that carry a user name; environment files with real values; internal chat or session ids |
| Development | local addresses with a port; test-mode sign-in keys; source maps; TODO notes; staging or preview links; a version history shipped to users |
| Privacy | email addresses and private terms (show an email by its domain only) |
| Security | missing transport, content-type, content-policy, referrer or framing protection headers; directory listings |
| Credibility | filler text, "coming soon", broken links, unreachable pages |

A commit address on a computer's local domain names that computer and is a finding. The
code host's no-reply address is fine. Where a proven secret scanner is already installed,
run it too and add what it finds.

## The ledger

1. First run: write every finding to a ledger (rule, place, a redacted excerpt), then give
   each a verdict (`accepted` with a reason, `open` with its fix, `fixed` once gone).
2. Every later run fails on a NEW finding, or one marked `fixed` that is BACK. Lower the
   ledger's ceiling as findings are fixed; never raise it to pass.
3. State what you did not read. A page you could not open is not a clean page.

## Handling

An active leak (a live key or credential, private data served now) goes to the owner at once with its fix. Removing anything public or rewriting history is destructive and waits for the owner's yes; anything else that changes a public face goes as one staged batch for the owner's go.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
