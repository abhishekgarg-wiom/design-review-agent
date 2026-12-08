# Changelog

## v1.0 · 2026-12-08

First version.
- Review 1 (28 checks) and Review 3 (17 checks), each a yes or no with evidence, and who decides it.
- Six independent reviewers in parallel (objective, journey, situations, words, visual, coverage) and a verifier that drops false alarms and merges repeats.
- Decision rights: the agent passes only measurable checks; direction, trade-offs, new patterns, look and feel and the final sign-off are the designer's.
- One severity scale tied to an action (Blocker, High, Medium, Nit) and a verdict by rule.
- HARD RULE for questions (A/B/C on goal, customer effort, risk, team effort, a suggestion and why) and short messages, enforced by `checks/drcheck.py message`.
- `checks/drcheck.py`: validates every review before a person sees it; merges reviewers; records answers.
- `checks/uicheck.py`: measures tap sizes and missing labels from the built app's screen data, grouping repeats.
- Review page with one-paste sign-off; Linear comment drafted, posted only on "post it".
- Calibration log so the agent learns from designers' disagreements.

Ideas taken from: Nielsen Norman Group (design critiques, severity ratings), the cognitive walkthrough, LLM-as-judge practice (pass/fail with reasons, independent judges, a verification pass), Anthropic's code-review plugin (parallel reviewers, confidence threshold), OneRedOak and impeccable design-review agents (evidence per finding, deterministic checks apart from judgement), and protected-branch rules (a sign-off is cleared when the work changes).
