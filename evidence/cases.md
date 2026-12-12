# Case evidence

Open the linked TAR and locate the ZIP for the indicated run and attempt. Line numbers start at 1 within each log. See [ZIP hashes](archive_members.csv), [RQ2 lines](../data/rq2_runs.csv), [RQ3 lines](rq3_log_locations.csv) and [job and configuration records](auxiliary_records.json).

Across the sample, the archive path is `logs/{repo_id}.tar` and the member is `{run_id}/attempt-{attempt}.zip`. The release runs table supplies `head_sha` by repository and run ID.

[S044](#s044) [S045](#s045) [S034](#s034) [S025](#s025) [S005](#s005) [S054](#s054) [S084](#s084) [S014](#s014) [S010](#s010) [S015](#s015) [S024](#s024) [S031](#s031) [S016](#s016)

## S044

Archive [`logs/1298628622.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1298628622.tar)

The last failure records PR creation denial and a failed fallback issue. The next success processes a no-op and leaves PR creation untested. Disabled issues still cause an HTTP 410 warning in the successful Conclusion Job.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `29993699607` | 1 | Early failure (1/2) | `29993699607/attempt-1.zip` |
| `30081047132` | 1 | Late failure (2/2) | `30081047132/attempt-1.zip` |
| `30253409242` | 1 | Next success | `30253409242/attempt-1.zip` |

- Run `30081047132` / attempt 1, `1_safe_outputs.txt` L507–522: PR creation rejection and failed fallback issue request.
- Run `30253409242` / attempt 1, `3_agent.txt` L1413–1417: Agent and harness exit normally.
- Run `30253409242` / attempt 1, `1_safe_outputs.txt` L303–307: Safe Outputs processes its sole no-op message.
- Run `30253409242` / attempt 1, `0_conclusion.txt` L325–331: Conclusion Job logs an HTTP 410 warning after attempting to post an issue.

## S045

Archive [`logs/1201302130.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1201302130.tar)

**Smoke Long Session** (`Ditto190/gh-aw-mcpg`). Issue creation remained blocked when the Conclusion Job tried to report a no-op.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `29681730185` | 1 | Early failure (1/2) | `29681730185/attempt-1.zip` |
| `30195038769` | 1 | Late failure (2/2) | `30195038769/attempt-1.zip` |
| `30740192987` | 1 | Next success | `30740192987/attempt-1.zip` |

- Run `30195038769` / attempt 1, `1_safe_outputs.txt` L255–265: Safe Outputs failed to create the test report issue. The repository had issues disabled (HTTP 410).
- Run `30740192987` / attempt 1, `1_safe_outputs.txt` L249–250: Safe Outputs recorded a single no-op.
- Run `30740192987` / attempt 1, `0_conclusion.txt` L24–30: The job loaded `github/gh-aw-actions` at `02920413`.
- Run `30740192987` / attempt 1, `0_conclusion.txt` L377–385: The request to create the no-op issue returned HTTP 410. The job logged a warning.

The [workflow at the run's head commit](https://github.com/Ditto190/gh-aw-mcpg/blob/058ded021c4256fa0f37b40dfe0e610e199aa868/.github/workflows/smoke-long-session.lock.yml#L1176-L1196) enabled issue reporting for no-ops. The [S045 handler](https://github.com/github/gh-aw-actions/blob/029204130cb73f6ba684e56428c7f3e9319b708c/setup/js/handle_noop_message.cjs#L240-L248) and the [S044 handler](https://github.com/github/gh-aw-actions/blob/8c7d04ebf1ece56cd381446125da3e0f6896294a/setup/js/handle_noop_message.cjs#L231-L239) both catch the exception from `ensureAgentRunsIssue()`, call `core.warning(...)`, and return. The [recorded conclusions](auxiliary_records.json#L792-L795) for the Conclusion Job and workflow were both `success` (`S045.roles.next_success`).

## S034

Archive [`logs/1020973802.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1020973802.tar)

Five scheduled failures are bounded by successes. The two RQ2 endpoint failures hit the same credential check. The next success uses the GitHub token, drops the original precheck, and reaches the agent, which produces a no-op.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `30527632041` | 1 | Previous success | `30527632041/attempt-1.zip` |
| `30545598270` | 1 | Early failure (1/5) | `30545598270/attempt-1.zip` |
| `30633772901` | 1 | Scheduled failure 2 | `30633772901/attempt-1.zip` |
| `30699958471` | 1 | Scheduled failure 3 | `30699958471/attempt-1.zip` |
| `30748156132` | 1 | Scheduled failure 4 | `30748156132/attempt-1.zip` |
| `30820445916` | 1 | Late failure (5/5) | `30820445916/attempt-1.zip` |
| `30913267224` | 1 | Next success | `30913267224/attempt-1.zip` |

- Run `30913267224` / attempt 1, `4_agent.txt` L1402: Main agent starts.
- Run `30913267224` / attempt 1, `1_safe_outputs.txt` L339–343: Safe Outputs records the no-op.
- Run `30913267224` / attempt 1, `4_agent.txt` L1441–1442: Main agent exits normally.
- The workflow replaced the original credential precheck and selected the GitHub token.

## S025

Archive [`logs/1204782422.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1204782422.tar)

In the late failure, Copilot exits with code 0, but validation rejects a changeset to a disallowed output path. The early failure has a different cause.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `30007682520` | 1 | Early failure (2/6) | `30007682520/attempt-1.zip` |
| `33741264288` | 1 | Late failure (6/6) | `33741264288/attempt-1.zip` |
| `33809572445` | 1 | Next success | `33809572445/attempt-1.zip` |

- Run `33741264288` / attempt 1, `3_agent.txt` L4203: Copilot harness exits normally.
- Run `33741264288` / attempt 1, `3_agent.txt` L8164–8328: Changeset validation rejects a disallowed path.

## S005

Archive [`logs/743100982.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/743100982.tar)

Copilot requests receive HTTP 429 until the harness exhausts its retries. The manuscript compares the early failure with S054.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `35471406920` | 1 | Early failure (1/5) | `35471406920/attempt-1.zip` |
| `35582890865` | 1 | Late failure (5/5) | `35582890865/attempt-1.zip` |

- Run `35471406920` / attempt 1, `3_agent.txt` L1915–1926: Model-service HTTP 429 and exhausted retries.

## S054

Archive [`logs/1211121979.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1211121979.tar)

The early run reports HTTP 429 after reaching the workflow inference call budget. The late failure concerns a blocked compiler version.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `30074380649` | 1 | Early failure (1/60) | `30074380649/attempt-1.zip` |
| `35601234989` | 1 | Late failure (60/60) | `35601234989/attempt-1.zip` |

- Run `30074380649` / attempt 1, `3_agent.txt` L1295–1335: Internal inference call budget rejects further calls.

## S084

Archive [`logs/387406065.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/387406065.tar)

The early run has no configured provider credential. The late run reaches provider authentication and receives HTTP 403.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `29630527469` | 1 | Early failure (25/82) | `29630527469/attempt-1.zip` |
| `35570150354` | 1 | Late failure (82/82) | `35570150354/attempt-1.zip` |

- Run `29630527469` / attempt 1, `3_agent.txt` L1321–1330: No provider credential is configured.
- Run `35570150354` / attempt 1, `3_agent.txt` L1889–1950: Provider-side authentication rejection.

## S014

Archive [`logs/120334619.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/120334619.tar)

The last failure records artifact validation failure. The next success filters out a comment that lacks the expected command and skips the main agent.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `34978141108` | 1 | Early failure (2/4) | `34978141108/attempt-1.zip` |
| `35272564346` | 1 | Late failure (4/4) | `35272564346/attempt-1.zip` |
| `35273726119` | 1 | Next success | `35273726119/attempt-1.zip` |

- Run `35272564346` / attempt 1, `4_agent.txt` L4178–4191: Validation fails because the expected notes artifact is missing.
- Run `35273726119` / attempt 1, `6_pre_activation.txt` L87–89: Expected command does not match the triggering comment.

## S010

Archive [`logs/148621169.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/148621169.tar)

**Agentic Wiki Writer** (`baizhiheizi/mixin_bot`). The workflow removed token steering and disabled the credit limit by setting `GH_AW_MAX_AI_CREDITS` to `-1`. The main agent resumed inference without exercising the original pricing check.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `30148521052` | 1 | Early failure (1/6) | `30148521052/attempt-1.zip` |
| `30245362243` | 1 | Late failure (6/6) | `30245362243/attempt-1.zip` |
| `30246420757` | 1 | Next success | `30246420757/attempt-1.zip` |

- Run `30245362243` / attempt 1, `5_agent.txt` L1691: Prior request fails because model pricing is unavailable.
- Run `30246420757` / attempt 1, `5_agent.txt` L1459–1460: Main agent starts and initializes.
- Run `30246420757` / attempt 1, `5_agent.txt` L1743–1749: The main agent process and its harness both exited with code 0.

**Figure 8b — Step-level error handling in a separate Detection instance**

- Run `30246420757` / attempt 1, `4_detection.txt` L476–480: The auxiliary model call returned HTTP 400 because AI credits pricing was unavailable for MiniMax-M3.
- Run `30246420757` / attempt 1, `4_detection.txt` L509–516: The child process exited with code 1. After exhausting retries, the Detection harness also exited with code 1.
- Run `30246420757` / attempt 1, `4_detection.txt` L629–651: The parser received the execution step's `outcome=failure` and emitted an `ERR_PARSE` warning when it found no detection result.

In the workflow at the run's head commit, the [execution step](https://github.com/baizhiheizi/mixin_bot/blob/84e356a1893604a792a355b8b874a3c250f6e4de/.github/workflows/agentic-wiki-writer.lock.yml#L1545-L1548) and [result parsing step](https://github.com/baizhiheizi/mixin_bot/blob/84e356a1893604a792a355b8b874a3c250f6e4de/.github/workflows/agentic-wiki-writer.lock.yml#L1644-L1652) each set `continue-on-error: true`. The [recorded conclusions](auxiliary_records.json) for the Detection job and workflow were both `success` (`S010.roles.next_success`).

## S015

Archive [`logs/1222656079.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1222656079.tar)

The last failure hits the effective-token limit. The next success keeps the 25,000,000 effective-token limit and uses 21,899,640 effective tokens.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `29689942939` | 1 | Early failure (1/2) | `29689942939/attempt-1.zip` |
| `29716305206` | 1 | Late failure (2/2) | `29716305206/attempt-1.zip` |
| `29751445176` | 1 | Next success | `29751445176/attempt-1.zip` |

- Run `29716305206` / attempt 1, `4_agent.txt` L2278–2287: Effective-token limit reached.
- Run `29751445176` / attempt 1, `4_agent.txt` L2179–2188: Main agent exits normally.
- Run `29751445176` / attempt 1, `0_conclusion.txt` L298–300: Actual and configured effective-token totals.
- The workflow definition was unchanged.

## S024

Archive [`logs/19872456.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/19872456.tar)

The last failure cannot find threat-detect. The next success installs and runs it with inspection input. The original no-input branch remains unexercised.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `34881068410` | 2 | Early failure (1/2) | `34881068410/attempt-2.zip` |
| `34892250438` | 1 | Late failure (2/2) | `34892250438/attempt-1.zip` |
| `34893197666` | 1 | Next success | `34893197666/attempt-1.zip` |

- Run `34892250438` / attempt 1, `2_detection.txt` L307–310: Original no-input branch.
- Run `34892250438` / attempt 1, `2_detection.txt` L424–425: The required program is absent from PATH.
- Run `34893197666` / attempt 1, `2_detection.txt` L526–532: The workflow verifies the checksum and installs `threat-detect` v0.5.1.
- Run `34893197666` / attempt 1, `2_detection.txt` L860–873: `threat-detect` starts, reads the agent output and prompt files, and begins inspection.
- Run `34893197666` / attempt 1, `2_detection.txt` L899–900: `threat-detect` records the outcome and writes the full result.
- Run `34893197666` / attempt 1, `2_detection.txt` L1061–1073: The result parser reads the structured result successfully.
- The detection workflow has separate branches for available and missing input.

## S031

Archive [`logs/1317506241.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1317506241.tar)

The changed authentication path bypasses the old token precheck. The Copilot child process exits with code 1 after the model response stream omits `finish_reason`. The harness accepts the previously written `noop`, stops retrying, and exits with code 0.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `30576840097` | 1 | Early failure (1/2) | `30576840097/attempt-1.zip` |
| `30576840427` | 1 | Late failure (2/2) | `30576840427/attempt-1.zip` |
| `30577251349` | 1 | Next success | `30577251349/attempt-1.zip` |

- Run `30576840427` / attempt 1, `5_activation.txt` L255–258: Classic PAT is rejected at the original precheck.
- Run `30577251349` / attempt 1, `4_agent.txt` L1231–1232: Safe Outputs MCP acknowledges the `noop` before the Copilot child process exits.
- Run `30577251349` / attempt 1, `4_agent.txt` L1246–1261: The stream lacks `finish_reason`. The Copilot child process exits with code 1. The harness finds the existing `noop`, skips further retries, and exits with code 0.
- The workflow removed the old precheck and changed the token source.

## S016

Archive [`logs/1135804481.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1135804481.tar)

The model request passes at the same observable service route and model. Separate GitHub MCP repository reads fail with HTTP 401. Safe Outputs accepts an incomplete work report and the workflow succeeds.

| Run ID | Attempt | Role | ZIP member |
| --- | ---: | --- | --- |
| `33326070899` | 1 | Early failure (1/8) | `33326070899/attempt-1.zip` |
| `34045314081` | 1 | Late failure (8/8) | `34045314081/attempt-1.zip` |
| `34151287423` | 2 | Next success | `34151287423/attempt-2.zip` |

- Run `34045314081` / attempt 1, `4_agent.txt` L4833–4839: Original visible client configuration and model.
- Run `34045314081` / attempt 1, `4_agent.txt` L4877–4886: Original model authentication fails with HTTP 401.
- Run `34151287423` / attempt 2, `4_agent.txt` L4833–4839: Subsequent visible client configuration and model.
- Run `34151287423` / attempt 2, `4_agent.txt` L4877–4880: The harness starts the Copilot child process.
- Run `34151287423` / attempt 2, `4_agent.txt` L4883–4939: The agent invokes tools and explains why triage could not proceed. The log records input and output token counts.
- Run `34151287423` / attempt 2, `4_agent.txt` L4889–4900: Separate GitHub MCP reads fail with HTTP 401.
- Run `34151287423` / attempt 2, `4_agent.txt` L4917–4918: Agent emits an incomplete work report.
- Run `34151287423` / attempt 2, `4_agent.txt` L4940–4944: Main agent exits normally.
- Run `34151287423` / attempt 2, `1_safe_outputs.txt` L1287–1296: Safe Outputs accepts the incomplete work report.
- Run `34151287423` / attempt 2, `0_conclusion.txt` L1369: The Conclusion Job records `Agent conclusion: success`.
- Run `34151287423` / attempt 2, `0_conclusion.txt` L1394–1395: The Conclusion Job records one `report_incomplete` signal and the reason for the incomplete work.
- The model comparison is scoped to the visible client-to-service route and model. The underlying credentials and upstream back end are unresolved.
- Run `34045314081` / attempt 1, `4_agent.txt` L8134–8138: Earlier service endpoint.
- Run `34151287423` / attempt 2, `4_agent.txt` L8606–8610: Subsequent service endpoint.
