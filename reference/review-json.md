# review.json: the review as data
> **In plain words** · The one file that holds a review. The page, the message and the checker all read it.
> - **What you need to do:** nothing.

Each reviewer writes `lanes/<lane>.json` with the same shape (only its own checks and findings). The lead merges them, after the verifier, into `review.json`. `python3 checks/drcheck.py review <folder>/review.json` must pass before anything is shown to a person.

```json
{
  "review": "R1",                      // "R1" or "R3"
  "title": "Net-box return",           // the feature, plain
  "app": "customer app",
  "version": "prototype v5",           // what exactly was reviewed
  "reviewed_at": "2026-12-08 14:10",
  "sources": [ {"name": "Review 1 brief", "ref": "SOLUTION_WORKFLOW.md §0", "sha": "ab12cd34ef56"} ],
  "diagnosis": {                       // the problem diagnosis the review is judged against (SKILL.md Step 1b)
    "status": "found_unlabelled",      // attached | found_unlabelled | missing
    "name": "Pickup_Custody_Handshake_Brief.html",
    "where": "PLA-284 description, under 'Spec/ PRD'",   // where it was found, in plain words
    "link": "https://...",               // optional
    "assigner": "Bhavin"                 // who is asked to attach it (not needed when attached)
  },
  "prototype_url": "https://...",        // optional: the working prototype (Review 1) or the hand-over prototype (Review 3); each problem gets "Try it in the prototype"
  "screens": [ "/path/to/<app>/prototype/capture", "/path/to/storyboard/png" ],   // folders the pictures come from: a folder with flow.json (built app) or a folder of .png files

  "context": {                         // the problem, in the reviewer's own words
    "customer": "Lapsed prepaid customers, Hindi first, low-end Android",
    "problem": "...",
    "cause": "...",
    "goal": "Share of pickups both sides confirm: 0% today, target ...",
    "jobs": {"functional": "...", "emotional": "...", "social": "..."},
    "chain": "Customer gets the OTP in chat, gives it to the engineer, so custody is confirmed by both, so the number moves",
    // The project overview the designer reads first (tab "The project"). Plain words, no codes.
    "terms": [{"term": "Carry fee", "means": "At most 15 words"}],  // 3 to 12 words a newcomer may not know; shown as a list and as dotted-underline hints
    // customer, problem, cause and goal: at most 45 words each; numbers go in "numbers"
    "in_short": "At most 40 words: what this feature is and why it exists, in one breath",
    "numbers": [ {"value": "64%", "label": "of pickups fail today"} ],          // 2 to 4 facts that show the size of the problem, with where they come from in sources
    "solution": "At most 60 words: what the team decided to build, as the customer will see it",
    "chain_steps": [                     // the chain as 3 to 7 short steps, in order; the last one is the goal moving
      {"step": "Ticket message says a code will come", "weak": ""},
      {"step": "Customer reads the code to the engineer", "weak": "Needs mobile data at the door; nothing tells them"}   // weak: at most 15 words, only where the link may not hold
    ],
    "scope": {"in": ["..."], "out": ["..."]},           // what this review covers, and what it does not
    "agreed": ["Payout only after the code (PM, 5 Dec)"],  // decisions already made: the review does not reopen them
    "related": [ {"ref": "IOS-41", "what": "Account deletion also changes the return flow"} ]
  },

  "checks": [
    {
      "id": "R1-J2",
      "lane": "journey",
      "decider": "agent",              // copied from review-checks.md
      "result": "pass",                // pass | fail | cannot_tell | for_designer
      "evidence": ["prototype step 3", "screen cc14"],
      "note": "One line: why it passed, or what would settle it",
      "findings": ["F3"]               // ids of findings this check raised (fail only)
    }
  ],

  "findings": [
    {
      "id": "F3",
      "check": "R1-J2",
      "lane": "journey",
      "what": "...",
      "why": "...",
      "rule": "R1-J2 · the action must be visible",
      "evidence": ["screen cc14"],
      "where": ["prototype step 3", "screen cc14"],
      "severity": "high",              // blocker | high | medium | nit
      "sure": 90,                      // 0 to 100
      "decider": "agent",              // agent | designer | other
      "owner": "",                     // for decider "other": who (PM, payments team, Ashish ...)
      "suggestion": "...",
      "affects": {"part": "step:2", "how": "Without data the code never arrives, so the handover is not confirmed"},
                                       // why this problem matters to this project. part: goal | problem | job:functional | job:emotional | job:social | step:<n> (1-based, in chain_steps) | agreed | related | quality (basic quality any screen must meet). how: at most 15 words. The verifier sets it.
      "detail": "",                    // optional longer explanation, folded on the page
      "visual": {                      // added by the illustrator; required for problems about a screen or a journey
        "kind": "screen",              // screen | flow | none
        "shots": [ {"screen": "hf3-chat", "mark": {"text": "इंजीनियर को कॉल करें"}, "label": "45 dp, needs 48"} ],
        "flow": [ {"screen": "hf2-chat", "caption": "Engineer assigned"},
                  {"missing": "Tell them: keep mobile data on"},
                  {"screen": "hf3-chat", "caption": "At the door", "broken": true, "note": "Code may not arrive"} ],
        "fix_shot": {"screen": "cc12", "label": "Use this pattern"},
        "why": ""                      // kind none only: why no screen can show it
      },
      "owner_msg": "",                 // decider other: the drafted message to the owner; the designer can edit it on the page
      // owner_call (set by drcheck reply): {"call": "send", "message", "who", "date"} or {"call": "dont", "why", ...}
      "status": "open",                // open | fixed | accepted (designer accepted it as is: Won't fix or Not a problem) | dropped
      // designer_view (set by drcheck reply or judge): {"view": "agree|accept|reject", "who", "why"}
      //   agree = Fix it, accept = Won't fix (real, not fixed now), reject = Not a problem
      "fixed_by": "",                  // when fixed: the later version or decision, with its date
      "dropped_why": ""                // when dropped: why (no evidence, same as F2, a recorded choice ...)
    }
  ],

  "questions": [
    {
      "id": "Q1",
      "about": "R1-S5",                // a check id or a finding id
      "text": "Which return route should be first: engineer at home or partner office?",
      "options": [
        {"key": "A", "label": "Engineer at home first", "goal": "...", "customer_effort": "...", "risk": "...", "team_effort": "...",
         "visual": {"kind": "sketch", "screens": [{"title": "Return", "rows": [{"t": "h", "text": "Engineer comes home"}, {"t": "btn", "text": "Book a time", "new": true}]}]}},
                                       // every option of a designer question is drawn (screen, flow or a rough sketch; agents/illustrator.md), unless the question says visual_why
        {"key": "B", "label": "Office first", "goal": "...", "customer_effort": "...", "risk": "...", "team_effort": "..."}
      ],
      "suggested": "A",
      "why": "One sentence, at most 30 words.",
      "background": "",                // optional, at most 45 words: how we got here (dates, quotes, files); shown folded
      "for": "designer",               // designer | other
      "in_first_message": true,        // at most 5 questions go in the first message; the rest stay on the page
      "visual_why": "",                // only when no screen can show the options (a test plan, a rule): why
      "answer": ""                     // filled when answered: "A by Rukmum, 2026-12-08 15:02"
    }
  ],

  "for_others": [ {"to": "PM", "what": "...", "draft": "MSG_pm.md"} ],

  "verdict": "changes_needed",         // ready_to_sign | changes_needed | blocked
  "summary": "Two to four plain sentences: the verdict and the main reason."
}
```

