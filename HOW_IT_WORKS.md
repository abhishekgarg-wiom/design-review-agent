# How the Design Review Agent works
> **In plain words** · What happens when you run a design review, what you do, and what you get. 5 minutes to read.
> - **What you need to do:** read once before your first review.

## In 30 seconds

1. You give it a review: a Solution to Design run folder, or the review ticket and its links.
2. It reads the problem first, then six reviewers check the design in parallel (about 25 to 30 minutes).
3. You get one short message and a review page: the verdict, your decisions (A/B/C with a suggestion), the problems, and everything already checked.
4. You tap your answers, copy one reply, paste it on the ticket. That is your sign-off.

## What you do

| When | You |
|---|---|
| Start | Paste the start prompt with the link or folder |
| If it asks | Answer its question with one letter (each has a suggestion and why) |
| Review ready | Open the review page. Read the Summary, then "Your decisions" |
| Decide | Pick A, B or C for each decision (suggested ones are preselected) |
| Sign | "Copy my reply", paste it on the review ticket: **Approve**, or **Approve after the High items are fixed**, or **Changes needed** |

Anything else you can say at any time: **"accept all suggestions"**, **"Q2 B"**, **"change: ..."**, **"what's happening?"**.

## What it checks

**Review 1 (28 checks):** the problem and goal are clear; every step serves the goal; every pain is solved; a logical chain from solution to the goal number; no harder than today; each step passes the four walkthrough questions (know what to do, see the action, connect it to the goal, see it worked); no dead ends; real entry points; unusual situations; plain words and message rules; decisions and risks; other teams' rules; patterns and containers.

**Review 3 (18 checks):** everything agreed is built; every problem left open at Review 1 is closed; every unusual situation is built; nothing extra; changes since Review 1 still serve the goal; design system, tap sizes (measured), readability, consistency, loading/empty/error states; the journey and words on the real screens; hand-over complete; linked tickets agree.

The full list, with how each is checked: `reference/review-checks.md`.

## Who decides

- **The agent passes** only checks that are a yes or no from evidence, at least 80% sure, about work it did not make.
- **You decide** direction, trade-offs, new patterns, look and feel, anything it could not tell, and the final sign-off.
- **Others decide** rules their team owns. The agent drafts a note for them. It never blocks your sign-off.

## How serious is a problem

| | Means | Sign-off |
|---|---|---|
| **Blocker** | Goal fails, customer stuck, money or data lost, agreed item missing | Not until fixed |
| **High** | Many customers struggle, or a rule is broken | Fix first, or you accept it |
| **Medium** | Some struggle, or inconsistent | Can sign; follow-up |
| **Nit** | Polish | Optional |

## How to look at a design yourself

Problem first, then solution. The order, the questions to ask, and how to keep comments objective: `reference/how-to-review.md`.

## It learns

When you disagree with it, it writes one line to `examples/calibration.md` and reads that at every run, so it gets closer to how you judge.
