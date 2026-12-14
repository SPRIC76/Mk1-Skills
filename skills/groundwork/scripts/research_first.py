#!/usr/bin/env python3
# Groundwork 1.0.0.0 | Python 3.10+ standard library
"""A per-prompt hook: when a prompt asks for something to be built or made, say what comes first.

A host runs this on every prompt (Claude Code: UserPromptSubmit), with the event as JSON on stdin. It reads
only the prompt. When the prompt asks to build, make or change something it prints a short note that the
research comes first, with the existing-assets step added for work that makes media. Anything else prints
nothing. It never blocks a prompt, never edits a file, never reaches the network, and always exits 0.

  python research_first.py < event.json
  python research_first.py --session < event.json   # a host that can add context only when a session starts
                                                    # (Cursor: sessionStart): the note as {"additional_context": ...}
  python research_first.py --selftest
"""
import json
import re
import sys

BUILD = re.compile(r"\b(build|make(?! sure\b)|create|implement|design|develop|write|rebuild|redesign|improve|add|"
                   r"craft|generate|produce|draw|model|animate|compose)\b", re.I)
PASTED = re.compile(r"<(pasted_content|cross-session-message|task-notification)\b[^>]*>.*?</\1\b[^>]*>", re.S)
NOT_THE_PERSON = re.compile(r"^\s*(\[SYSTEM NOTIFICATION\b|Another Claude session sent a message)", re.I)
OWN_WORDS = 1500  # a prompt longer than this is mostly a document; only its two ends can be the ask
MEDIA = re.compile(r"\b(textur\w+|sprites?|animat\w+|rigg?(?:ing|ed|s)?|mesh(?:es)?|spell effects?|vfx|"
                   r"particle effects?|shaders?|3d models?|sound effects?|sfx|voice lines?|blender|armou?r|"
                   r"weapons?|gear|equipment|game assets?|art assets?|concept art|illustrations?|icon sets?)\b", re.I)
NOTE = ("Research first (a standing rule; done without asking): before anything is built, "
        "1) ask the notes already kept on this subject, 2) find today's best methods, standards and existing "
        "work that already reach the result, opening each source you will build on, 3) record each as adopt, "
        "adapt or skip with the reason, in the plan's Prior art. When the work is complex or multi-step, use the "
        "groundwork skill: plan_check.py must pass before the first edit, and its --capture keeps what you found; "
        "a small job or single-step change just gets done once the research is in. Helpers (sub-agents) are "
        "offered when they fit, never required.")
MEDIA_NOTE = (" This work makes media: also learn how it is made and applied in the product itself, then gather "
              "existing assets that can be used (each with its license) and references from the product and "
              "from real life, in the plan's Existing assets, before making anything new.")


def own_words(prompt):
    """The part of a prompt the person wrote: pasted blocks, another agent's message and a background-task
    notice out, and of a long document only its two ends."""
    if NOT_THE_PERSON.match(prompt or ""):
        return ""
    text = PASTED.sub(" ", prompt or "").strip()
    return text if len(text) <= OWN_WORDS else text[:300] + " " + text[-300:]


def note(prompt):
    prompt = own_words(prompt)
    if not prompt or len(prompt) < 12 or not (BUILD.search(prompt) or MEDIA.search(prompt)):
        return ""
    return NOTE + (MEDIA_NOTE if MEDIA.search(prompt) else "")


SESSION_NOTE = ("Standing rule for this session, whenever a prompt asks for something to be built, made or changed. "
                + NOTE + MEDIA_NOTE.replace(" This work makes media:", " When the work makes media (art, animation, "
                                            "effects, textures, gear, sound, models):"))


def selftest():
    cases = [("make the spell effects for the fire mage", True, True),
             ("retexture the gear and equipment", True, True),
             ("rebuild the rule-set engine to frontier density", True, False),
             ("what time is the dispatch pass?", False, False),
             ("yes", False, False),
             # 2026-12-08: the three misfires seen in one session, kept as cases
             ("Hillclimb our changes, make sure they're effective/optimal.", False, False),
             ('<pasted_content id="a1">\n' + "You design, build and write tools. " * 80
              + '\n</pasted_content id="a1">', False, False),
             ("Rules I keep. " * 60 + "Agents build, make and add things. " + "More rules. " * 200, False, False),
             ('rebuild the hook so it reads less\n<pasted_content id="a1">\n' + "background text. " * 200
              + '\n</pasted_content id="a1">', True, False),
             # 2026-12-08: another agent's message and a background-task notice are not the person asking
             ('Another Claude session sent a message:\n<cross-session-message from="x" from-name="y">\n'
              "not me: I am doing a gear fit and will build nothing there.\n</cross-session-message>", False, False),
             ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event.\n"
              "<task-notification>\n<summary>Agent \"model the armor\" finished</summary>\n</task-notification>",
              False, False)]
    bad = 0
    ok = "Research first" in SESSION_NOTE and "existing assets" in SESSION_NOTE and "complex or multi-step" in NOTE
    bad += not ok
    print(("ok   " if ok else "FAIL ") + "the session note carries both parts")
    ok = "complex or multi-step" in NOTE and "small job" in NOTE and "never required" in NOTE
    bad += not ok
    print(("ok   " if ok else "FAIL ") + "the written plan and helpers are for work that calls for them")
    for prompt, fires, media in cases:
        got = note(prompt)
        ok = bool(got) == fires and (MEDIA_NOTE in got) == media
        bad += not ok
        print(("ok   " if ok else "FAIL ") + " ".join(prompt.split())[:70])
    print(f"RESULT: {'PASS' if not bad else 'FAIL'} {len(cases) + 1 - bad}/{len(cases) + 1} checks")
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--session" in argv:
        try:
            sys.stdin.read()
        except Exception:  # noqa: BLE001
            pass
        sys.stdout.write(json.dumps({"additional_context": SESSION_NOTE}) + "\n")
        return 0
    try:
        event = json.loads(sys.stdin.read() or "{}")
        text = note(str(event.get("prompt") or "")) if isinstance(event, dict) else ""
        if text:
            sys.stdout.write(text + "\n")
    except Exception:  # noqa: BLE001 - a note must never stop a prompt
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
