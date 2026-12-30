"""Leakproof: what a project shows the public, checked for secrets, development material, private details and missing security headers.

Scans what the public can read, never the private tree:

    python scripts/exposure_scan.py --repo <public clone> ... --url <page> ... \
        [--private-terms <untracked file>] [--baseline <ledger.json>] [--write-baseline] [--out <report.json>]

A repo is scanned across its whole history (`git log -p --all`) and every tracked file at HEAD; a URL is fetched with a
cache-busting query, with its same-host links, scripts and downloads (a .skill or .zip is opened and each member read)
and its response headers. --private-terms names a file OUTSIDE any tracked tree, one string per line (your login, host
labels, private repository names, your personal email); its values are matched and never printed or written down.
Without it, the OS login name of this machine is used. A finding prints rule, place and a redacted excerpt, and its
fingerprint (sha256 of rule, place and the raw match) is what the baseline ledger keys on.

Ratchet: --write-baseline records every finding with verdict `open` and an empty reason, for you to give each one
its verdict (`accepted` with a reason, or `fixed` once it is gone). A later run exits 1 on any finding the ledger lacks
(NEW), and on a ledger entry marked `fixed` that is found again (BACK). The ledger's CEILING only comes down.

Ends in one RESULT line. Standard library only. Self-test: selftest.py.
"""
import argparse, getpass, hashlib, io, json, os, re, subprocess, sys, time, urllib.parse, urllib.request, zipfile