Rules the checker enforces:
- every check id is one from `review-checks.md` for that review;
- a `designer` check is never `pass` unless a designer answered it (its question has an `answer`);
- every `fail` raises at least one finding; every finding has `what`, `why`, `evidence`, `severity`, `sure` and a known check;
- open findings with `sure` below 80 are not allowed (drop it, or turn it into a question);
- every question has 2 or 3 options, each with all four points, a `suggested` that is one of them, and a `why`;
- the verdict follows `finding-format.md`: an open blocker means `blocked`; else an open high means `changes_needed`; else `ready_to_sign`. Findings for other people (`decider: "other"`) never count toward the verdict;
- a `fixed` finding says `fixed_by`; a `dropped` one says `dropped_why`; questions are numbered Q1, Q2 ... in order;
- no em dashes, no system codes in `summary`, and plain words in `what` and `why`;
- **short words**: `what` and `why` at most 20 words each, `suggestion` at most 15 (detail goes in `detail`);
- **a picture for every open problem** about a screen or a journey (checks J, G, U, W, V, C, and R1-S4): `visual` of kind `screen` or `flow` whose screens exist in `screens`; `none` only with a `why`.

## The designer's reply (set by `drcheck.py reply`)

- `sign`: `{"text": "Approve", "who", "date"}`, the sign-off line.
- `questions[].answer`: `"B by <who>, <date>"`.
- `designer_notes`: `[{"who", "date", "text"}]`, from a "Change: ..." line.
- Reply line per problem: `F2 Won't fix (<short title>): <reason>`, `F5 Not a problem: <reason>`, `F7 Fix it`. A reason is needed for the first two.
- Reply line per item for another owner: `F4 Send to <owner>: <message>`, `F6 Don't send: <reason>`, `F9 Not a problem: <reason>`. `drcheck.py owners <review.json>` turns every Send into one ticket comment (`MSG_owners_ticket.md`), grouped by owner, each owner tagged; it is posted only on "post it".
