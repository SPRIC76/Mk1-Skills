# The Proof Pack: Verifox, Failfirst, Browsetest

Proves the work before anyone calls it done.

**[Get them at mk1made.us](https://mk1made.us)** or from the [latest release](https://github.com/SPRIC76/Mk1-Skills/releases/latest). Freeware. Works in any agent that reads `SKILL.md`. [Privacy](https://github.com/SPRIC76/Mk1-Skills/blob/main/PRIVACY.md)

An agent skill pack. A skill is a set of written instructions an AI assistant, such as Claude Code, Codex or Cursor, loads to do one job well. These three share one aim: an assistant verifies its own work before it says "done", and leaves evidence someone else can re-read. Each works installed alone.

## What's inside

| Skill | What it does | Core question |
|-------|--------------|---------------|
| [Verifox](../../skills/verifox/SKILL.md) | Proves your work before you call it done. | Did I drive it the way a user does, and read the result back? |
| [Failfirst](../../skills/failfirst/SKILL.md) | Writes tests that actually go red when it breaks. | Would this test go red if the thing it guards broke? |
| [Browsetest](../../skills/browsetest/SKILL.md) | Measures the page instead of trusting the screenshot. | Did I measure the rendered page, or guess from the stylesheet? |

Each skill works alone. Together, Verifox names what to check, and Browsetest and Failfirst keep that check honest.

## Install

Each skill is a self-contained folder in the Agent Skills format: `SKILL.md`, with `scripts/`, `reference/` or `templates/` beside it where it needs them.

1. Download any of the three from [mk1made.us](https://mk1made.us) or the [latest release](https://github.com/SPRIC76/Mk1-Skills/releases/latest), or copy its folder from [`skills/`](../../skills/).
2. Copy any one of `verifox/`, `failfirst/` and `browsetest/`, or all three, into a skills folder your agent reads. The shared one comes first: `~/.agents/skills/` for every project, or a project's own `.agents/skills/` for that project alone.

Some hosts read their own folder as well, or take an uploaded package. These are examples only, not a list of what is supported; any agent that reads `SKILL.md` folders can use the skills, from the folder its documentation names:

| Host (example) | Where the skill folders go |
|----------------|----------------------------|
| Codex | `~/.agents/skills/` or a repository's `.agents/skills/` |
| Claude Code | `~/.claude/skills/` or a project's `.claude/skills/` |
| Cursor | `~/.cursor/skills/` or a project's `.cursor/skills/` |
| A host that takes uploads (claude.ai, for example) | Zip each skill folder as `<name>.skill`, with `<name>/SKILL.md` at its root, and upload it |

## Requirements

- **Python 3.10+** for `verifox/scripts/featuremap.py` and `failfirst/scripts/floor_guard.py`. Standard library only.
- **git** for Verifox's comparisons and staleness check, and for Failfirst's floor guard.
- **Optional, not included:** a judge client, which Verifox's `--judge` and its decision at `--record` use as a decision layer. Install one beside `verifox/` as `judge-client/scripts/judge.py`, with the key it reads (`verifox/reference/judge.md`). Without it, everything else runs, and those two say by name that they did not judge.

## The skills

### Verifox

Proves your work before you call it done.

**What it does:** a feature map of every capability, from the user's side and the developer's; four evidence grades (DRIVEN, TESTED, ASSERTED, UNKNOWN); a proof store; branch, commit and production comparison.

### Failfirst

Writes tests that actually go red when it breaks.

**What it does:** re-injection probes, which put the defect back on purpose and watch the check fail; the mutation check before a test file is finished; and a floor guard that lists every place a change lowered the test floor (a new skip, a lost assertion, a loosened threshold, a CI step gone), with a ratchet ledger.

### Browsetest

Measures the page instead of trusting the screenshot.

**What it does:** layout, color, contrast and typography read from the live page, and a page's first load played frame by frame.

## License

Freeware: each skill folder carries its `LICENSE`. Copyright (c) 2026 MK1 Enterprise. Free to download and use; please link to [mk1made.us](https://mk1made.us) rather than rehosting.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
