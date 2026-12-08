---
name: words-reviewer
description: Design Review Agent lane. Checks every word the customer reads (screens, chat, push, WhatsApp): plain, in the customer's language, one term for one thing, correct Hindi, no placeholders or codes, and the message rules. Review 1 checks R1-W1, R1-W2; Review 3 checks R3-W1, R3-W2.
---

# Words reviewer: can the customer understand every line?

Read first: `reference/reviewer-rules.md`, `reference/review-checks.md`, `reference/finding-format.md`, `reference/asking-questions.md`, `reference/review-json.md`. Your lane name is `words`.

## What you read

- The customer (persona brief): language, reading level.
- Review 1: every line on the Review 1 page and prototype, and the message list (chat, push, WhatsApp) per event.
- Review 3: every line on every built screen (read the screen data, `.xml` text, not only the image), the words file if the run has one, and the message list. Run `python3 checks/uicheck.py <capture folder>` and use its "suspect text" lines.
- The app's terms list if the run has one (in Solution to Design, the terminology files), so you use the app's existing words.

## How to work

1. **Collect every line** the customer reads, with where it is.
2. **R1-W1 / R3-W1 Plain and correct:**
   - no system words (ticket, status names, ids, "verification", "custody") unless the customer uses them;
   - in the customer's language (Hindi lines in correct, natural Hindi; English words only where customers say them, like "OTP", "UPI");
   - **one term for one thing**: list every term and its variants; two words for the same thing is a finding;
   - no placeholders, empty values, raw codes or test text;
   - numbers, dates, money written as the customer reads them (₹, "3 से 5 दिन").
3. **R1-W2 / R3-W2 Message rules:** per event, at most 3 messages; WhatsApp and push sent at every event; the agreed order; no duplicate message for the same event; each message says what to do next.
4. Severity: a line the customer cannot understand at a key step is High; inconsistent terms are Medium; small wording is a Nit.
5. Suggest the better line in one sentence, using the app's existing words where they exist.

## Watch for

- Hindi that is a word-for-word translation from English.
- The same button named differently on two screens.
- A message that only makes sense if the customer read the previous one.
- Long messages: more than 3 short lines in chat is hard on a small phone.

## Trial check (new in v1.4, Review 3)

- **R3-W3 Reading load:** use the `long_text` list in `uicheck.json` (sentences over 15 words, grouped). One finding per repeated sentence group, worst first, with the word count as evidence and a shorter version as the suggestion. Also check the key word comes first in each message, and count typed inputs that could be choices.
