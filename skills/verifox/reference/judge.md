# The judge in Verifox: the one question, and when its number may gate

Verifox can ask an optional judge one kind of question: **would reading back this
entry's `observable` show whether its `intent` was met?** That is the Intended bar.
No test suite checks it, because the suite was written from the same reading as the
code. Everything else is code's job.

## Plugging in a judge

A judge is any model or service that answers a yes/no question with a probability of
yes. Verifox reaches it through one client, not included in this pack, installed
beside this skill in the same skills folder as `judge-client/scripts/judge.py`. The
client holds the model pin, the key, the retries and its own question lint; Verifox
holds only the question and the routing. One judge that fits is Jev, TypeSafe's
decision model, through its own client.

The client is a Python module with four names:

| Name | What Verifox expects |
|---|---|
| `lint(questions)` | A list of problems, empty when every question can be asked. Each problem reads `<id>: <why>`. |
| `ask(state, questions)` | One request for every question. Returns `{"answers": {<id>: {"noul": <probability of yes>}}, "model": <name>, "ms": <time>, "usage": {"input_tokens": <n>}}`. |
| `Refused` | Raised when the client will not send the request as written. |
| `Unavailable` | Raised when the judge cannot be reached or gives no answer. |

Each question is a mapping: `{"type": "noul", "instructions": {"intent", "observable", "question"}, "criteria": {"true", "false"}}`.
`noul` is the probability of yes; 0.5 means torn, not "medium confidence".

## What `--judge` adds

| What `--judge` does | Why |
|---|---|
| Narrow questions, ONE request: every entry goes in one call | one state, many small judgments, combined by code |
| Inline the text: each question carries its own `intent` and `observable` as named fields | a judge answers what was typed, never what an index points at |
| The judge decides, code computes: the two thresholds below live in `featuremap.py`; the judge only returns a probability | routing stays testable |
| An entry the client's lint refuses is listed as not judged, by name | nothing is dropped silently |
| No client beside the skill means nothing is asked, and it says so | everything else runs without it |

## The gate: not yet

| Probability of yes | Threshold | How code routes it today |
|---|---|---|
| below 0.30 | `JUDGE_LOW` | the judge decides NO: the entry goes back to be re-authored |
| 0.30 to 0.70 | none | torn, no decision: a person decides |
| 0.70 or more | `JUDGE_HIGH` | the judge decides YES: it holds |

Both numbers are placeholders. Validate thresholds on the operator's own data and
never inherit a vendor's number. Until that is done, `--judge` exits 0 whatever the
judge decides: code routes each decision and fails nothing.

## Calibrating on the operator's own data

1. Collect every authored entry, across the registered maps, that carries both
   `intent:` and `observable:`.
2. Label each by hand before the judge sees it: would reading back that observable
   show whether that intent was met? The label is the truth. Either the operator
   makes it, or an agent shows them each pair and records their answer. Never show
   the labeler a reading first; a label made after seeing the number calibrates the
   judge against itself.
3. Run `featuremap.py --judge --project <dir>` on each map and record every reading
   beside its label. Every passing DRIVEN or TESTED `--record` also keeps a reading
   in its capture (`.verify/proof/<id>/*.json`, field `judged`), so readings build
   up with ordinary work. Collect them too, each against the observable it was taken
   on. One reading is one sample: identical requests have moved readings by up to
   0.08. Ask an entry within 0.08 of a candidate threshold at least three times, and
   set the thresholds on the spread, not on one number.
4. Set `JUDGE_LOW` so that no entry labeled "shows it" falls below it, and
   `JUDGE_HIGH` so that no entry labeled "does not" rises above it. Readings
   between the two are torn by definition. When the labels overlap, favor the
   costlier mistake: calling a hollow observable fine lets a hollow verification
   stand.
5. Record the table, the date, the judge's pin and the counts here. Then change the
   two numbers in `featuremap.py`, with a test case, as one variable.
6. Only after that may a caller gate on the reading, and only at the level the cost
   of a wrong gate warrants.

## Writing entries a judge can read

An `intent:` written as the outcome the operator wanted reads higher than one
written as the story of how the work came about, and an `observable:` written as
the outcome the intent asks for reads higher than one written as the steps taken.
When calibrating, label pairs like these first.
