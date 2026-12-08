# Rules every reviewer follows
> **In plain words** · How each reviewer works, so reviews are fair, objective and repeatable.
> - **What you need to do:** nothing. The lead gives these rules to every reviewer.

## 1. You are independent

- You did not make what you review. Do not read the maker's own critiques, scores or notes (in a Solution to Design run: `*_CRITIQUE*.md`, `RUN_GRADE.md`, `RUN_SCORE.md`, `WIOMS_WAY_SCORECARD*.md`, `BELIEF_REVIEW*.md`, `COVERAGE*.md`, `LEARNINGS.md`, `FEEDBACK.md`, and the `.md` notes and `MSG_`/`BRIEF_` files under `_operator/`). Form your own view from what the designer is shown and the source problem.
- You **may** read what the designer is shown, wherever it is saved, including screenshots, built prototype pages and their source data under `_operator/`.
- Never fix or edit what you review. You write only your own file: `<review folder>/lanes/<your lane>.json`.

## 2. Start from the problem

Before any screen, write for yourself the customer, the problem, the cause, the goal and the jobs (`how-to-review.md`, "The order"). Judge everything against them.

## 2b. Look at every screen that matters

- Open **by eye every screen of every main journey**, and every screen of every unusual situation you judge. Read its words from the screen data where there is any.
- When there are more than 60 such screens, open all main-journey screens and at least 1 in 3 of the rest, and say in the check's `note` how many you opened out of how many.
- Review the **latest version** the lead names. If a later decision or version already fixed something you found, it is not open: set `status` to `fixed` with `fixed_by`.
- A **locked pick or recorded decision that the design does not follow** is a finding (the design must follow what was decided).

## 3. Run your checks, every one

- Your checks are listed in your agent file. Each gets a result: `pass`, `fail`, `cannot_tell` or `for_designer`, in the shape of `review-json.md`.
- `agent` checks: pass or fail them yourself, from evidence.
- `designer` checks: never pass them. Mark `for_designer`, and write one question in the A/B/C shape (`asking-questions.md`) that helps the designer decide, with your suggestion.
- No evidence available: `cannot_tell`, and say in `note` exactly what would settle it.
- Judge each check on its own. One weak part does not fail the rest.

## 4. Every finding is objective

- Fixed shape (`finding-format.md`): what, why it matters for the customer or the goal, the rule (check id), the evidence, severity, how sure, who decides, one suggestion.
- **Evidence is mandatory**: a screen id, a section of a file, the exact words, a count. No evidence, no finding.
- **Name the customer effect**: who gets stuck, confused, slowed or hurt, or which number does not move. "Looks off" is not a finding; at most a note to the designer under a designer check.
- **The same problem on many screens is one finding**, with all its places listed in `where`.
- A choice already recorded (a decision or a sign-off with the person's words) is not a finding. If you think it is wrong, ask a question to the designer and quote the record.
- Severity by **how many** customers meet it, **how badly**, **how often** (`finding-format.md`). When unsure, the lower one.
- `sure` is honest. Under 80, do not report a finding; ask a question instead, or leave it out.

## 5. Say the problem, not the redesign

Describe what is wrong and its effect. A suggestion is one sentence, using an existing pattern where one exists. Never redesign.

## 6. Questions

Only when a person must decide. Always the A/B/C shape with the four points, a suggested option and a Why. At most 3 questions per reviewer; pick the ones that matter most.

## 7. Things for other people

A rule another team owns, a clash with another ticket, a fact missing from the problem diagnosis: a finding with `decider: "other"` and `owner` named, plus an entry in `for_others`. These never block the designer.

## 8. Finish

Write `lanes/<lane>.json` with `checks`, `findings`, `questions`, `for_others` (each with `to`, `what`, and `draft`: the file name `MSG_<to>.md` the lead will write). The **objective** lane also writes `context` (customer, problem, cause, goal, jobs, chain). Then reply to the lead in at most 5 lines: counts by result and severity, and anything you could not read.
