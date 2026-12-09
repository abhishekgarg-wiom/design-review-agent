# Sign-off: the review page, the ticket, and the yes
> **In plain words** · How the designer sees the review, how they sign, and how the agent records the yes.
> - **What you need to do:** nothing. The agent follows this.

## 1. What the designer gets

1. **The review page** (`REVIEW_PAGE.html`, built by `page/build_review_page.py` from `review.json`). Same clean look as the Review 1 prototype. Four tabs:
   - **Summary**: the customer, the problem, the goal in 3 lines; the verdict; the counts.
   - **Your decisions**: the questions only a designer can answer, each A/B/C with a suggestion.
   - **Problems found**: each finding with severity, evidence and link to the screen or section.
   - **Checked by the agent**: every check the agent passed, with its evidence, so the designer can trust without redoing it.
   Plus **For other people**: items for the PM, another team or Ashish (never blocks the designer). The designer makes a call on each (Send to owner with an editable message, Don't send, Not a problem); sent items go out as one ticket comment tagging each owner (`drcheck.py owners`), only on "post it".
   Everything that needs the designer is outlined in pink and tagged; a bar at the bottom of every tab shows what is left and Copy my reply.
2. **A short message** (`MSG_to_designer.md`) in the shape of `asking-questions.md`.
3. **A Linear comment draft** (`MSG_ticket_comment.md`) for the Review 1 (or Review 3) ticket: the verdict, the counts, the open questions, the link to the review page, and "Reply **Approve**, or **Q1 A, Q2 B**, or **change: ...**".

## 2. Publishing

- The review page is published as a **private** artifact when the claude-artifacts tools are available; the person running the agent shares it. Otherwise give the file path.
- The Linear comment is **drafted, never posted** until the person running the agent says **"post it"**. Then post it on the review ticket (Review 1 ticket, or the PRD ticket if none), and log it.

## 3. The yes

- The designer's yes is **their own words**: in chat, or a comment on the ticket (quote it with the link).
- A yes passed on by someone else counts only with the designer's own words quoted.
- A button pressed on a page is never a yes. The agent never signs for anyone.
- Log it in `<review folder>/REVIEW_LOG.md`:
  `DESIGNER YES <Review 1 | Review 3> by <name>, <time> · "<words>" · via <chat | Linear comment link | relayed by name> · on <what version>`.
- Answers to questions are logged the same way: `ANSWER Q<n> <letter> by <name>, <time> · "<words>"`.

## 4. After the yes

- If anything changes after the yes (a new prototype version, a rebuild, new words), the yes does not cover it. Re-review only what changed, and ask about only that part.
- When the review is run from inside Solution to Design, hand the result back to it: the verdict, the answers, and the yes line, so it writes its own gate line.
