# RQ2 codebook · Failure pairs

## Sampling and coding

Require two or more failures with nonempty final-attempt logs per [CWF streak](analysis-protocol.md). Cross fork status (N/F for non-fork/fork) with workflow history (S/A for any/no in-window success). In each stratum, [sample](../scripts/qualitative.py) 25 repositories without replacement and one random streak per repository using seed 42.

Compare only the earliest and latest logged failures. They are the actual endpoints when `early_position` is 1 and `late_position` equals `length` in the [streak table](../data/rq2_streaks.csv).

Two coders independently assessed 100 pairs, including 12 pilot pairs. Compute Cohen’s κ from [independent labels](../data/rq2_agreement_inputs.csv) for stage and exact unordered cause set per run, and relation per pair. Keep `run_policy_gate` and `workflow_admission_policy` distinct for κ. Both map to `workflow_policy_gate` in the final labels.

In `decision_source`, `agreed` indicates direct agreement. `adjudicated` includes pairs discussed even when the scored labels matched.

## Primary stage

Trace the failure to the blocking step. Ignore recovered or consequential errors. In [run records](../data/rq2_runs.csv), `log_refs` groups 1-based lines by ZIP member, e.g. `3_agent.txt:1189,1205,1213,1245`. Semicolons separate members.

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

A version rejection during activation belongs to `activation`. Output checks within the agent job belong to `agent` even after successful inference.

## Causes

Code the mechanism separately from its stage. The initial 16 categories follow [Zheng et al.](https://doi.org/10.1145/3749371).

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

Open coding informed by [Nourry et al.](https://doi.org/10.1145/3688842) added four categories.

| Code | Operational definition |
| --- | --- |
| `model_service_rate_limit` | The model service rejects a request under a rate or usage limit. |
| `workflow_inference_budget_exhausted` | The workflow harness stops inference or retries at a token or call ceiling. |
| `artifact_contract_violation` | A required artifact is absent or violates a contract enforced by its consumer. |
| `workflow_policy_gate` | A workflow policy or safety check explicitly blocks an operation. |

## Decision rules

- Missing credentials imply W5 unless evidence shows incorrect referencing or passing (W2). A missing executable alone cannot distinguish W2 from W4.
- Use the W2 subtype `repository_feature_disabled` only for explicit feature disablement. An HTTP status alone is insufficient.
- Identify the service or harness enforcing a limit. Distinguish workflow policies from platform permission denials (W5).
- Use `INSUFFICIENT` for unknown causes. Separate independent causes with semicolons. Count each code once per run and once per streak containing it.

## Relation between failures

Compare the affected object and mechanism. Matching categories, stages or messages alone are insufficient. Uncertain categories can still allow comparison.

| Relation | Evidence required |
| --- | --- |
| `same_cause` | Both failures involve the same object and mechanism. This does not establish one continuous incident. |
| `related_changed_manifestation` | Direct evidence links the failures, but the object or manifestation changes. |
| `different_cause` | Evidence establishes different objects or mechanisms. |
| `unclear` | Evidence cannot distinguish the alternatives. |
