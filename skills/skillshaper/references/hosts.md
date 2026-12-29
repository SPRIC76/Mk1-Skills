# What a host does with a skill

Version 1.0, 2026-12-15. Read this when a skill validates but does not fire on one host, or before a description, a name or a body is changed to suit a host. Each row was read from that host's own pages on the date shown; a host changes these without notice, so read its page again before relying on a number.

## What the model sees before it picks

| Host | The catalog holds | Budget | When it overflows | Read |
|---|---|---|---|---|
| Agent Skills specification | name and description | description at most 1,024 characters | not said | agentskills.io/specification, 2026-12-15 |
| Claude Code | every name; descriptions while they fit | about 1% of the model's context window; one entry's text cut at 1,536 characters | descriptions are dropped, least-used skill first; the names stay | code.claude.com/docs/en/skills, 2026-12-15 |
| Codex | names and file paths only by default since CLI 0.176 (December 2026); descriptions when `omit_skill_descriptions = false` is set under `[features]` in `~/.codex/config.toml` | about 2% of the context window, or 8,000 characters when the window is unknown | descriptions are shortened, then skills are left out with a warning | developers.openai.com/codex/skills and openai/codex issue 67374, 2026-12-15 |

What follows from it:

- Put the job and its when-line in the first sentence of the description. A cut keeps the start.
- On a host that lists names only, the name is the whole trigger. A name that does not say the job fires only when someone types it. Say so in the install note, with that host's switch.
- A skill nobody uses still costs its line on every turn. A host that reports use per skill (Claude Code: `/skill-doctor`) says which lines to turn off.

## What stays after the skill is loaded

| Host | Rule | Read |
|---|---|---|
| Agent Skills specification | body under 500 lines and about 5,000 tokens; references one level deep | agentskills.io/specification, 2026-12-15 |
| Claude Code | the body enters the conversation once and is not read again; after the conversation is compacted, only the first 5,000 tokens of each loaded skill are kept, 25,000 across all of them, newest first | code.claude.com/docs/en/skills, 2026-12-15 |

What follows from it: the steps that must hold for the whole task go at the top of the body, and a body over about 5,000 tokens moves its depth into references.

## What a host refuses

| Host | Refuses | Read |
|---|---|---|
| A host that installs by upload (claude.ai, the Skills API) | any frontmatter key other than `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` | code.claude.com/docs/en/skills, 2026-12-15 |
| Claude Code | nothing: an unknown key is ignored, and frontmatter that does not parse loads the body with no description, so the skill never fires by itself | the same page |

The validator already stops on the first row. Keys one host adds (`when_to_use`, `paths`, `context`, `model`, `effort`, `hooks`, `disable-model-invocation` on Claude Code; `agents/openai.yaml` beside SKILL.md on Codex) stay out of a skill meant for every host.

## A second opinion

Each is optional; this skill's validator needs none of them.

| Check | Command |
|---|---|
| The specification's own reference validator | `skills-ref validate <skill-folder>` |
| Claude Code's frontmatter check, version 2.1.233 or later | `claude plugin validate <skills-folder>` |
