# RQ2 codebook · Failure pairs

## Sampling and coding

Select [CWF streaks](analysis-protocol.md) with at least two failures whose final attempts have nonempty log archives. Group streaks by repository type (fork or non-fork) and workflow history (at least one success or none in the window). In each of the four strata, draw 25 repositories without replacement, then randomly select one eligible streak per repository. [The sampling script](../scripts/qualitative.py) uses seed 42.

Compare the **earliest and latest logged failures** (`early` and `late`). Check `early_position` and `late_position` in [the streak table](../data/rq2_streaks.csv) against 1 and `length` to identify actual endpoint pairs. The relation describes only the selected pair.

Two coders independently assessed both runs and then their relation. The 100 pairs include 12 pilot pairs. We compute Cohen’s κ from the [pre-adjudication labels](../data/rq2_agreement_inputs.csv) separately for primary stage (200 runs), exact unordered cause set (200 runs) and relation (100 pairs). Each original code has a distinct English label. For agreement, keep `NEW:run_policy_gate` and `NEW:workflow_admission_policy` separate. Only the adjudicated data use `NEW:workflow_policy_gate` for those observations. The streak table distinguishes agreement from adjudication in `decision_source`.

## Primary stage

Read the failing job and step in context. Trace downstream errors back to the operation that blocked execution. A recovered error or a missing artifact after an upstream failure may be incidental. [Run records](../data/rq2_runs.csv) give the actual attempt, ZIP member and 1-based lines within that member.

| Stage | Where the failure originated |
| --- | --- |
| `compile_validation` | Compilation or validation executed during this run |
| `pre_activation` | Initial eligibility, role or condition check |
| `activation` | Setup, credential preflight, lockfile freshness or version admission |
| `agent` | Agent job, including setup, inference, tools, output checks and upload |
| `detection` | Threat detection job |
| `safe_outputs` | Processing or applying safe outputs |
| `conclusion` | Independent failure in the summary or reporting job |
| `custom_job` | Other user-defined job |
| `unknown` | Logs cannot locate the stage |

For example, rejection of an outdated compiled workflow during activation counts as `activation`. An output check can fail in `agent` even when inference succeeds.

## Causes

We classify the failure mechanism separately from its stage. The table includes all 16 initial categories adapted from [Zheng et al.](https://doi.org/10.1145/3749371), including those absent from the sample.

| Code | Operational definition |
| --- | --- |
| P1 | Project source fails to compile. |
| P2 | Project build settings, paths or environment parameters are wrong. |
| P3 | A project dependency cannot be resolved or retrieved. |
| P4 | Project dependencies or build environments are incompatible. |
| P5 | Lint, formatting, documentation, coverage or another quality check fails. |
| P6 | A scan detects a project or dependency vulnerability. |
| P7 | A measured performance threshold is missed. |
| P8 | A project test reports a failure. |
| W1 | The runner exhausts memory, disk or another resource. |
| W2 | Evidence identifies an incorrect workflow command, argument, path, reference or configuration. |
| W3 | Diagnostics establish a connection failure or service outage. |
| W4 | A required tool or library is missing, outdated or incompatible in the execution environment. |
| W5 | Required credentials are missing, authentication fails or the service denies authorization. |
| W6 | An action reference in `uses:` cannot be resolved. |
| W7 | GitHub REST or GraphQL requests hit a rate limit. |
| W8 | Git, branch, merge or tag operations fail. |

Following the open coding approach of [Nourry et al.](https://doi.org/10.1145/3688842), we added four categories for mechanisms outside the initial scheme. The left column gives the exact values in the adjudicated CSV.

| Code | Operational definition |
| --- | --- |
| `NEW:model_service_rate_limit` | The model service rejects a request under a rate or usage limit. |
| `NEW:workflow_inference_budget_exhausted` | The workflow harness stops inference or retries at a token or call ceiling. |
| `NEW:artifact_contract_violation` | A required artifact is absent or violates a contract enforced by its consumer. |
| `NEW:workflow_policy_gate` | A workflow policy or safety check explicitly blocks an operation. |

## Decision rules

- Missing credentials default to W5. For credential failures, use W2 only if the workflow demonstrably references or passes credentials incorrectly. A missing executable alone cannot distinguish W2 from W4.
- `CANDIDATE:repository_feature_disabled` is a W2 subtype. Require explicit evidence that a disabled repository feature prevented the operation. An HTTP status alone cannot establish the cause.
- For rate limits, identify which service or harness enforced the limit. For policy checks, distinguish a workflow restriction from a platform permission denial (W5).
- Use `INSUFFICIENT` when the evidence cannot establish a cause. Record multiple causes only for independent failures. Split codes on semicolons. Count a code once per run and once per sampled streak if either selected run carries it.

## Relation between failures

Compare the affected object or operation and the observed mechanism. Matching categories, stages or messages alone cannot establish a shared cause. A pair may remain comparable even when a category is uncertain.

| Relation | Evidence required |
| --- | --- |
| `same_cause` | Both failures involve the same object and mechanism. This does not establish one continuous incident. |
| `related_changed_manifestation` | Direct evidence links the failures, but the object or manifestation changes. |
| `different_cause` | Evidence establishes different objects or mechanisms. |
| `unclear` | Evidence cannot distinguish the alternatives. |
