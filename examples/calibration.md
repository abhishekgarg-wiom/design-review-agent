# Calibration: where designers disagreed with the agent

> Since v1.4 the records live in `calibration.jsonl` (one line per designer answer or view, agreements too, with a train and test split), written by `drcheck.py learn` and summed by `drcheck.py stats`. Reviewers read only `"split": "train"` rows; the test rows measure the agent. The table below is kept for older notes.
> **In plain words** · Every time a designer disagrees with the agent, one line goes here. The agent reads this at the start of every run, so it learns how designers judge.
> - **What you need to do:** nothing. The agent adds lines; send them as a pull request when it asks.

| Date | Review | Check | The agent said | The designer said | Why |
|---|---|---|---|---|---|
