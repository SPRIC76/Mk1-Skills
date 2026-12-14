#!/usr/bin/env python3
# Groundwork 1.0.0.0 | Python 3.10+ standard library
"""Proof that a source was opened: a prior-art row marked `read` carries a quote this script found in the source.

The script opens the source itself (a URL or a file), keeps the text it got with its hash, and writes the
evidence row only when the quote is in that text word for word. So a row cannot say `read` for a source that
was never fetched, and cannot quote what the source does not say. It proves the source was opened and the
quote is real; it cannot prove the reader understood it.

  python research_evidence.py --open SOURCE [--find WORD]     # fetch, keep, show where WORD appears
  python research_evidence.py --row P2 SOURCE --quote "..."   # print the evidence row for a plan or job
  python research_evidence.py --verify PLAN.md [--root DIR] [--strict]

A plan or job carries the rows under `## Evidence`, one per prior-art row marked read:
  - P2: sha256:<16 hex> | <UTC time opened> | "<quote, 40 to 400 characters, six words or more>"

--verify: every `read` row has an evidence row in that form; then, where the text is at hand (this machine's
store, or a file under --root), the quote must be in it. A source whose text is not at hand is named, and
fails only under --strict (the machine that did the research always has it). Exit 0 pass, 1 finding, 2 could
not run. Always ends in one RESULT: line. The store is ~/.agents/research-evidence (RESEARCH_EVIDENCE_DIR).
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import unicodedata
from html.parser import HTMLParser

STORE = os.environ.get("RESEARCH_EVIDENCE_DIR") or os.path.join(os.path.expanduser("~"), ".agents", "research-evidence")
MIN_CHARS, MAX_CHARS, MIN_WORDS, MAX_BYTES = 40, 400, 6, 3_000_000
# Fold what a typesetter changed, never what an author wrote: quotes, dashes, spaces.
FOLD = {0x2018: "'", 0x2019: "'", 0x201A: "'", 0x201B: "'", 0x201C: '"', 0x201D: '"', 0x201E: '"', 0x201F: '"',
        0x2010: "-", 0x2011: "-", 0x2012: "-", 0x2013: "-", 0x2014: "-", 0x2015: "-", 0x2212: "-",
        0x00A0: " ", 0x2007: " ", 0x202F: " ", 0x200B: "", 0xFEFF: ""}
EVIDENCE_ROW = re.compile(r'^- (P\d+):\s*sha256:([0-9a-f]{16,64})\s*\|\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z)\s*\|\s*"(.+)"\s*$')


def norm(s):
    """The comparison form: NFKC, typesetting folded, whitespace collapsed, lower case. Nothing else."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s).translate(FOLD)).strip().lower()


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "template"):
            self.skip += 1
        elif tag in ("p", "br", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "td", "th"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "template") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def to_text(raw, is_html):
    if not is_html:
        return raw
    p = _Text()
    try:
        p.feed(raw)
    except Exception:  # noqa: BLE001 - a broken page still yields what parsed
        pass
    return html.unescape("".join(p.out))


def source_of(field):
    """The checkable source in a row's source field: its first URL, else the field as a path."""
    m = re.search(r"https?://[^\s|)>\]]+", field)
    return m.group(0).rstrip(".,;") if m else field.strip().strip("`").strip()


