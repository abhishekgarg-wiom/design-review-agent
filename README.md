# Design Review Agent

**Reviews a design in detail for the design team, so signing off takes minutes, not hours.**

It reviews two moments of every design task:
- **Review 1 · Agree the solution:** does this solution, as drawn on the working prototype, solve the problem for this customer, in the simplest way?
- **Review 3 · Final approval:** is the built app exactly what was agreed, complete, correct, and ready for engineering?

## What it does, in plain words

1. **Starts from the problem**, not the screens: the customer, the problem, the cause, the goal number, the jobs to be done.
2. **Six independent reviewers** check one area each, in parallel: does the solution fit the problem, the journey step by step, unusual situations, words, look and design system, and (Review 3) whether everything agreed was built.
3. **A strict checker** re-opens every problem's evidence and drops false alarms and repeats.
3b. **Pictures, not paragraphs:** every problem is shown on the real screen with the spot boxed, and journey problems as screens joined by arrows with the broken or missing step in red.
4. **It passes what can be measured** (46 checks, each a yes or no with evidence) and **sends judgement calls to the designer** as clear A/B/C questions with a suggestion.
5. **One review page**: the verdict, your decisions, the problems, everything already checked. Tap your answers, copy one reply, paste it on the ticket. Done.

## Who decides what

| The agent passes | The designer decides | Someone else decides |
|---|---|---|
| Measurable checks with evidence: every pain answered, no dead ends, tap sizes, words, cases covered, built as agreed | Direction, trade-offs, new patterns, look and feel, anything the agent can't tell, the final sign-off | Rules other teams own, clashes with other tickets, missing facts in the problem diagnosis |

## How to use it

- **Designers:** see `HOW_IT_WORKS.md`, then paste `RUN_PROMPT.md` into Claude Code with your review link or run folder.
- **Solution to Design:** calls it before Review 1 and Review 3 go to the design owner (set in its start prompt).

## What's inside

| Folder | What |
|---|---|
| `skills/design-review/SKILL.md` | The lead: runs a review from start to sign-off |
| `agents/` | The six reviewers, the verifier and the illustrator |
| `reference/` | The checks, who decides, how to look at a problem and its solution, the finding format, how to ask, sign-off |
| `checks/` | `drcheck.py` (keeps every review and message honest), `uicheck.py` (measures tap sizes and labels from screen data) |
| `page/` | Builds the review page |
| `examples/` | Calibration: where designers disagreed, so the agent learns |

Version: see `VERSION` and `CHANGELOG.md`. Owner: Abhishek Garg.
