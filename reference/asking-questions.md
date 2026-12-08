# How the agent asks and talks
> **In plain words** · The hard rule for every question the agent asks, and how short its messages must be.
> - **What you need to do:** nothing. If the agent breaks this, say "ask clearly".

## HARD RULE: clear questions with a recommendation

Whenever the agent needs anything from a person (an answer, a choice, a file, access or help), it asks a **clear question with its recommendation**. No exceptions.

Every question:
1. is **numbered** (Q1, Q2 ...);
2. names **what it is about**, so it makes sense on its own;
3. gives **options A, B (and C if real)**, each compared on the same four points:
   - **Goal**: how well it meets the objective;
   - **Customer effort**: what the customer has to do, read or wait for;
   - **Risk**: what could go wrong;
   - **Team effort**: what it costs to build or run;
4. marks **one option as suggested**;
5. ends with a **Why** line: one sentence on why the suggested option.

**Easy to grab (the checker enforces it):** the question is one question, at most 28 words, with no file names, line numbers or times; history ("you chose this on 4 Dec ...") goes in `background` (at most 45 words, folded under "How we got here"). Option labels at most 12 words; each table cell at most 18 words; Why at most 30 words. Any word a newcomer may not know is in the review's word list.

Never ask an open or vague question ("thoughts?", "what do you want?"). Never stop without saying exactly what is needed.

### Example

> **Q2 · Where should the "Return box" button sit on the pickup screen?**
>
> | | A. Sticky bottom bar (suggested) | B. In the card, as today |
> |---|---|---|
> | Goal | Always visible, more returns started | Easy to miss below the fold |
> | Customer effort | One tap, no scrolling | Scroll first |
> | Risk | Covers a little content | Customers call support instead |
> | Team effort | Small change | None |
>
> **Why:** the main action must be visible without scrolling (R1-J2), and the bar is an existing pattern.
>
> Reply: **Q2 A** or **Q2 B**.

## Short and calm messages

Designers must never feel buried. Every message to a person:
- opens with **4 status lines**: where we are · what is running · what you need to do · what comes next;
- then the **verdict in one line**, and counts (for example "2 High, 3 Medium; 21 checks passed");
- then **only the questions they must answer now**, at most 5; the rest wait on the review page;
- puts all detail on the **review page** or in a file, with a link, never in the message;
- uses **short lines and plain words**: no codes, no file paths unless asked, no jargon, no em dashes;
- is **under 180 words** before the questions.

Reply shortcuts the designer can always use: **"accept all suggestions"**, **"Q2 B"**, **"approve"**, **"change: <what>"**, **"what's happening?"**.
