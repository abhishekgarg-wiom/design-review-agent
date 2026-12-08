# Changelog

## v1.3 · 2026-12-08 · Understand the project first, review fast

The designer should know the project before reading any problem, and see why each problem is there:
- The review page opens on **1. The project** (a 1 minute read): what this review decides, the feature in short, 2 to 4 key numbers, the customer, the problem and why it happens, the goal, the jobs to be done, the solution as 3 to 7 steps with weak links in red, scope, decisions already agreed, and other tickets that touch it.
- **Why the problems matter:** every open problem names the part of the project it hurts (the goal, a job, a solution step, an agreed decision, another ticket, or basic quality) and how. The project tab groups the problems by that part, and each problem card shows a "Why it matters" line.
- Screens show in a phone frame, like the Solution to Design prototype. Each problem has "Try it in the prototype" when the prototype link is known.
- **Problem diagnosis check (Step 1b):** the agent finds the problem diagnosis (on the ticket, inside attached pages, linked tickets, or the run folder), judging by content. If it is not attached on the ticket as the problem diagnosis, it drafts a note asking the assigner to attach it (posted only on "post it"); if it is nowhere, it also asks whether to wait. The page shows what the review was judged against. Tested on PLA-284: found under "Spec/ PRD", note drafted to the PM.
- `drcheck.py` refuses a review with no overview, a solution not written as steps, or a problem not linked to the project.

## v1.2 · 2026-12-08 · Visual reviews

The designer said the review was too text heavy. Now problems are shown, not described:
- New step, the **illustrator** (`agents/illustrator.md`), after the verifier: every open problem and question gets a picture, and words are cut to two short lines (detail folded).
- **Screen problems:** the real screen with a numbered red box on the exact element. On built-app screens the box comes from the screen data, found by the element's exact words (`checks/screens.py`), not guessed.
- **Journey problems:** the screens in order joined by arrows; the broken step outlined in red with a red dashed arrow; a step that should exist shows as a red "Missing" card in its place.
- "Do it like this": a screen of the right existing pattern, in green, where there is one.
- Review page: a "Top problems at a glance" gallery on the summary; problem cards are picture first; questions show their screens.
- `drcheck.py` refuses a review when a screen or journey problem has no picture, a picture names a screen that does not exist, the boxed words are not on that screen, a flow does not mark the broken step, or `what`/`why` run past 20 words.

## v1.1 · 2026-12-08 (after test 1, PLA-284 Net-box return)

Test 1 ran the agent on the real Review 1 and Review 3 of PLA-284. It flagged the clash with the account-deletion ticket at Review 1 (people found it only at the end), and found new issues (no goal target, a partner can delay the code, no "keep mobile data on" warning, 45 dp chat buttons). Fixes from what the test showed:
- Items for other people never change the designer's verdict (Review 1 had read "Changes needed" only because of two PM items).
- New check R3-C5: every problem left open at Review 1 is fixed, or accepted in writing (46 checks).
- Always review the latest version; findings fixed by a later version are shown as fixed (with what fixed them), not dropped.
- `drcheck.py tidy` renumbers questions after the verifier and marks at most 5 for the first message.
- `drcheck.py message --chat | --ticket | --note`: ticket comments and notes for others are checked without the chat status lines.
- The lead writes the Review 3 sign-off question after the merge (the coverage reviewer could not see other reviewers' problems).
- Reviewers open every main-journey screen by eye; above 60 screens, at least 1 in 3 of the rest, and say how many.
- Clear list of the maker's files reviewers must not read; screenshots and prototype pages are allowed wherever saved.
- A note whose owner is the designer becomes a question for them.
- The review page counts other people's items separately.
- Time: about 25 to 30 minutes.

## v1.0 · 2026-12-08

First version.
- Review 1 (28 checks) and Review 3 (17 checks), each a yes or no with evidence, and who decides it.
- Six independent reviewers in parallel (objective, journey, situations, words, visual, coverage) and a verifier that drops false alarms and merges repeats.
- Decision rights: the agent passes only measurable checks; direction, trade-offs, new patterns, look and feel and the final sign-off are the designer's.
- One severity scale tied to an action (Blocker, High, Medium, Nit) and a verdict by rule.
- HARD RULE for questions (A/B/C on goal, customer effort, risk, team effort, a suggestion and why) and short messages, enforced by `checks/drcheck.py message`.
- `checks/drcheck.py`: validates every review before a person sees it; merges reviewers; records answers.
- `checks/uicheck.py`: measures tap sizes and missing labels from the built app's screen data, grouping repeats.
- Review page with one-paste sign-off; Linear comment drafted, posted only on "post it".
- Calibration log so the agent learns from designers' disagreements.

Ideas taken from: Nielsen Norman Group (design critiques, severity ratings), the cognitive walkthrough, LLM-as-judge practice (pass/fail with reasons, independent judges, a verification pass), Anthropic's code-review plugin (parallel reviewers, confidence threshold), OneRedOak and impeccable design-review agents (evidence per finding, deterministic checks apart from judgement), and protected-branch rules (a sign-off is cleared when the work changes).
