# MK1 skills

Agent skills by MK1. A skill is a set of written instructions an AI assistant, such as Claude Code, Codex or Cursor, loads to do one job well. Each one works alone, in any assistant that reads `SKILL.md`.

**[Get them at mk1made.us](https://mk1made.us)**, the home of every release, or from the [latest release](https://github.com/SPRIC76/Mk1-Skills/releases/latest). Freeware. [Privacy](PRIVACY.md)

This repository holds the released copies only, so skill directories and agents can find them.

## Start here

| Skill | What it does |
|-------|--------------|
| [Skillshaper](skills/skillshaper/SKILL.md) | Gets any skill ready for any agent. |
| [Promptaudit](skills/promptaudit/SKILL.md) | Finds instructions that went stale. |
| [Hillgate](skills/hillgate/SKILL.md) | Proves a change helped before you keep it. |

## All twenty-one, by what they do

Every skill has its own download. A pack is a set that also comes as one download.

### Shape the instructions

| Skill | What it does |
|-------|--------------|
| [Skillshaper](skills/skillshaper/SKILL.md) | Gets any skill ready for any agent. |
| [Promptaudit](skills/promptaudit/SKILL.md) | Finds instructions that went stale. |
| [Hillgate](skills/hillgate/SKILL.md) | Proves a change helped before you keep it. |
| [Leanload](skills/leanload/SKILL.md) | Keeps every turn's instructions lean. |
| [Unhinderharness](skills/unhinderharness/SKILL.md) | Audits your whole agent setup in one pass. |

### Plan before you build

| Skill | What it does |
|-------|--------------|
| [Groundwork](skills/groundwork/SKILL.md) | Plans and researches a task before anything is built. |
| [Builtin](skills/builtin/SKILL.md) | Keeps your setup on top of the platform, never rebuilding it. |
| [Wordkeep](skills/wordkeep/SKILL.md) | Keeps your words whole and turns repeats into tools. |

### Prove the work

All six also come as one plugin.

| Skill | What it does |
|-------|--------------|
| [Statewise](skills/statewise/SKILL.md) | Draws a flow, then proves it can't break. |
| [Verifox](skills/verifox/SKILL.md) | Proves your work before you call it done. |
| [Failfirst](skills/failfirst/SKILL.md) | Writes tests that actually go red when it breaks. |
| [Browsetest](skills/browsetest/SKILL.md) | Measures the page instead of trusting the screenshot. |
| [Ripplemap](skills/ripplemap/SKILL.md) | Shows what a change can break before you make it. |
| [Leakproof](skills/leakproof/SKILL.md) | Finds what your public face shouldn't show. |

Verifox, Failfirst and Browsetest each work alone, and they work well together: Verifox names what to check, and Browsetest and Failfirst keep that check honest.

### Keep the project in order

| Skill | What it does |
|-------|--------------|
| [The Triad](bundles/the-triad/README.md) (pack) | Clears up duplicate copies without losing a word. Nothing changes until you say yes. |
| [DevCom5](skills/devcom5/SKILL.md) | What the project knows about itself. |
| [Synk182](skills/synk182/SKILL.md) | Keeps two copies in agreement. Writes nothing until you approve, and backs up each file first. |
| [Solid8](skills/solid8/SKILL.md) | Unifies without losing meaning. Archive first. |
| [Hotswap](skills/hotswap/SKILL.md) | Installs a skill in one step, and keeps the old one. |

### Watch the spend

| Skill | What it does |
|-------|--------------|
| [Routecraft](skills/routecraft/SKILL.md) | Sends each task to the cheapest model that passes. |
| [Creditrun](skills/creditrun/SKILL.md) | Spends the month's credit, never a cent over. |
| [Costcatch](skills/costcatch/SKILL.md) | Shows where your agent's money goes. |

## Install

Each folder under `skills/` is a self-contained skill in the Agent Skills format: a `SKILL.md`, the files it runs, and its license.

1. Download a skill from [mk1made.us](https://mk1made.us) or the [latest release](https://github.com/SPRIC76/Mk1-Skills/releases/latest), or copy its folder from `skills/`.
2. Put the folder in a skills folder your agent reads. The shared one comes first: `~/.agents/skills/` for every project, or a project's own `.agents/skills/` for that project alone.

Some hosts read their own folder as well, or take an uploaded package. These are examples only, not a list of what is supported; any agent that reads `SKILL.md` folders can use the skills, from the folder its documentation names:

| Host (example) | Where the skill folders go |
|----------------|----------------------------|
| Codex | `~/.agents/skills/` or a repository's `.agents/skills/` |
| Claude Code | `~/.claude/skills/` or a project's `.claude/skills/` |
| Cursor | `~/.cursor/skills/` or a project's `.cursor/skills/` |
| A host that takes uploads (claude.ai, for example) | Upload the skill's `.skill` file |

## License

Freeware: see [LICENSE](LICENSE). Copyright (c) 2026 MK1 Enterprise. Free to download and use; please link to [mk1made.us](https://mk1made.us) rather than rehosting.

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
