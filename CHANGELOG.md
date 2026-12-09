# Changelog

## v1.7 · 2026-12-09 · See the options, know what to do

On the STA-128 Review 1 the designer could not tell what a question asked without seeing the screens, missed the copy bar on Problems found, and had no way to give feedback on the PM's items.
- **Every option drawn:** each option of a designer question has its own picture, side by side above the table: the real screen when the prototype has it, otherwise a rough sketch (small phones built from rows; what the option adds is outlined in pink dashes, what it removes is struck through). The checker refuses a designer question whose options are not drawn, unless it says why no screen can show them.
- **Act here:** every place that needs the designer (each question, each problem's call, the sign-off) is outlined in pink with a "Your decision" or "Your call" tag that turns green when done. Each tab opens with "What you do here". Answers are no longer pre-picked; "Take every suggested answer" does it in one tap.
- **To-do bar on every tab:** what is left ("To do: 3 questions · 2 owner items · sign-off"), "Next to do" jumps to it, and Copy my reply. Tabs show how many are left. Answers are remembered in the browser.
- **Feedback to other owners:** each item for the PM or another team has Send to <owner> (with the drafted message, editable) · Don't send · Not a problem. `drcheck.py reply` records it; `drcheck.py owners` writes one ticket comment tagging each owner with the items sent, posted only on "post it".
- Self-test covers option pictures, sketches and owner calls.

## v1.6 · 2026-12-08 · Easy to grab

The designer found parts of the Review 1 page hard to follow: long questions full of history, insider words, long cards, file names.
- **Words used in this review:** a short list on The project (for example carry fee, handshake partner, lapsed customer, OTP), and the same words dotted-underlined across the page, once per card: point at or tap one to see its meaning. The checker refuses a review that uses such a word without explaining it.
- **Shorter questions:** one question, at most 28 words, no file names, lines or times; the history moves to a folded "How we got here". Option labels at most 12 words, table cells at most 18, Why at most 30. "About: R1-S5 ..." became "This settles: ...", without the code.
- **Shorter overview:** customer, problem, cause and goal at most 45 words each; the diagnosis banner names the document plainly, not its file name; "What works" no longer shows file paths (on hover only).
- **Summary:** at most 50 words, and its count of items for others must match the page (Review 1 said 3 while the page showed 5).
- Test 1 pages rewritten to these rules; self-test covers each rule.

## v1.5 · 2026-12-08 · The designer's call on each problem

The designer could answer questions on the page, but had nowhere to say "I won't fix this, and why" about a problem.
- Each open problem on the review page has **Your call: Fix it · Won't fix · Not a problem**, with a one-line reason for the last two. Calls are saved in the browser and go into **Copy my reply**, now also on Problems found. The reply is pasted as a comment on the review ticket, or sent to the agent.
- `drcheck.py reply <review.json> <reply> "<who>"` records the whole reply: sign-off, answers, calls. Won't fix and Not a problem close the problem with who, when and why (shown as "Decided: ..."); a call without a reason, or on another person's item, is refused. It feeds the calibration records, so the verifier stops raising what designers have already turned down.
- Self-test covers both.

## v1.4 · 2026-12-08 · Industry standards, measured

Three self-directed rounds: research (design review standards, and how the best AI review agents are built and measured), build, and a retest on test 1.
- **8 new checks, on trial** (54 in all): tried with real customers (R1-P6, USDS, GOV.UK), a measurement plan (R1-P7) and its events in the hand-over (R3-C6, Google HEART), mistakes prevented before money moves (R1-U3, NN/g), largest font size (R3-V6, WCAG 1.4.4), screen-reader labels (R3-V7, WCAG 4.1.2), low-end phones (R3-V8, Google Next Billion Users), reading load (R3-W3, GOV.UK, UNESCO). A trial check cannot raise a Blocker until designers agree with it 9 in 10 times over 30 cases (Baymard's rule).
- `uicheck.py` now counts sentences over 15 words and text off a narrow screen.
- **Verifier:** looks at the evidence before the claim; rates severity blind; every High or Blocker is confirmed by 3 independent checks (one on another model), 2 must agree; past designer rejections drop repeats. A real problem settled later is `fixed` or `accepted` (with who and when), never dropped: test 1 showed the Review 1 run had caught the account-deletion clash and then hidden it as "already decided".
- **Report:** "What works" on the summary (NN/g critique); every open problem has a due point (GOV.UK tracked conditions); filters (You decide, Agent checked, For others, Fixed); "Looked at" ticks with progress; a sticky "Copy my reply" bar on the decisions; question pictures beside their options; sources folded; single phone screens only (wide desktop screenshots refused).
- **Measured:** `tests/golden/pla284/expected.json` (problems people actually found on PLA-284) and `tests/evalrun.py` (found, missed, false alarms); `drcheck.py judge | learn | stats` keep designer agreements and disagreements in `examples/calibration.jsonl` with a train and test split.
- **Test 1 numbers (PLA-284, known answers):** before this round 7 of 10 known problems found; after, 10 of 10, with 0 agreed decisions raised as problems. This is a regression set from the same ticket the agent was tuned on, not proof it generalises: more tickets are needed.
- Self-test also checks the page script is valid (a broken script slipped through once in this round).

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