# (rule, category, pattern). Secret shapes follow the public rule sets of proven scanners (gitleaks, trufflehog).
RULES = [
    ("private-key", "secret", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    ("aws-access-key", "secret", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("github-token", "secret", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{60,}"),
    ("anthropic-key", "secret", r"\bsk-ant-[A-Za-z0-9_\-]{20,}"),
    ("openai-key", "secret", r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}"),
    ("slack-token", "secret", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("stripe-key", "secret", r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"),
    ("google-api-key", "secret", r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    ("jwt", "secret", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("assigned-secret", "secret",
     r"(?i)\b(?:api[_-]?key|secret|token|passw(?:or)?d)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
    ("user-path", "backend", r"(?i)\b[A-Z]:\\Users\\[^\\\s\"'<>]+|/home/[a-z][a-z0-9_-]+/|/Users/[A-Za-z][^/\s]+/"),
    ("env-file", "backend", r"(?m)^\s*[A-Z][A-Z0-9_]{2,}=(?!\s*$)[^\s#]{8,}\s*$"),
    ("local-endpoint", "dev", r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0):\d{2,5}\b"),
    ("test-mode-auth", "dev", r"\b[a-z0-9-]+\.accounts\.dev\b|\bpk_test_[A-Za-z0-9]{10,}"),
    ("source-map", "dev", r"sourceMappingURL=\S+"),
    ("dev-note", "dev", r"\b(?:TODO|FIXME|XXX|HACK)(?:\([^)]*\))?:"),
    ("staging-link", "dev", r"https?://[^\s\"'<>]*(?:staging|\bdev\.|-dev\b|preview|sandbox)[^\s\"'<>]*"),
    ("agent-id", "backend", r"\b(?:cmsg|cse|session|chan)_[0-9A-Za-z]{20,}\b"),
    ("email", "privacy", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    # A development history shipped to the public (a shipped README that ends in its version history).
    ("dev-history", "dev", r"(?im)^#{1,6}\s*(?:change ?log|version history|release notes|history)\b(?!\.)|"
                           r"\bv?\d+\.\d+(?:\.\d+)*\s*\(20\d\d-\d\d-\d\d|\bFormerly:|\bFormerly\s+(?![*_]*(?:nothing|none)\b)[*_]*[a-z]|\bUpdated:\s*20\d\d-\d\d-\d\d\b[^\n]{0,8}\d\d:\d\d|"
                           r"\b[Ss]elftest \d+/\d+|\b[Pp]rivate until released\b"),
    ("placeholder", "credibility", r"(?i)\blorem ipsum\b|\bTBD\b|\bcoming soon\b|\bplaceholder\b"),
]
# Addresses meant to be public; you add to this only with a reason in the baseline ledger.
EMAIL_ALLOW = re.compile(r"(?i)@(?:users\.noreply\.github\.com|example\.(?:com|org)|anthropic\.com|[A-Za-z0-9-]+\.invalid)$|^noreply@|^git@")
HEADERS = ("strict-transport-security", "x-content-type-options", "content-security-policy", "referrer-policy")
TEXT_EXT = re.compile(r"(?i)\.(?:md|txt|py|js|mjs|ts|json|ya?ml|toml|html?|css|ps1|sh|cfg|ini|xml|svg)$")


def redact(s, rule=""):
    """An excerpt safe to write down: a private term never shows, an email shows only its domain."""
    s = s.strip()
    if rule == "private-term":
        return "****"
    if rule == "email":
        return "****@" + s.split("@")[-1]
    return (s[:4] + "…" + "*" * 4) if len(s) > 6 else "****"


def fp(rule, where, raw):
    return hashlib.sha256(("%s|%s|%s" % (rule, where, raw)).encode("utf-8", "replace")).hexdigest()[:16]


def scan_text(text, where, private_terms=()):
    """Findings in one text: a list of dicts (rule, category, where, excerpt, fingerprint). Pure."""
    out, seen = [], set()
    unfenced = re.sub(r"(?ms)^(`{3,}|~{3,}).*?^\1", "", text)  # sample text in a fenced block is not ours
    for rule, cat, pat in RULES:
        for m in re.finditer(pat, unfenced if rule == "dev-history" else text):
            raw = m.group(0)
            if rule == "email" and EMAIL_ALLOW.search(raw):
                continue
            key = (rule, raw)
            if key in seen:
                continue
            seen.add(key)
            out.append(dict(rule=rule, category=cat, where=where, excerpt=redact(raw, rule), fingerprint=fp(rule, where, raw)))
    for term in private_terms:
        if term and re.search(r"(?i)(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(term), text):
            out.append(dict(rule="private-term", category="privacy", where=where, excerpt=redact(term, "private-term"),
                            fingerprint=fp("private-term", where, term)))
    return out


def _git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return p.stdout


def scan_repo(repo, terms):
    name = os.path.basename(os.path.abspath(repo))
    found = []
    for f in _git(repo, "ls-files").splitlines():
        p = os.path.join(repo, f)
        if os.path.isfile(p) and (TEXT_EXT.search(f) or os.path.getsize(p) < 200000):
            try:
                found += scan_text(open(p, encoding="utf-8", errors="replace").read(), "%s:%s" % (name, f), terms)
            except OSError:
                pass
    # History: added lines and commit messages only, so a value removed at HEAD but still in history is seen.
    log = _git(repo, "log", "--all", "-p", "--no-color", "--format=@@COMMIT %H%n%an <%ae>%n%B")
    commit, buf = "", []
    def flush():
        if commit and buf:
            found.extend(scan_text("\n".join(buf), "%s@%s" % (name, commit[:8]), terms))
    for line in log.splitlines():
        if line.startswith("@@COMMIT "):
            flush()
            commit, buf = line[9:], []
        elif line.startswith("+") and not line.startswith("+++"):
            buf.append(line[1:])
        elif not line.startswith(("-", " ", "diff ", "index ", "@@", "---", "+++")):
            buf.append(line)
    flush()
    return found


def _fetch(url):
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(url + sep + "upkeep=%d" % int(time.time()), headers={"User-Agent": "upkeep-check"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()


META_FORM = {"content-security-policy": r'<meta[^>]+http-equiv=["\']?Content-Security-Policy',
             "referrer-policy": r'<meta[^>]+name=["\']?referrer'}


def header_findings(url, headers, html):
    """Missing security headers. A CSP or referrer policy set by meta tag counts (a static host may not set headers),
    but a meta CSP cannot stop framing, so framing is open unless X-Frame-Options or a header CSP's frame-ancestors says."""
    found = []
    for h in HEADERS:
        if h not in headers and not (h in META_FORM and re.search(META_FORM[h], html, re.I)):
            found.append(dict(rule="missing-header", category="security", where=url, excerpt=h,
                              fingerprint=fp("missing-header", url, h)))
    if "x-frame-options" not in headers and "frame-ancestors" not in headers.get("content-security-policy", ""):
        found.append(dict(rule="missing-header", category="security", where=url, excerpt="frame-ancestors",
                          fingerprint=fp("missing-header", url, "frame-ancestors")))
    return found


def scan_url(url, terms):
    found = []
    try:
        status, headers, body = _fetch(url)
    except Exception as e:  # an unreachable public face is itself a credibility finding
        return [dict(rule="unreachable", category="credibility", where=url, excerpt=str(e)[:60],
                     fingerprint=fp("unreachable", url, ""))]
    html = body.decode("utf-8", "replace")
    found += header_findings(url, headers, html)
    if re.search(r"<title>Index of /", html):
        found.append(dict(rule="directory-listing", category="security", where=url, excerpt="Index of /",
                          fingerprint=fp("directory-listing", url, "")))
    found += scan_text(html, url, terms)
    host = urllib.parse.urlparse(url).netloc
    links = set(re.findall(r'(?:href|src)="([^"#]+)"', html))
    for link in sorted(links):
        full = urllib.parse.urljoin(url, link)
        u = urllib.parse.urlparse(full)
        if u.netloc != host or not u.scheme.startswith("http"):
            continue
        try:
            st, _h, data = _fetch(full)
        except Exception as e:
            found.append(dict(rule="broken-link", category="credibility", where=full, excerpt=str(e)[:60],
                              fingerprint=fp("broken-link", full, "")))
            continue
        if re.search(r"(?i)\.(?:skill|zip)$", u.path):
            try:
                z = zipfile.ZipFile(io.BytesIO(data))
                for n in z.namelist():
                    if TEXT_EXT.search(n):
                        found += scan_text(z.read(n).decode("utf-8", "replace"), "%s!%s" % (full, n), terms)
            except zipfile.BadZipFile:
                found.append(dict(rule="bad-archive", category="credibility", where=full, excerpt="not a zip",
                                  fingerprint=fp("bad-archive", full, "")))
        elif re.search(r"(?i)\.(?:js|css|md|txt|json|map|html?)$", u.path):
            found += scan_text(data.decode("utf-8", "replace"), full, terms)
    return found


def compare(findings, ledger):
    """(new, back): findings the ledger lacks, and ledger entries marked fixed that are found again. Pure."""
    entries = ledger.get("findings", {})
    new = [f for f in findings if f["fingerprint"] not in entries]
    back = [f for f in findings if entries.get(f["fingerprint"], {}).get("verdict") == "fixed"]
    return new, back


def load_terms(path):
    terms = []
    if path and os.path.exists(path):
        terms = [t.strip() for t in open(path, encoding="utf-8") if t.strip() and not t.startswith("#")]
    try:
        login = getpass.getuser()
        if login and login not in ("root",) and len(login) > 2:
            terms.append(login)
    except Exception:
        pass
    return terms


def main(argv=None):
    ap = argparse.ArgumentParser(description="Exposure check of public faces")
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--private-terms")
    ap.add_argument("--baseline")
    ap.add_argument("--write-baseline", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    terms = load_terms(a.private_terms)
    findings = []
    for r in a.repo:
        findings += scan_repo(r, terms)
    for u in a.url:
        findings += scan_url(u, terms)
    by_cat = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(findings, fh, indent=1)
    summary = ", ".join("%s %d" % kv for kv in sorted(by_cat.items())) or "none"
    if a.write_baseline and a.baseline:
        led = {"CEILING": len(findings), "findings": {f["fingerprint"]: dict(
            rule=f["rule"], category=f["category"], where=f["where"], excerpt=f["excerpt"],
            verdict="open", reason="") for f in findings}}
        with open(a.baseline, "w", encoding="utf-8") as fh:
            json.dump(led, fh, indent=1, sort_keys=True)
        print("RESULT: BASELINE - %d finding(s) recorded (%s); give each a verdict and reason" % (len(findings), summary))
        return 0
    if a.baseline and os.path.exists(a.baseline):
        led = json.load(open(a.baseline, encoding="utf-8"))
        new, back = compare(findings, led)
        for f in new + back:
            print("%s  %-16s %-11s %s  %s" % ("NEW " if f in new else "BACK", f["rule"], f["category"], f["where"],
                                              f["excerpt"]))
        over = len(findings) > led.get("CEILING", len(findings))
        if new or back or over:
            print("RESULT: FAIL - %d new, %d back, %d total against a ceiling of %d (%s)"
                  % (len(new), len(back), len(findings), led.get("CEILING", 0), summary))
            return 1
        print("RESULT: CLEAN - %d finding(s), all in the ledger, none new (%s)" % (len(findings), summary))
        return 0
    for f in findings:
        print("%-16s %-11s %s  %s" % (f["rule"], f["category"], f["where"], f["excerpt"]))
    print("RESULT: %d finding(s) (%s), no baseline compared" % (len(findings), summary))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
