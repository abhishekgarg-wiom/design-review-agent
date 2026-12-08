# Who decides what
> **In plain words** · What the agent may pass on its own, what only a designer can decide, and what goes to someone else.
> - **What you need to do:** nothing. This is the rule the agent follows.

## The rule in one line

**The agent passes what can be measured. A designer decides what needs judgement. The agent never gives the final sign-off.**

## The agent may pass a check only when all five are true

1. The check is marked `agent` in `review-checks.md`.
2. The answer is **yes or no from evidence**, not from taste (a count, a rule, a screen, a line of text).
3. The evidence is **named**: a file and section, a screen id, a line of text, a rule.
4. The agent is **at least 80% sure** after the checker pass (`agents/verifier.md`).
5. The agent **did not make the thing it is checking** (it reviews another agent's or person's work, never its own).

If any one is missing, the check is **for the designer** or **cannot tell**.

## Only a designer decides

| What | Why it is the designer's |
|---|---|
| The **direction**: which of the solution options | It is a judgement about what is best, not a fact |
| **Trade-offs**: customer effort against a business need | Both sides are valid; someone accountable must choose |
| A **new pattern** or a break from the design system | It changes the app for everyone after |
| **Look and feel**: tone, warmth, polish, hierarchy | Taste; the agent can only point out concerns |
| A check the agent marked **cannot tell** | No evidence; a person must look |
| A finding the maker **disagrees** with | Two views; the designer settles it |
| The **final sign-off** (Review 1 and Review 3) | A person is accountable for what ships |

## Not the designer's: send to the right person

| What | Who |
|---|---|
| A rule another team owns (policy, payments, support, legal) | The owner of that rule; Ashish Agrawal for organisation calls |
| A clash with another ticket | The owner of that ticket |
| A missing fact in the problem diagnosis or PRD | The PM who wrote it |
| A backend or engineering limit | The engineering owner |

The agent drafts these messages; the person running the agent sends them. These never block the designer's review of the rest.

## Design owners (who may sign)

| App | Design owners |
|---|---|
| Customer app | Rukmum Vatsalya or Abhishek Garg |
| Partner (CSP) app and Technician app | Vikash Singh, Saad Beg or Saurav Keshari |
| iOS and others | Abhishek Garg or Ashish Agrawal |
| Any app | Ashish Agrawal |

One owner's yes is enough.

## When a sign-off stops counting

Like a code review: if the design **changes after the sign-off** (a new version of the prototype, the build, or the words), the sign-off no longer covers it. The agent re-reviews **only what changed** and asks the designer about only that part.
