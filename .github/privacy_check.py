# Version 0.1.0.0 | Deps: Python 3.10+ standard library | Parent: PRIVACY.md | Path: .github/ | Filename: privacy_check.py | Created: 2026-12-30 ET
"""PRIVACY.md is the spare copy of the "Skills and plugins" words on mk1made.us/privacy; fail when the two differ.

    python3 .github/privacy_check.py [--page saved.html]

A site that cannot be reached is not a difference: the copy exists for that day. Last line is RESULT.
"""
import html
import pathlib
import re
import sys
import urllib.request

PAGE = "https://mk1made.us/privacy"
HEADING = "Skills and plugins"
PAGE_NOTE = "When this page changes,"  # the page's own closing line, about the whole page
COPY = pathlib.Path(__file__).resolve().parent.parent / "PRIVACY.md"


def words(text):
    return html.unescape(text).replace("\u2019", "'").replace("**", "").split()


def from_copy(markdown):
    body = markdown.split("## " + HEADING, 1)
    return words(re.split(r"(?m)^(?:## |---)", body[1])[0]) if len(body) == 2 else []


def from_page(source):
    """The words between the section's heading and whatever ends it: the next heading or the end of the page body."""
    found = re.search(r"(?is)<h2[^>]*>\s*%s\s*</h2>(.*?)(?=<h[12][\s>]|</main>|</article>|<footer|</body>)" % HEADING, source)
    if not found:
        return []
    section = re.sub(r"(?is)<p[^>]*>\s*%s.*?</p>" % PAGE_NOTE, " ", found.group(1))
    return words(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:strong|b|em|i|a)\b[^>]*>", "", section)))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--page"]:
        source = pathlib.Path(argv[1]).read_text(encoding="utf-8")
    else:
        try:
            request = urllib.request.Request(PAGE, headers={"User-Agent": "privacy-check"})
            with urllib.request.urlopen(request, timeout=30) as response:
                source = response.read().decode("utf-8", "replace")
        except OSError as error:
            print("RESULT: PASS site not reachable, PRIVACY.md stands (%s)" % error.__class__.__name__)
            return 0
    ours, theirs = from_copy(COPY.read_text(encoding="utf-8")), from_page(source)
    if ours and ours == theirs:
        print("RESULT: PASS PRIVACY.md matches the site")
        return 0
    at = next((n for n, pair in enumerate(zip(ours, theirs)) if pair[0] != pair[1]), min(len(ours), len(theirs)))
    print("copy: ..." + " ".join(ours[max(0, at - 3):at + 8]))
    print("site: ..." + " ".join(theirs[max(0, at - 3):at + 8]))
    print("RESULT: FAIL the site has no %r section" % HEADING if not theirs else "RESULT: FAIL PRIVACY.md and the site differ")
    return 1


if __name__ == "__main__":
    sys.exit(main())
