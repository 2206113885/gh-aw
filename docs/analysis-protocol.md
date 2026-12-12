# Analysis protocol

## Cohort

The protocol fixed on 28 November 2026 uses runs created from `2026-06-23T20:38:22Z` through `2026-09-21T20:38:22Z`, inclusive. We reconstructed these UTC endpoints from the [release](../data/release-files.json), whose dataset card gives only calendar dates.

Identify runs by `(repo_id, run_id)` and workflows by `(repo_id, workflow_path)` across revisions. Include forks, all triggers and all star counts regardless of log availability or agent execution.

Use final conclusions. Keep `success` as success and `failure` or `startup_failure` as failure. Other and missing outcomes do not interrupt a streak. Retain workflows with at least two decisive runs and sort each by `created_at`, then `run_id`.

## Consecutive workflow failures (RQ1)

A CWF streak is a maximal sequence of at least two adjacent failures. The `block` key counts preceding successes. Prevalence is the share of eligible workflows with a CWF streak. Failure concentration is the share of failed runs in eligible workflows that fall within CWF streaks.

Count all streaks, including those truncated by the observation window. Successes on both sides mark a `complete` streak. Missing preceding, following or both successes give `left`, `right` or `both_edges`, respectively. Length counts failures. Span measures time between first and last failure triggers. For complete streaks also measure time from first failure to next success.

## Sensitivity analyses

- **Popularity.** Repeat for repositories with at least 100 stars in the release snapshot. Exclude missing star counts only here.
- **Attempts.** Compare run and attempt sequences for the same workflows. Use final attempts from the release and [earlier attempts](../data/earlier_attempts.parquet) from historical records. Exclude a workflow if any earlier attempt lacks a successful retrieval, conclusion, matching commit SHA or in-window start, or if any decisive final attempt lacks a start at or before the window end. Missing records leave execution unknown.

  Keep the run order above. For attempts, apply the same outcome and streak rules to in-window starts ordered by start time, run ID and attempt number. This comparison covers only workflows with complete histories.
