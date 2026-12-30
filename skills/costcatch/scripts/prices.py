# Version 1.0 | Deps: Python 3 stdlib | Parent: costcatch (baseline.py, attribute.py, window_cost.py) | Path: costcatch/scripts | Filename: prices.py | Created: 2026-11-05 16:33 ET — the one price table the three scripts share; Haiku 5.5 with its long-prompt tier; Sonnet 5.5's cache read corrected to $0.10
"""$ per million tokens: (input, output, cache read), Anthropic list prices read on
platform.claude.com (models overview, pricing) on 2026-11-05; Fable 5.2 added 2026-12-15; Opus 5.6 and Sonnet 5.6
added 2026-12-29 (platform.claude.com/docs/en/about-claude/pricing). Cache writes derive from
input: 5-minute writes 1.25x, 1-hour writes 2x (Haiku 5.5's 5-minute write is $0.125,
which is 1.25 x $0.10). A row prices its own id only, plus a dated snapshot of it: a model with no row has no
price, and every script says so rather than borrowing an older model's rate.

LONG: Haiku 5.5 reprices a whole request whose prompt (input + cache reads + cache
writes) is over 100K tokens: $0.50 input, $2.50 output, $0.05 cache read."""
import re

PRICES = {
    "claude-opus-5-6": (4.0, 20.0, 0.20), "claude-sonnet-5-6": (2.0, 10.0, 0.10),
    "claude-opus-5-5": (4.0, 20.0, 0.20), "claude-fable-5-2": (8.0, 40.0, 0.20),
    "claude-fable-5-1": (10.0, 50.0, 0.25),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10), "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-opus-5": (5.0, 25.0, 0.50), "claude-sonnet-5": (2.0, 10.0, 0.20),
    "claude-haiku-4-5": (1.0, 5.0, 0.10),
}
LONG = {"claude-haiku-5-5": (100_000, (0.50, 2.50, 0.05))}


# The top model (Fable) is meant only for the tasks a routing table gives it; a report flags it when
# it is over this share of the window's cost (the default).
FABLE_FLAG = 0.25


def fable_share(cost_by_model, total):
    """{"usd", "share", "flag_above", "flagged"} for the Fable models in cost_by_model (model id -> dollars)."""
    usd = sum(v for k, v in cost_by_model.items() if k.startswith("claude-fable"))
    share = usd / total if total else 0.0
    return {"usd": round(usd, 2), "share": round(share, 3), "flag_above": FABLE_FLAG, "flagged": share > FABLE_FLAG}


def _is(model, row):
    """True for the row's own id, a dated snapshot of it (-20251001) or a bracketed variant ([1m])."""
    return bool(re.fullmatch(re.escape(row) + r"(-\d{8})?(\[\w+\])?", model))


def price(model):
    """(input, output, cache read) for a model id, or None when unpriced."""
    for k, v in PRICES.items():
        if _is(model, k):
            return v
    return None


def no_price(unpriced):
    """The words a script's last line adds for models with no row ({model id: requests}); "" when all are priced."""
    return "".join("; no price for %s (%d requests, left out of the total)" % (m, n)
                   for m, n in sorted(unpriced.items()) if not m.startswith("<"))   # <synthetic> is no model


def tiered(model, p, prompt_tokens):
    """p, or the long-prompt tier of p when the model has one and the prompt is over its line."""
    for k, (line, tier) in LONG.items():
        if _is(model, k) and prompt_tokens > line:
            return tier
    return p
