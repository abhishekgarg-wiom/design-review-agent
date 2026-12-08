# The checks
> **In plain words** · Every check the agent runs at Review 1 and Review 3, the question it answers, how it is checked, and who decides it: the agent or the designer.
> - **What you need to do:** nothing. Designers can read this to see exactly what was checked.

Each check has:
- an **id** (R1-... for Review 1, R3-... for Review 3), used on the review page;
- a **question** in plain words, answered yes or no;
- **how to check**: what evidence settles it;
- **who decides**: `agent` (measurable, the agent may pass it) or `designer` (a judgement, only a designer passes it). See `decision-rights.md`.

Checks marked **trial** are new: they run and report like any other, but a trial check may not raise a Blocker until designers' answers show it is right at least 9 times in 10 over 30 or more cases (then "trial" is removed). This follows Baymard's rule of shipping a check only after it agrees with human reviewers.

A check is never scored 1 to 5. It is **pass**, **fail** (with a severity), **cannot tell** (with what would settle it), or **for the designer**.

---

## Review 1 · Agree the solution

Review 1 asks one big question: **does this solution, as drawn, solve the problem it was made for, for this customer, in the simplest way?**

### A. The problem and the goal (is the target clear?)

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-P1 | Is the problem written as the **customer's** problem, with evidence (a number, a quote, a ticket count)? | Read the brief and the problem diagnosis. Evidence must be named, not "users find it hard". | agent |
| R1-P2 | Is there **one goal with a number**: today's value, the target, and by when? | The brief's objective or the diagnosis's success number. All three parts present. | agent |
| R1-P3 | Is the **customer** named: who they are, their language, their phone, their situation? | Brief "who the customer is", persona brief. | agent |
| R1-P4 | Are the **jobs to be done** there: what they want to get done (functional), how they want to feel (emotional), how they want to be seen (social)? | Brief JTBD. Each written as the customer's goal, not as a feature. | agent |
| R1-P5 | Is the **root cause** stated, and does the brief say which part of the solution answers it? | Diagnosis root cause; brief "how it helps". | agent |
| R1-P6 | Was the solution **tried with real target customers** (their language, a low-end phone, their situation): at least 5 people, with the tasks and how many finished? | Test notes, recordings or a research summary in the sources. None: `cannot_tell`, and a High question to the designer on whether to test first. (USDS Play 1, GOV.UK Service Standard 1, Google NBU) | agent · trial |
| R1-P7 | Is there a **measurement plan**: for the goal, the customer action that shows success, the event that records it, started against finished counts, and one guardrail number (for example support calls)? | The brief or the workflow names each part. A goal with no event to measure it is a finding. (Google HEART goals, signals, metrics; USDS Play 12) | agent · trial |

### B. Does the solution fit the problem? (the most important part)

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-S1 | Does **every step** of the new journey serve the goal or a job to be done? | Make a table: each step, the goal or job it serves. A step that serves neither is a finding ("extra step"). | agent |
| R1-S2 | Is **every pain** in today's journey and the root cause answered by some step? | Table: each pain or cause, the step that removes it. A pain with no step is a finding ("problem left unsolved"). | agent |
| R1-S3 | Is there a **logical chain** from the solution to the number moving? "Customer does X, so Y happens, so the number moves." | Write the chain for each main journey. A missing link or a leap ("they will just understand") is a finding. | agent |
| R1-S4 | Is the new journey **no harder** than today for the main job (steps, taps, screens, things to read, waits)? | Count both journeys. More effort is a finding unless the problem itself needs it, and the brief says why. | agent |
| R1-S5 | Is the **direction** the right one among the options? | The agent lists the options and its view; the designer picks. | **designer** |
| R1-S6 | Are the **trade-offs** acceptable (customer effort against business need, speed against completeness)? | The agent lists each trade-off with both sides; the designer accepts or not. | **designer** |

### C. Walk the journey, screen by screen (from the working prototype)

