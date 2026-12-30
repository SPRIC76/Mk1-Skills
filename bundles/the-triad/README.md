# The Triad: DevCom5, Synk182, Solid8

Clears up duplicate copies without losing a word. Nothing changes until you say yes.

**[Get it at mk1made.us](https://mk1made.us)** or from the [latest release](https://github.com/SPRIC76/Mk1-Skills/releases/latest). Freeware. Works in any agent that reads `SKILL.md`. [Privacy](https://github.com/SPRIC76/Mk1-Skills/blob/main/PRIVACY.md)

An agent skill pack. A skill is a set of written instructions an AI assistant, such as Claude Code, Codex or Cursor, loads to do one job well. These three keep projects **understood**, **in sync**, and **lean**. Each works installed alone. Installed together, they can share state through a project's `docs/PULSE.json`; that is optional.

## What's inside

| Skill | Alias | Role | Core question |
|-------|-------|------|---------------|
| [DevCom5](#devcom5-logger) | Logger | Docs, audit, comms | What does this project know about itself? |
| [Synk182](#synk182-the-symphonous-strategist) | Symphonous Strategist | Agreement between two copies | Are the copies in agreement? |
| [Solid8](#solid8-the-shrinksmith-alchemist) | Denser / Shrinksmith | Consolidation | What can be unified without losing meaning? |

**Versions:** DevCom5 1.4 · Synk182 3.4 · Solid8 1.4 · Trifecta Protocol 3.0.

## Install

Each skill is a self-contained folder in the Agent Skills format: `SKILL.md`, with `references/` and `scripts/` beside it.

1. Unzip the download.
2. Copy any one of `devcom5/`, `synk182/` and `solid8/`, or all three, into a skills folder your agent reads. The shared one comes first: `~/.agents/skills/` for every project, or a project's own `.agents/skills/` for that project alone.

Some hosts read their own folder as well, or take an uploaded package. These are examples only, not a list of what is supported; any agent that reads `SKILL.md` folders can use the skills, from the folder its documentation names:

| Host (example) | Where the skill folders go |
|----------------|----------------------------|
| Codex | `~/.agents/skills/` or a repository's `.agents/skills/` |
| Claude Code | `~/.claude/skills/` or a project's `.claude/skills/` |
| Cursor | `~/.cursor/skills/` or a project's `.cursor/skills/` |
| A host that takes uploads (claude.ai, for example) | Zip each skill folder as `<name>.skill`, with `<name>/SKILL.md` at its root, and upload it |

## Requirements

- **Python 3.10+**, optional, for `synk182/scripts/synk_engine.py` and `solid8/scripts/denser_engine.py`. Standard library only.
- With no skill system at all, the workflow docs and the scripts still work by hand.

## Safety

These skills **guide an AI agent**. They do not auto-run destructive actions.

- **Synk182** and **Solid8** require explicit user approval for merges and consolidation.
- Synk182's engine writes nothing until it applies plan items you approved, backs up each file first, refuses an item whose path leaves the copies or whose target changed since the plan was written, and never writes, backs up, restores or deletes through a junction or link.
- Archives are written under `[project]/ARCHIVE/` before risky operations.
- Review archives and proposals before deleting anything.

## Using them together

Optional. Each skill works alone. Where more than one is installed, these orders suit most projects:

- **All three:** DevCom5 (Cartographer) → Synk182 → Solid8 → DevCom5 (Architect)
- **Docs + lean:** DevCom5 → Solid8 → DevCom5
- **Docs + sync:** DevCom5 (Cartographer) → Synk182 → DevCom5 (Architect)
- **Sync + lean:** Synk182 → Solid8

Optional protocol for shared state: each skill's `references/TRIFECTA_PROTOCOL.md`.

## The skills

### DevCom5: Logger

What the project knows about itself.

> *Far from the woods and a lager, look farther. One might never glimpse a forest through the trees, never stood tall, aye, they'd bend at their knees*

**Modes:** Cartographer (read/diagnose) · Architect (5-doc system) · Scribe (proposals, specs, internal comms).

**What it does:**

- Reads as deep as the project needs, and goes deeper when it finds more
- Five-document framework in `/docs`: INDEX, ARCHITECTURE, USER_EXPERIENCE, PLANNING, HISTORY
- Maintains a project's existing documentation system instead of creating a parallel one
- Status: `📡 DevCom5: [staleness] | Depth: … | Docs: [n/5]`

**Use it for:** `devcom5`, `dc5`, `logger`, documentation, project status, catch-up, README and changelog updates, proposals, updates on progress, plans and problems, newsletters, and more (see the description in `devcom5/SKILL.md`).

**Not for:** proving a change works or grading its evidence (a verification tool), a person's own knowledge base outside a project (a knowledge-search skill), rendering diagrams (a diagramming skill).

**Files:** `devcom5/references/`: audit protocol, universal template, comms formats.

### Synk182: The Symphonous Strategist

Keeps two copies in agreement. Writes nothing until you approve, and backs up each file first.

> *Categorically and formally formulated to link between sink, sync, and Blink182*

**What it does:**

- Any two copies of a project: a sandbox or upload, a mounted or synced folder, a git worktree, another machine's copy, a deployed copy
- Shows how far apart the copies are before anything moves, and asks before every merge
- Backs up every file before overwriting (`[project]/ARCHIVE/synk-[timestamp]/`, with manifest and rollback notes), applies only approved items, and rolls back any copy that fails verification
- Status: `🔄` for scans, rigor shifts, completion

**Not for:** single-file edits, in-directory moves, redundancy inside one copy (a consolidation tool), git branch merges (git), repo and worktree rules (your repository's own rules), what a version can do rather than what its files hold (a verification tool).

**Files:** `synk182/scripts/synk_engine.py`:

```bash
python synk182/scripts/synk_engine.py USER_COPY WORKING_COPY                    # dashboard, read-only
python synk182/scripts/synk_engine.py USER_COPY WORKING_COPY --plan plan.json   # numbered plan, nothing written
python synk182/scripts/synk_engine.py USER_COPY WORKING_COPY --apply plan.json --approve 2,5
```

### Solid8: The Shrinksmith Alchemist

Unifies without losing meaning. Archive first.

**Call me Denser** if it's not getting through.

> *"Similar to a dancer phonetically, although I'm not a dancer. I do not dance, nor will I chance to lapse with you in proper trance."*

**What it does:**

- Three laws: no delete without approval, lossless merge, archive first
- Finds version (`_v2`), copy (`- Copy`, `(2)`) and backup (`.bak`, `.old`) sprawl, and leaves archive and staging folders alone
- **Solid8** = solid + ∞ rotated: tames endless project entropy
- Status: `⚗️`

**Not for:** two copies of a project (a two-copy sync tool), vetting or absorbing an outside tool as your own (a tool-vetting workflow), memory notes (a memory-consolidation tool).

**Files:** `solid8/scripts/denser_engine.py` (read-only analysis; archives before any change):

```bash
python solid8/scripts/denser_engine.py <target_dir> [--details N] [--json proposal.json]
```

## License

Freeware: each skill folder carries its `LICENSE`. Copyright (c) 2026 MK1 Enterprise. Free to download and use; please link to [mk1made.us](https://mk1made.us) rather than rehosting it. Copies released under MIT before this license keep it.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a> · The Triad · Freeware</p>
