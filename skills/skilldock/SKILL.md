---
name: skilldock
description: >-
  Skilldock links one skill from this repository into the skills home and into
  Claude Code. An old copy moves to skills-backups; nothing is deleted. Cursor
  and Codex read the home, so no second link is made. Use when asked to
  install, update, swap, rename, or retire a skill. Not for packaging
  a skill or finding an outside one.
metadata:
  version: "1.0.0.0"
  updated: "2026-12-14"
  works-with: any agent that reads SKILL.md; the script needs Python 3.9+ and git
---

# Skilldock: install a skill from a skills repository

Installs a skill in one step, and keeps the old one.

The same steps for every install, swap and retire. The script does the moving and
linking; the checks after it stay by hand because they read the host.

## Rules that never move

- Never print, copy or commit a key or credential.
- Delete nothing: an old copy moves to `skills-backups\<name>.pre-<version>`; a junction is
  unlinked, never its target.
- Stop at any key, spend or public face; that is the job's result, not a workaround.

## Steps

1. **Dry run first.** `python -B scripts/install_skill.py <skill> --repo <skills repo> --commit <sha> [--retire <old>] [--selftest "<command>"] --dry-run`
   and read every printed action.
2. **Run it** with the same arguments, without `--dry-run`. It pulls main, checks the
   commit, retires the old skill (junctions unlinked, folder moved to backups), backs up
   any existing copy, links the skill in (it does not copy the body), links it
   into `~\.claude\skills`, runs the self-test, and prints one `RESULT:` line.
   It does not link `~\.cursor\skills` or `~\.codex\skills`, because those
   agents read the skills home and a second link lists the skill twice.
3. **Example checks.** Run any check the job names and note how many passed.
4. **Read the listing back**: open the host's own skill list; the new skill
   appears once with its description, the retired one is gone.
5. **Record it.** If your setup keeps a list of installed skills, update it and commit it.
6. **Report** one line: installed <yes|no>, <old> retired <yes|no>, self-test, example
   checks, listed <yes|no>, landed <commit|no>.

## When it fails

| What happened | Fix |
|---|---|
| `RESULT` says the pull failed | The checkout is not a fast-forward of main. Fix the branch the line names. Do not copy the folder by hand. |
| `RESULT` says an agent path is a real folder | Move that folder aside. The script leaves a real folder in place. Then run it again. |
| The self-test in the `RESULT` line is FAIL | Read the parenthetical. The skill is already linked. Do not make a second copy to get a pass. |

---

<p align="center"><a href="https://mk1made.us">Mk1 made</a></p>
