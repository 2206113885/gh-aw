# Analysis protocol

The cohort and sensitivity rules were fixed on 28 November 2026. The [source manifest](../data/release-files.json) identifies the GH-AWTrace release. [Provenance](../data/provenance.json) records the original input hashes.

## Workflow cohort

1. Select runs with `created_at` from `2026-06-23T20:38:22Z` through `2026-09-21T20:38:22Z`, inclusive. We reconstructed these UTC endpoints from the release tables. The dataset card specifies calendar dates only.
2. Identify runs by `(repo_id, run_id)` and workflows by `(repo_id, workflow_path)`. Revisions at the same path belong to one workflow. Include forks, all triggers and all star counts, regardless of log availability or agent execution.
3. Use the final conclusion in the release. A run is decisive if its conclusion is `success` (success), `failure` or `startup_failure` (both failures). Omit other and missing conclusions. They do not interrupt a failure streak.
4. Retain workflows with at least two decisive runs. Within each workflow, sort by `created_at`, breaking ties by `run_id`.

## Consecutive workflow failures (RQ1)

A streak is a maximal sequence of adjacent failures. A consecutive workflow failure (CWF) streak contains at least two failed runs. The `block` key counts preceding successes within the workflow.

- **Prevalence** is the share of eligible workflows with at least one CWF streak.
- **Failure concentration** is the share of failed runs in eligible workflows that belong to CWF streaks.

A streak is `complete` if successes bound both sides inside the window. A missing preceding success gives `left`, a missing following success gives `right`, and missing both gives `both_edges`. All four contribute to the main estimates.

Streak length counts failed runs. Span measures time between the first and last failure triggers. For complete streaks, also measure time from the first failure to the next success. These intervals measure elapsed time between triggers. Streaks truncated at either boundary may extend beyond the window.

## Sensitivity analyses

**Repository popularity.** Repeat the analysis for repositories with at least 100 stars in the release snapshot. Missing star counts exclude repositories only from this subset.

**Runs and attempts.** Compare both sequences on the same eligible workflows. For a run with `n` attempts, use the release for attempt `n` and the [historical records](../data/earlier_attempts.parquet) for attempts 1 through `n − 1`. Neither replay route queries the GitHub Actions API.

Exclude the entire workflow from this comparison if any expected earlier attempt lacks a successful retrieval, a conclusion, a matching commit SHA or an in-window start. Each decisive final attempt must have a recorded start no later than the window end. Missing records do not imply that an attempt never ran.

Keep the original run order for the run analysis. For the attempt analysis, sort decisive attempts starting inside the window by start time, run ID and attempt number. Apply the same streak rule. Results describe only workflows with complete histories.

## Log samples

The [RQ2 codebook](rq2-codebook.md) describes pair selection and failure coding. The [RQ3 codebook](rq3-codebook.md) describes the subset with a subsequent success.
