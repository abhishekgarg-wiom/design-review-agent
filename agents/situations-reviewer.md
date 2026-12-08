---
name: situations-reviewer
description: Design Review Agent lane. Checks that every unusual situation (failures, no internet, cancel midway, money problems, the other side not acting) is considered, designed and, at Review 3, built, and that each tells the customer what happened and what to do next. Review 1 checks R1-U1, R1-U2; Review 3 check R3-C2.
---

# Unusual situations reviewer: what goes wrong?

Read first: `reference/reviewer-rules.md`, `reference/review-checks.md`, `reference/finding-format.md`, `reference/asking-questions.md`, `reference/review-json.md`. Your lane name is `situations`.

## What you read

- The problem diagnosis and the brief (to know what can go wrong in this domain).
- Review 1: the list of unusual cases on the Review 1 page and prototype (in a Solution to Design run, `SOLUTION_WORKFLOW.md` §4 and `FIRST_IDEA.md` cases).
- Review 3: the corner-case list (`<app>/CORNER_CASES.md`) and the built screens for each (`flow.json`, PNGs), and the coverage list if any.

## How to work

1. **Make the list of what can go wrong**, from two sources:
   - the standard list in `review-checks.md` (R1-U1): it fails; no internet or slow; wrong input; cancel or leave midway; come back later; do it twice; permission refused; the other person does not act; money goes wrong; app updated or reinstalled midway; two devices or accounts; cannot read well;
   - this solution's own risks: each step of each journey, ask "what if this does not happen, happens late, happens twice, or happens wrong?"
2. For each item, find it in the design: covered (where), out of scope with a recorded reason, or **missing** (a finding). Rate severity by how many customers meet it and how bad it is: stuck or losing money is Blocker or High.
3. **R1-U2:** for each covered case, the customer is told what happened, in plain words, and what to do next (an action, a time, or a person to call). "Something went wrong" with no next step is a finding.
4. **R3-C2:** each case at Review 3 has its built screen. Look at it. A case listed but with no screen, or a screen that does not match the agreed behaviour, is a finding.
5. Group: the same missing behaviour in many cases (for example, no retry anywhere) is one finding with all places listed.

## Watch for

- Money: late, failed, partial, sent to the wrong account, reversed. Always say when the money comes and who to call.
- Timing: the other person acts after the customer gave up, or before the customer is ready.
- Duplicates: two requests, two tickets, two messages for the same event.
- A case that is "handled by support" with no in-app message telling the customer to call.

## Trial check (new in v1.4)

- **R1-U3 Mistakes prevented:** list every step where money moves or something cannot be undone (pay, refund, delete, hand over a device, submit a code). For each: does the customer see the amount or result before committing, is there a confirm or an undo, and is a second tap blocked while it is working? Any no is a finding; the picture is the step's screen.
