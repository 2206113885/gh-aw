# Analysis protocol

## Cohort

Include runs created in the window derived from [GH-AWTrace](../data/release-files.json) (`2026-06-23T20:38:22Z` to `2026-09-21T20:38:22Z`, inclusive). Do not filter by fork status, trigger, stars, log availability or agent execution.

Identify runs by `(repo_id, run_id)` and workflows by `(repo_id, workflow_path)`. Retain workflows with at least two decisive runs. Only `success`, `failure` and `startup_failure` are decisive final outcomes. Count the latter two as failures. Within each workflow, order decisive runs by `created_at`, then `run_id`.

## Consecutive workflow failures (RQ1)

A streak is a maximal sequence of at least two consecutive failures among decisive runs. `block` counts preceding successes.

**Length** counts failures. **Observed span** is the difference in `created_at` between the first and last failures. Successes on both sides mark a `complete` streak. Include window-truncated streaks (`left`, `right`, `both_edges`). Their observed lengths and spans are lower bounds.

**Prevalence** is the share of eligible workflows with a streak. **Failure concentration** is the share of failed runs in the cohort that belong to streaks.

## Sensitivity analyses

- **Workflow weighting.** Recompute persistence using [one streak per affected workflow](../scripts/rq1.py#L170-L178), selected by a fixed hash.
- **Repository popularity.** Recompute prevalence and failure concentration for repositories with at least 100 stars in the release snapshot.
- **Rerun granularity.** Compare run-level and attempt-level prevalence for workflows with [complete attempt histories](../scripts/screening.py#L80-L156). Sort decisive attempts that started within the window by start time, run ID and attempt number.
