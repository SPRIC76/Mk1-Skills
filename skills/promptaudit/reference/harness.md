# Harness patterns and keep list

Derived from Anthropic's "Unhobbling agent harnesses" (claude.dev, 2026-12-08, read that day) and from its guidance pages on verification, effort and sub-agents. Rewritten as a portable checklist. The article's cost figures come from a small support-desk benchmark its authors built and seeded themselves; treat them as direction, and measure on the owner's own work before keeping a change.

A harness is everything around the model: the instruction files, the tools, the code that starts and stops runs, the sub-agents, the limits. Structure is added to cover a gap in a model. When the model closes the gap, the structure stays behind as cost. The right amount differs by model, so a harness that serves several models needs more than one setting.

## Three groups, nine patterns

| Group | Pattern | What it looks like | Why it no longer fits a frontier model | Fix |
|---|---|---|---|---|
| A. Patching a closed gap | Verification ritual | "double-check", a forced second lookup after each action | The model checks its own work; the ritual buys repeat calls (article: +23% cost, no gain) | Verify finished work once, against stated completion criteria |
| A | Redundant review | A reviewer or evaluator after every stage or tool call | Long tasks hold together now (article: +89% cost, no gain) | One completion check on the finished work; send back specific failures; cap retries |
| A | Reasoning scaffold | Forced thinking tags, a think tool, "write out your reasoning" | Thinking is built in; some requests for visible reasoning are declined | Delete; use the effort setting |
| B. Saying how to solve it | Fixed process | Step lists and hard rules for work the model can judge from context | A rule decided in advance is wrong for the case it did not foresee | Give the goal, the reason and the completion criteria; keep steps only where order or completeness matters |
| B | Narrow tools | Many single-purpose tools, each one action | The tool's author capped what can be done | General tools with simple interfaces (shell, SQL, git); keep a narrow tool that enforces a boundary or that testing shows helps |
| B | Mis-set sub-agents | Required delegation, fixed specialist roles, forced context splits | The model delegates when it pays; a mandate doubles the context and the lookups (article: +55%) | Offer the sub-agent, say when it is worth it, let the agent divide work by the context each part needs |
| C. Hiding or bending signals | Small or hidden budget | A token or spend cap the agent is not told, or one sized for an older model | It is cut off mid-task, or wraps up early (article: 41% against 100% finished) | Show the real limit; say whether to finish quickly or use it; keep the hard cap as a backstop |
| C | No clock | A timeout with no elapsed time the agent can read | It starts work it cannot finish, or stops with time left | Show elapsed time against the limit |
| C | Boosters | IMPORTANT, MUST, CRITICAL, "be extra careful", and lowercase absolutes used for weight ("never", "no exceptions" on preferences) | An uncalibrated effort signal; when everything is absolute the true limits are hidden (article: +11%) | Set effort with the platform's control; raise effort before adding instructions; keep absolutes for true limits |

## What is missing, not what is extra

An unattended run needs a way to say that its environment is broken: a file that is not there, a credential that fails, a tool that returns nothing with no error. Without it the run works around the fault and the owner never learns of it. Check that one exists, that the prompt names it, and that someone reads what it collects. Kept reports are evidence for the next audit.

## Keep list

Not every piece of structure is a patch. Keep, however much a pattern matches:

- Required approvals and hard limits: credentials, spend, destructive or irreversible steps, anything public, a host's own permission check.
- Rules that protect meaning and not effort: quoting the owner exactly, privacy, what may leave the project.
- Structure that covers a gap the model still has: no memory across sessions (so a status is re-read at its source), no view of another machine, no knowledge of what changed since training.
- Checks that live in code and return a specific failure. These are the completion check the guidance asks for.
- Steps whose order is the point: a lock before a write, a pull before an edit, a backup before a risky change.
- Structure for the weaker models in the same system. A step list that hobbles the strongest model can be what keeps a small one on track. Split the rules by tier instead of loosening them for all.
- A stated preference of the owner about how answers look. That is taste, not a patch.

## Triage

One entry per finding: the item; group A, B or C; severity (high: a large cost or a ceiling on what the agent can do; medium; low); the exact text or code with `file:line` and the expected effect on cost, time, accuracy or autonomy; and one action: remove, relax, replace with something lighter, or keep with the reason. Where the item is the owner's own stated rule, quote the rule and bring the change to the owner as a choice; do not apply it.

## Measure

A removal is a guess until measured. Run the owner's cases before and after, one change at a time, and compare score and cost. Keep a change when the score holds and the cost falls. Where there are no cases, write three from real past failures first. On Claude Code, the maker's own commands give a second reading to compare with: `/doctor prompt-audit` for instruction files and skills, `/claude-api prompt-audit` and `/claude-api harness-audit` for a custom harness (update Claude Code first; the commands track current guidance).
