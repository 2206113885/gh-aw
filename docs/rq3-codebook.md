# RQ3 codebook · Streak endings

## Cases and outcomes

The [ending table](../data/rq3_endings.csv) contains the 28 [RQ2 pairs](rq2-codebook.md) with an observed subsequent success. Join by `sample_id`. In these cases the `late` run is the actual last failure. Compare its final attempt with the final attempt of the next successful run in the decisive sequence.

Assess three questions separately.

- **Did the main agent run?** `final_agent_execution` distinguishes successful execution, execution with a problem and no execution. The main process can exit normally even when the task is blocked.
- **What happened to the original operation?** `final_failure_path_exercised` records whether the path ran fully, partly, never or to an unknown extent. `final_failure_resolution` distinguishes `resolved_in_observed_run`, `persists`, `not_exercised` and `insufficient_evidence`.
- **How did the streak end?** `final_ending_path_codes` records the modes below. Count each case once per applicable mode. Semicolon-separated modes can overlap, so their counts need not sum to 28.

Read `final_process_exit_status` as the main process result. `exit_0` and `exit_1` record observed exit codes. `not_started` means the agent job was skipped. `unknown` means the log provides no process exit code. The task and outcome notes distinguish recorded errors from agent reports and unverified results.

For cases with multiple affected operations, see `per_object_state` under the case ID in [the auxiliary records](../evidence/auxiliary_records.json). Each entry identifies the operation, whether it ran and the observed outcome.

## Ending modes

| Code | Decision rule |
| --- | --- |
| M1 | A comparable operation ran again and passed the point of the original failure. |
| M2 | Execution replaced or bypassed the original path. |
| M3 | A condition prevented the main agent from starting. Verify the condition and its value or control flow. A skipped job alone is insufficient. |
| M4 | An observed error did not propagate to the overall run result. Trace how the error was handled. |

`UNDETERMINED` marks insufficient evidence. Exclude tentative explanations from mode counts. An observed recovery can qualify for M1 even when its cause remains unknown. A no-op after the agent starts does not qualify for M3.

## M1 · Scope of comparison

Identify the original operation, target and blocking mechanism. Check runtime evidence on both sides. For a model request, the observable scope may extend only to the client, visible gateway and model identifier. A matching configuration or network allowlist cannot establish that a request succeeded. A successful response at that level leaves the identity and state of the upstream account or backend unknown. M1 applies only to the observed run.

## M2 · Changes to the execution path

| Subtype | Decision rule |
| --- | --- |
| M2a | A different component, entry point, model or implementation takes over. Count the replacement once. |
| M2b | A different credential source or authentication route is actually used. |
| M2c | A call, check or constraint is explicitly removed. Absence from the log alone is insufficient. |
| M2d | The operation remains available but its branch does not run. This includes an agent choosing no action after execution. |

Assign several subtypes only for distinct changes. For example, switching credentials and removing an independent preflight check can support both M2b and M2c. A bypassed branch can coexist with failure of the same operation elsewhere.

## M4 · Error propagation

Distinguish the tool response, process exit, harness handling, job conclusion and run conclusion. A warning or zero exit code alone is insufficient.

- **M4a** applies when the original failure persists on a comparable object but the workflow tolerates it.
- **M4b** applies when a different object, component instance or mechanism fails without failing the run. Leave the subtype unresolved if the relationship is unclear.

For examples, see [S044](../evidence/cases.md#s044) for a persistent error and [S016](../evidence/cases.md#s016) for recovery alongside a separate error.

The main analysis uses run creation times. A separate sensitivity analysis excludes cases where either run has execution evidence after the observation window.