def fetch(source, root="."):
    """(text, kind) of a URL or a file; raises ValueError with the reason it could not be opened."""
    if re.match(r"https?://", source):
        import urllib.request
        req = urllib.request.Request(source, headers={"User-Agent": "research-evidence/1 (stdlib)",
                                                      "Accept": "text/html,text/plain,text/markdown,*/*;q=0.5"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                ctype = (r.headers.get("Content-Type") or "").lower()
                raw = r.read(MAX_BYTES + 1)
        except Exception as e:  # noqa: BLE001
            raise ValueError("could not fetch (%s: %s)" % (e.__class__.__name__, str(e)[:120]))
        if raw[:5] == b"%PDF-" or "pdf" in ctype:
            raise ValueError("it is a PDF: save its text to a file and pass the file")
        m = re.search(r"charset=([\w-]+)", ctype)
        try:
            text = raw.decode(m.group(1) if m else "utf-8", "replace")
        except LookupError:
            text = raw.decode("utf-8", "replace")
        is_html = "html" in ctype or bool(re.search(r"<html|<body|<div|<p[ >]", text[:5000], re.I))
        return to_text(text, is_html), "url"
    path = source if os.path.isabs(source) else os.path.join(root, source)
    if not os.path.isfile(path):
        raise ValueError("no such file here: %s" % source)
    with open(path, "rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if b"\x00" in raw[:4096]:
        raise ValueError("it is not a text file")
    return raw.decode("utf-8", "replace"), "file"


def sha16(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def keep(source, text, store=None):
    """Keep the text under its hash and note the source; the hash and the time it was opened."""
    store = store or STORE
    os.makedirs(store, exist_ok=True)
    h, when = sha16(text), time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    fp = os.path.join(store, h + ".txt")
    if not os.path.exists(fp):
        with open(fp, "w", encoding="utf-8") as f:
            f.write(text)
    with open(os.path.join(store, "index.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps({"source": source, "sha": h, "chars": len(text), "opened": when}) + "\n")
    return h, when, fp


def kept(h, store=None):
    """The kept text for a hash (16 or more hex), or None."""
    fp = os.path.join(store or STORE, h[:16] + ".txt")
    try:
        with open(fp, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def quote_gap(quote):
    """Why a quote is not acceptable as evidence, or ""."""
    n = norm(quote)
    if len(n) < MIN_CHARS or len(n.split()) < MIN_WORDS:
        return "the quote is under %d characters or %d words: too short to show the source was read" % (MIN_CHARS, MIN_WORDS)
    if len(n) > MAX_CHARS:
        return "the quote is over %d characters: keep the smallest span that carries the point" % MAX_CHARS
    return ""


def has(text, quote):
    return norm(quote) in norm(text)


def _sections(text):
    out, name = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            name = m.group(1)
            out.setdefault(name, [])
        elif name and line.startswith("- "):
            out[name].append(line)
    return out


def read_rows(text):
    """{P id: source field} for every prior-art row marked read."""
    rows = {}
    for row in _sections(text).get("Prior art", []):
        m = re.match(r"^- (P\d+):\s*(.+)$", row)
        c = [x.strip() for x in m.group(2).split("|")] if m else []
        if len(c) == 5 and c[3] == "read":
            rows[m.group(1)] = c[1]
    return rows


def evidence_rows(text):
    """({P id: (sha, when, quote)}, [rows under Evidence that are not in the form])."""
    good, bad = {}, []
    for row in _sections(text).get("Evidence", []):
        m = EVIDENCE_ROW.match(row)
        if m:
            good[m.group(1)] = (m.group(2), m.group(3), m.group(4))
        else:
            bad.append(row)
    return good, bad


def form_gaps(text):
    """What is missing in form alone, as a list; [] when every read row has a well-formed evidence row. Pure."""
    gaps = []
    reads = read_rows(text)
    ev, bad = evidence_rows(text)
    for row in bad:
        gaps.append('an evidence row is not `- P<n>: sha256:<hex> | <UTC time> | "<quote>"`: %s' % row[:70])
    for pid in sorted(reads, key=lambda p: int(p[1:])):
        if pid not in ev:
            gaps.append("%s is marked read but has no evidence row: a quote found in the source by "
                        "research_evidence.py --row" % pid)
            continue
        g = quote_gap(ev[pid][2])
        if g:
            gaps.append("%s: %s" % (pid, g))
    return gaps


def verify(text, store=None, root=".", strict=False):
    """(findings, notes): the form, then each quote against the text at hand."""
    findings, notes = form_gaps(text), []
    reads = read_rows(text)
    ev, _ = evidence_rows(text)
    for pid, (h, _when, quote) in sorted(ev.items(), key=lambda kv: int(kv[0][1:])):
        if pid not in reads or quote_gap(quote):
            continue
        body = kept(h, store)
        where = "the kept text"
        if body is None:
            src = source_of(reads[pid])
            if not re.match(r"https?://", src):
                try:
                    body, _ = fetch(src, root)
                    where = src
                except ValueError:
                    body = None
        if body is None:
            msg = "%s: its text is not at hand here (kept on the machine that opened it), so the quote is unchecked" % pid
            (findings if strict else notes).append(msg)
        elif not has(body, quote):
            findings.append("%s: the quote is not in %s word for word" % (pid, where))
    return findings, notes


def _arg(argv, flag):
    if flag in argv:
        i = argv.index(flag)
        return argv[i + 1] if i + 1 < len(argv) else ""
    return None


def main(argv):
    root = _arg(argv, "--root") or "."
    store = _arg(argv, "--store")
    if "--verify" in argv:
        path = _arg(argv, "--verify")
        try:
            text = open(path, encoding="utf-8").read()
        except (OSError, TypeError) as e:
            print("RESULT: ERROR cannot read %s: %s" % (path, e))
            return 2
        findings, notes = verify(text, store, root, "--strict" in argv)
        for n in notes:
            print("NOTE " + n)
        for f in findings:
            print("E16 " + f)
        n = len(read_rows(text))
        if findings:
            print("RESULT: FAIL %d finding(s) in the evidence for %d read source(s)" % (len(findings), n))
            return 1
        print("RESULT: PASS %d read source(s) carry a quote found in the source%s"
              % (n, ", %d unchecked here" % len(notes) if notes else ""))
        return 0
    if "--open" in argv or "--row" in argv:
        pid = _arg(argv, "--row")
        if pid is not None:
            i = argv.index("--row")
            source = argv[i + 2] if i + 2 < len(argv) else ""
        else:
            source = _arg(argv, "--open")
        source = source_of(source or "")
        try:
            text, _kind = fetch(source, root)
        except ValueError as e:
            print("RESULT: ERROR %s: %s" % (source, e))
            return 2
        if not text.strip():
            print("RESULT: ERROR %s: it came back empty" % source)
            return 2
        h, when, fp = keep(source, text, store)
        if pid is None:
            print("SNAPSHOT: %s (%d characters, sha256:%s) - read this file; quote from it" % (fp, len(text), h))
            word = _arg(argv, "--find")
            if word:
                flat = re.sub(r"\s+", " ", text)
                hits = [m.start() for m in re.finditer(re.escape(word), flat, re.I)][:5]
                for at in hits:
                    print("  ..." + flat[max(0, at - 150):at + 250] + "...")
                if not hits:
                    print("  (%r does not appear in it)" % word)
            print("RESULT: OPENED %s" % source)
            return 0
        quote = _arg(argv, "--quote") or ""
        g = quote_gap(quote)
        if g:
            print("RESULT: FAIL %s" % g)
            return 1
        if not has(text, quote):
            print("RESULT: FAIL the quote is not in %s word for word (kept as %s); quote what it says" % (source, fp))
            return 1
        print('- %s: sha256:%s | %s | "%s"' % (pid, h, when, re.sub(r"\s+", " ", quote).strip()))
        print("RESULT: PASS the quote is in the source; put the row above under ## Evidence")
        return 0
    print(__doc__)
    print("RESULT: ERROR nothing asked")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
