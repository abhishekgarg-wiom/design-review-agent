# How a finding is written
> **In plain words** · The fixed shape of every problem the agent reports, how serious it is, and when the review is ready to sign.
> - **What you need to do:** nothing. This keeps every finding clear and checkable.

## Every finding has these parts

| Part | What it says | Example |
|---|---|---|
| **What** | What is wrong, in one plain sentence | "The 'Return box' button is below the fold on the pickup screen." |
| **Why it matters** | What goes wrong for the customer or the goal | "Most customers will not scroll, so they miss the main action and call support." |
| **Rule** | The check id, and the principle or rule it breaks | "R1-J2 · the action must be visible" |
| **Evidence** | Where to see it: file and section, screen id, the exact text | "Screen cc14, prototype step 3" |
| **Severity** | How serious (below) | High |
| **Sure** | How sure the agent is, 0 to 100 | 90 |
| **Decides** | `agent` or `designer` (or the other owner) | agent |
| **Matters because** (`affects`) | The part of the project it hurts (goal, problem, a job, a step of the solution, an agreed decision, a related ticket, or basic quality) and how, in at most 15 words | "Step 3 of the solution: without data the code never arrives." |
| **Suggestion** | One way to fix it (optional, never a full redesign) | "Move it into the sticky bottom bar." |

Describe the problem and its effect. Do not prescribe pixels.

## Severity: one scale, each tied to an action

| Severity | Means | What happens |
|---|---|---|
| **Blocker** | The goal fails, a customer gets stuck or loses money or data, or an agreed item is missing | Cannot sign until fixed |
| **High** | Many customers will struggle, or a rule is broken | Fix before sign-off, or the designer accepts it in writing |
| **Medium** | Some customers will struggle, or it is inconsistent | Can sign; fix in a follow-up, listed |
| **Nit** | Small polish | Optional |

How to choose: think of **how many** customers meet it, **how badly** it hurts them, and **whether it keeps happening**. When unsure between two, pick the lower one and say why.

## A finding is dropped when

- it has no evidence;
- it is a taste comment ("looks plain") without a rule or a customer effect;
- it repeats another finding (merge them: one finding, all its places listed);
- the thing is a deliberate choice already recorded (a decision or sign-off with its words);
- the agent is less than 80% sure (it becomes a question for the designer instead, if it matters).

## The verdict

| Verdict | When |
|---|---|
| **Ready to sign** | No open Blocker or High, and every `designer` check has been shown to the designer |
| **Changes needed** | At least one open High, no Blocker |
| **Blocked** | At least one open Blocker |

Only the designer's and the agent's own findings count. **Items for other people never change the verdict**; they are listed separately.

The verdict is the agent's recommendation. Only the designer signs.