For **every step** of each main journey, ask the four walkthrough questions. One "no" is a finding on that step.

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-J1 | Will the customer **know what to do** here? | The screen says the next thing in their words, or it is the obvious next thing. | agent |
| R1-J2 | Will they **see the action**? | The action is visible without scrolling or hunting, not hidden in a menu. | agent |
| R1-J3 | Will they **connect the action with their goal**? | The button or link uses the customer's words for the goal, not a system word. | agent |
| R1-J4 | After acting, will they **see that it worked** and what happens next? | A clear result, a status, or a next step is shown. | agent |
| R1-J5 | Is there **no dead end**: every screen and state has a way forward or a way out? | Every state in the flow chart has an exit. | agent |
| R1-J6 | Does each journey **start from a place the customer already goes** in today's app, or is the new door drawn? | Entry point in today's app (screenshot) or a drawn new entry. | agent |

### D. Unusual situations (what goes wrong)

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-U1 | Are the **standard unusual situations** considered? See the list below. Each must be covered, or out with a reason. | Match the list against the brief's cases. A missing one is a finding. | agent |
| R1-U2 | In each unusual situation, is the customer told **what happened and what to do next**? | Each case has a message and a next step. | agent |
| R1-U3 | Before **money moves or anything that cannot be undone** (a payment, a deletion, a handover), does the customer see what will happen (the amount, the result) and get a confirm or an undo; and is a double tap blocked? | Walk every such step in the prototype. (NN/g heuristics 3 and 5: user control, error prevention) | agent · trial |

The standard list: it fails; no internet or slow; wrong input; the customer cancels or leaves midway; they come back later (hours or days); they do it twice; a permission is refused; the other person (partner, engineer, support) does not act; money goes wrong (late, failed, partial); the app is updated or reinstalled midway; two devices or two accounts; the customer cannot read well (needs icons, voice, Hindi).

### E. Messages and words

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-W1 | Are the words **plain, in the customer's language**, with **one term for one thing**? | No system words (ticket id, status codes), no English in Hindi lines unless the customer uses it, same term everywhere. | agent |
| R1-W2 | Do the messages follow the **message rules**: at most 3 messages for one event, WhatsApp and push sent at every event, the order agreed? | Count messages per event in the brief. | agent |

### F. Decisions, risks and other teams

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-D1 | Is every **open decision** asked as a clear choice: options, a suggestion, and why? | Each decision in the A/B/C shape (`asking-questions.md`). | agent |
| R1-D2 | Which option for each decision? | The designer picks; the agent shows its suggestion. | **designer** |
| R1-D3 | Does every **risk** have an owner and a fallback? | Risk list. | agent |
| R1-D4 | Does the solution **break a rule another team owns**, or clash with another ticket? | Rules and linked tickets named in the brief or the run. A clash is a finding for the owner of that rule (not the designer). | agent |

### G. Look, patterns and feel

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R1-G1 | Does it **reuse the app's existing patterns and components**, and is every new pattern flagged? | Compare with today's app screenshots and the design system. | agent (flag) · **designer** (approves a new pattern) |
| R1-G2 | Is the **right container** used (full screen, dialog, bottom sheet, toast) for each moment? | Design-system container rules. A mismatch is a finding. | agent |
| R1-T1 | Does it **feel like Wiom**: tone, warmth, trust, the right weight for the moment? | The agent may note concerns; only the designer judges. | **designer** |

---

## Review 3 · Final approval (the built app)

Review 3 asks: **is what was built exactly what was agreed, complete, correct and ready for engineering?** It reads the built app's screens (screenshots and their screen data), not drawings.

