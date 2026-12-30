# Hotswap 1.0.0.1 | Python 3.9+, git
"""Install, update, swap or retire a skill from a skills repository.

Steps, in order:
  1. pull the repository's main and check it holds the named commit
  2. on a swap: unlink the old skill's junctions (never their target),
     then move the old folder to skills-backups as <old>.pre-<version>
  3. if the home is this checkout, leave it; that folder is the body
  4. otherwise link the skill folder into the skills home (an old real
     copy is moved to skills-backups first, never deleted)
  5. symlink it into Claude Code. Cursor and Codex read the skills home,
     so a second link lists the skill twice and is not made.
     Pass --agent-dir to link an extra folder.
  6. run the self-test command, if one is given
  7. print one RESULT line
Nothing is ever deleted: an old copy is moved, a junction is unlinked.
--dry-run prints every action and changes nothing.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get("USERPROFILE", str(Path.home())))
DEFAULT_SKILLS_HOME = HOME / ".agents" / "skills"
DEFAULT_BACKUPS = HOME / ".agents" / "skills-backups"
DEFAULT_AGENT_DIRS = [HOME / ".claude" / "skills"]


def say(dry, text):
    print(("DRY " if dry else "DO  ") + text)


def is_junction(p: Path) -> bool:
    try:
        return p.is_junction() if hasattr(p, "is_junction") else bool(os.readlink(p))
    except (OSError, ValueError):
        return False


def is_link(p: Path) -> bool:
    """A symlink or a junction. A real folder is neither."""
    try:
        if p.is_symlink():
            return True
        return is_junction(p)
    except (OSError, ValueError):
        return False


def points_at(link: Path, src: Path) -> bool:
    try:
        return Path(link).resolve() == Path(src).resolve()
    except OSError:
        return False


def skill_version(folder: Path) -> str:
    md = folder / "SKILL.md"
    if not md.exists():
        return "unknown"
    m = re.search(r'^\s*version:\s*"?([^"\s]+)"?', md.read_text(encoding="utf-8", errors="replace"), re.M)
    return m.group(1) if m else "unknown"


def free_backup(backups: Path, name: str, ver: str) -> Path:
    target = backups / f"{name}.pre-{ver}"
    n = 2
    while target.exists():
        target = backups / f"{name}.pre-{ver}-{n}"
        n += 1
    return target


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def same_place(src, dst) -> bool:
    """True when both paths are the checkout, so a copy would duplicate the body."""
    try:
        return Path(src).resolve() == Path(dst).resolve()
    except OSError:
        return False


def link_dir(src, dst) -> None:
    """Point dst at src. The body stays in src."""
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    target = str(src.resolve())
    if os.name == "nt":
        code, msg = run(["cmd", "/c", "mklink", "/J", str(dst), target])
        if code:
            raise RuntimeError(msg)
        return
    os.symlink(target, dst, target_is_directory=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("skill", help="folder name of the skill in the repository")
    ap.add_argument("--repo", required=True, help="local checkout of the skills repository")
    ap.add_argument("--commit", help="the commit main must hold")
    ap.add_argument("--retire", help="old skill this one replaces (swap or rename)")
    ap.add_argument("--selftest", help="self-test command, run from the installed folder")
    ap.add_argument("--skills-home", default=str(DEFAULT_SKILLS_HOME))
    ap.add_argument("--backups", default=str(DEFAULT_BACKUPS))
    ap.add_argument("--agent-dir", action="append", help="agent skills folder to junction into (repeatable)")
    ap.add_argument("--no-pull", action="store_true", help="skip the pull (repository already current)")
    ap.add_argument("--dry-run", action="store_true", help="print every action, change nothing")
    a = ap.parse_args()

    dry = a.dry_run
    repo, home, backups = Path(a.repo), Path(a.skills_home), Path(a.backups)
    agent_dirs = [Path(d) for d in a.agent_dir] if a.agent_dir else DEFAULT_AGENT_DIRS
    src, dst = repo / a.skill, home / a.skill
    out = {"installed": "no", "retired": "n/a", "selftest": "n/a"}

    def finish(code, note=""):
        retired = f", {a.retire} retired {out['retired']}" if a.retire else ""
        mode = "dry run" if dry else "run"
        print(f"RESULT: {mode}: {a.skill} installed {out['installed']}{retired}, "
              f"self-test {out['selftest']}{', ' + note if note else ''}; "
              "reading the listing back and recording it are the next steps by hand")
        return code

    # 1. pull
    if not a.no_pull:
        say(dry, f"git -C {repo} pull --ff-only origin main")
        if not dry:
            code, msg = run(["git", "-C", str(repo), "pull", "--ff-only", "origin", "main"])
            if code:
                return finish(1, f"pull failed: {msg.splitlines()[-1] if msg else code}")
    if a.commit:
        say(dry, f"check main holds {a.commit}")
        code, _ = run(["git", "-C", str(repo), "merge-base", "--is-ancestor", a.commit, "HEAD"])
        if code:
            return finish(1, f"main does not hold {a.commit}")
    if not (src / "SKILL.md").exists():
        return finish(1, f"{src} has no SKILL.md")

    # 2. retire the old skill on a swap
    if a.retire:
        old = home / a.retire
        if not old.exists() and not any((d / a.retire).exists() or is_link(d / a.retire) for d in agent_dirs):
            say(dry, f"{a.retire} not in the home or any agent folder; already retired")
        for d in agent_dirs:
            j = d / a.retire
            if is_link(j):
                say(dry, f"unlink {j} (target kept)")
                if not dry:
                    os.rmdir(j) if is_junction(j) else os.unlink(j)
            elif j.exists():
                return finish(1, f"{j} is a real folder, not a junction; left alone")
        if old.exists():
            tgt = free_backup(backups, a.retire, skill_version(old))
            say(dry, f"move {old} -> {tgt}")
            if not dry:
                backups.mkdir(parents=True, exist_ok=True)
                shutil.move(str(old), str(tgt))
            out["retired"] = "yes"
        else:
            out["retired"] = "already"

    # 3 and 4. The home holds a link to the checkout, not a second copy of the body.
    if same_place(src, dst):
        say(dry, f"{dst} is the checkout; not copied")
        out["installed"] = "already-home"
    elif (dst.exists() or is_junction(dst)) and is_junction(dst) and dst.resolve() == src.resolve():
        say(dry, f"{dst} already links the checkout; kept")
        out["installed"] = "linked"
    else:
        if dst.exists() or is_junction(dst):
            tgt = free_backup(backups, a.skill, skill_version(dst))
            say(dry, f"move existing {dst} -> {tgt}")
            if not dry:
                backups.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(tgt))
        say(dry, f"link {src} -> {dst} (version {skill_version(src)})")
        if not dry:
            try:
                link_dir(src, dst)
            except RuntimeError as exc:
                return finish(1, f"link failed: {exc}")
        out["installed"] = "linked" if not dry else "would"

    # 5. Link each agent that does not already read the home. A real folder is left alone.
    for d in agent_dirs:
        j = d / a.skill
        if is_link(j) and points_at(j, src):
            say(dry, f"link {j} already points at the skill; kept")
            continue
        if is_link(j):
            return finish(1, f"{j} links somewhere else; left alone")
        if j.exists():
            return finish(1, f"{j} is a real folder; move it aside before linking")
        say(dry, f"link {j} -> {src}")
        if not dry:
            try:
                link_dir(src, j)
            except RuntimeError as exc:
                return finish(1, f"link failed: {exc}")

    # 6. self-test
    if a.selftest:
        say(dry, f"self-test in {dst}: {a.selftest}")
        if not dry:
            code, msg = run(a.selftest, cwd=str(dst)) if os.name != "nt" else run(["cmd", "/c", a.selftest], cwd=str(dst))
            last = msg.splitlines()[-1] if msg else ""
            out["selftest"] = ("pass" if code == 0 else "FAIL") + (f" ({last[:80]})" if last else "")
            if code:
                return finish(1)
        else:
            out["selftest"] = "would run"

    return finish(0)


if __name__ == "__main__":
    sys.exit(main())
