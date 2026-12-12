# RQ3 · Streak endings

For the 28 [RQ2 pairs](rq2-codebook.md) with a subsequent success, `late` is the actual last failure. The [ending table](../data/rq3_endings.csv) compares its final attempt with the final attempt of the next decisive success.

Keep three outcomes separate. The main agent may finish, encounter a problem or never start. The original operation may pass, still fail, remain untested or lack sufficient evidence. The run can succeed in any of these situations. Main-process exits `exit_0` and `exit_1` are observed codes. `not_started` indicates a skipped agent job and `unknown` an unavailable exit code.

## Ending modes

| Code | Required evidence |
| --- | --- |
| M1 | The original operation ran again and passed its previous failure point under comparable conditions. |
| M2 | Execution replaced or bypassed the original path. |
| M3 | A documented condition or control path prevented the main agent from starting. A skipped job alone is insufficient. |
| M4 | An observed error was contained before it could fail the run. Trace the tool, process, harness, job and run outcomes. |

Count each case once per applicable mode. Semicolons separate overlapping codes. `UNDETERMINED` marks insufficient evidence and contributes no confirmed mode. The sensitivity analysis excludes cases with execution evidence after the window on either side.

**M1.** Compare operation, target and mechanism using runtime evidence. A successful request to the same visible gateway and model establishes recovery only at that level for this run. The upstream identity and cause of recovery may remain unknown.

**M2.** Distinguish component replacement (M2a), actual use of another authentication route (M2b), explicit removal of a call or constraint (M2c) and a retained but untriggered branch (M2d). A no-op after agent execution can qualify for M2d. Use multiple subtypes only for distinct changes. A missing log entry alone cannot establish removal.

**M4.** A warning or zero exit code alone is insufficient. M4a requires persistence of the original failure ([S044](../evidence/cases.md#s044)). M4b concerns another object, component instance or mechanism ([S016](../evidence/cases.md#s016)). Leave the subtype open if unclear. See `per_object_state` in the [case records](../evidence/auxiliary_records.json) for individual operations.