### A. Built what was agreed

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R3-C1 | Is **every agreed item** from Review 1 (and every later sign-off) in the built app? | For each agreed item, the screen that shows it. No screen = finding. | agent |
| R3-C2 | Is **every unusual situation** designed and built, each with its screen? | For each situation, its screen. | agent |
| R3-C3 | Is **nothing extra** built that nobody agreed? | Each screen traces to an agreed item or a recorded decision. | agent |
| R3-C4 | Is every **change since Review 1** listed with why, and does it still serve the goal? | The change list. A change that changes the direction goes to the designer. | agent · **designer** (direction changes) |
| R3-C5 | Is every problem **left open at Review 1** now fixed, or accepted by the designer in writing? | The last Review 1 review's open findings and questions (`design-review/R1-*/review.json`), or the Review 1 page's open items. One still open is a finding at its old severity. | agent |
| R3-C6 | Are the **measurement events** from Review 1 (R1-P7) in the hand-over, named, with when each fires? | Tech hand-over event list against the measurement plan. (Google HEART; USDS Play 12) | agent · trial |

### B. Screens are correct

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R3-V1 | Does every screen use the **design system** (colours, type, spacing, components), with no one-off styles? | Screens against the design system; component spec if present. | agent |
| R3-V2 | Is every **tap target at least 48 dp**? | `checks/uicheck.py` on the screen data. | agent |
| R3-V3 | Is text **readable**: contrast at least 4.5 to 1, nothing cut off or overlapping, in Hindi and English? | Screens; token pairs from the spec. If it cannot be measured, cannot tell. | agent |
| R3-V4 | Is the **same thing shown the same way** everywhere (same pattern, same words, same position)? | Compare screens of the same kind. | agent |
| R3-V5 | Are **loading, empty and error** states there for every screen that loads data? | Screens. | agent |
| R3-V6 | With the phone's **largest font size** (and 200% where the phone allows), does text still fit: nothing cut, overlapped, or the main button pushed off screen, in Hindi and English? | Screens captured at the largest font scale. None captured: `cannot_tell`, and say how to capture them. (WCAG 1.4.4 via WCAG2Mobile, Android scalable content) | agent · trial |
| R3-V7 | Does every **tappable item have a screen-reader label**, and does every swipe or drag have a one-tap way too? | `uicheck.py` "no_label" list; screens. (WCAG 4.1.2, 2.5.7; Android accessibility) | agent · trial |
| R3-V8 | Does it work on a **low-end phone**: fits a 360 dp wide screen with nothing off screen, the last known status shows without internet, and no screen waits long with nothing shown? | `uicheck.py` "offscreen" list at 360 dp; the offline screens; load timing if measured, else `cannot_tell`. (Google Next Billion Users, Building for Billions) | agent · trial |

### C. Journey and words on the real screens

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R3-J1 | Do the **main journeys** pass the four walkthrough questions on the real screens? | As R1-J1 to J4, on screenshots. | agent |
| R3-J2 | Do **Back, leaving midway and coming back** work sensibly on every screen? | Screens and flow. | agent |
| R3-W1 | Are the **final words** plain, consistent, with no placeholders or raw codes, and correct Hindi? | Every line on every screen. | agent |
| R3-W2 | Do the **messages** (chat, push, WhatsApp) follow the message rules? | Message list per event. | agent |
| R3-W3 | Is the **reading load** low: each message line at most about 15 words, the key word first, each action button pairs an icon or clear verb, and typing replaced by choices where it can be? | `uicheck.py` "long_text" list and word counts per screen; screens. (Google NBU, UNESCO low-literacy guidelines, GOV.UK writing guidelines) | agent · trial |

### D. Ready to hand over

| Id | Question | How to check | Who decides |
|---|---|---|---|
| R3-H1 | Is the **hand-over complete**: prototype for everyone, tech page, markdown, real-app prototype, linked-ticket list? | Files and links exist and open. | agent |
| R3-H2 | Are **linked tickets aligned** (no other ticket says something different)? | Linked-ticket list and their rules. A clash goes to the owner of that ticket. | agent |
| R3-T1 | Is the **visual quality** right: hierarchy, spacing rhythm, polish, the feel? | The agent may note concerns; only the designer judges. | **designer** |
| R3-T2 | **Final sign-off.** | Only a design owner of the app. | **designer** |
