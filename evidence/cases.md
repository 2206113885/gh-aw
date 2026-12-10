# Case Evidence Index

This index maps the manuscript’s case IDs to the frozen sample and primary execution evidence. Each ID identifies the same streak wherever the manuscript discusses it. Case IDs are independent of the author–year bibliography.

**Frozen GH-AWTrace revision for all cases:** [f50c109e3ebd832169f1035079943afe23c30dd7](https://huggingface.co/datasets/jaykay9999/GHAWTrace/tree/f50c109e3ebd832169f1035079943afe23c30dd7). A GitHub Actions run attempt and a retry inside the agent harness are separate identifiers.

**Locating evidence.** Open the pinned archive, select the listed ZIP member, then open the named log inside the ZIP. `L` denotes a 1-based line in that named log. The [auxiliary records](auxiliary_records.json) contain redacted observations from frozen historical workflow definitions and GitHub run and job records. Repository homepages are provided for navigation.

**Frozen inputs.** See [input provenance](../data/provenance.json) for the fixed release and source hashes. The archive member index supplies [SHA-256 values for individual ZIPs](archive_members.csv).

[S044](#s044) [S034](#s034) [S025](#s025) [S005](#s005) [S054](#s054) [S084](#s084) [S014](#s014) [S010](#s010) [S015](#s015) [S024](#s024) [S031](#s031) [S016](#s016)

## S044

- **Repository:** [fork-the-planet/Azure___typespec-azure](https://github.com/fork-the-planet/Azure___typespec-azure) (ID `1298628622`)
- **Workflow:** Documentation Sync (`.github/workflows/docs-sync.lock.yml`)
- **Pinned archive:** [`logs/1298628622.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1298628622.tar)
- **Manuscript:** Introduction; RQ3 Finding 7; Discussion §§5.1 and 5.3. Figure 6a depicts this case; Figure 5a includes it under Other relations.
- **Evidence summary:** The last failure records PR creation denial and a failed fallback issue. The next success processes a no-op and leaves PR creation untested. Disabled issues still cause an HTTP 410 warning in the successful Conclusion Job.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `29993699607` | 1 | RQ2 early failure (position 1/2) | 2026-07-23T09:03:37Z | `schedule` / `failure` | `29993699607/attempt-1.zip` |
| `30081047132` | 1 | RQ2 late failure (position 2/2); RQ3 last failure | 2026-07-24T09:01:36Z | `schedule` / `failure` | `30081047132/attempt-1.zip` |
| `30253409242` | 1 | RQ3 next decisive success | 2026-07-27T09:18:53Z | `schedule` / `success` | `30253409242/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `29993699607` / attempt 1: `1_safe_outputs.txt` L433, L434, L436, L458 (frozen coding evidence).
- RQ2 late failure `30081047132` / attempt 1: `1_safe_outputs.txt` L510, L516, L522, L548, L552 (frozen coding evidence).
- Run `30081047132` / attempt 1, `1_safe_outputs.txt` L507–522: PR creation rejection and failed fallback issue request.
- Run `30253409242` / attempt 1, `3_agent.txt` L1413–1417: Agent and harness exit normally.
- Run `30253409242` / attempt 1, `1_safe_outputs.txt` L303–307: Safe Outputs processes its sole no-op message.
- Run `30253409242` / attempt 1, `0_conclusion.txt` L325–331: Conclusion Job logs an HTTP 410 warning after attempting to post an issue.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_logs/S044/next_success.supplement.json#/jobs`: Conclusion Job success.

## S034

- **Repository:** [marcelofukumoto/dashboard](https://github.com/marcelofukumoto/dashboard) (ID `1020973802`)
- **Workflow:** Daily Test Improver (`.github/workflows/daily-test-improver.lock.yml`)
- **Pinned archive:** [`logs/1020973802.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1020973802.tar)
- **Manuscript:** RQ1 Finding 1; RQ2 Finding 4; RQ3 Finding 6; Discussion §5.1. Figures 3–5 include this streak in their respective aggregate distributions.
- **Evidence summary:** Five scheduled failures are bounded by successes. The two RQ2 endpoint failures hit the same credential check. The next success uses the GitHub token, drops the original precheck, and reaches the agent, which produces a no-op.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `30527632041` | 1 | RQ1 previous decisive success | 2026-07-30T08:40:41Z | `issue_comment` / `success` | `30527632041/attempt-1.zip` |
| `30545598270` | 1 | RQ2 early failure (position 1/5); RQ1 scheduled failure 1 | 2026-07-30T13:08:47Z | `schedule` / `failure` | `30545598270/attempt-1.zip` |
| `30633772901` | 1 | RQ1 scheduled failure 2 | 2026-07-31T13:16:08Z | `schedule` / `failure` | `30633772901/attempt-1.zip` |
| `30699958471` | 1 | RQ1 scheduled failure 3 | 2026-08-01T12:34:12Z | `schedule` / `failure` | `30699958471/attempt-1.zip` |
| `30748156132` | 1 | RQ1 scheduled failure 4 | 2026-08-02T12:35:48Z | `schedule` / `failure` | `30748156132/attempt-1.zip` |
| `30820445916` | 1 | RQ2 late failure (position 5/5); RQ3 last failure; RQ1 scheduled failure 5 | 2026-08-03T13:58:23Z | `schedule` / `failure` | `30820445916/attempt-1.zip` |
| `30913267224` | 1 | RQ3 next decisive success; RQ1 next decisive success | 2026-08-04T13:19:45Z | `schedule` / `success` | `30913267224/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `30545598270` / attempt 1: `5_activation.txt` L302–303, L311 (frozen coding evidence).
- RQ2 late failure `30820445916` / attempt 1: `5_activation.txt` L302–303, L311 (frozen coding evidence).
- Run `30913267224` / attempt 1, `4_agent.txt` L1402: Main agent starts.
- Run `30913267224` / attempt 1, `1_safe_outputs.txt` L339–343: Safe Outputs records the no-op.
- Run `30913267224` / attempt 1, `4_agent.txt` L1441–1442: Main agent exits normally.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_annotation_materials/S034/workflow.diff:L260–267,L530–533,L1000–1007`: Original credential precheck removed and GitHub token selected on the changed path.
- The RQ1 example uses the fixed runs table for all seven rows. The RQ2 mechanism comparison uses the two endpoint failures.

## S025

- **Repository:** [gregersrygg/brilliantblender](https://github.com/gregersrygg/brilliantblender) (ID `1204782422`)
- **Workflow:** Update upcoming sets (`.github/workflows/update-upcoming-sets.lock.yml`)
- **Pinned archive:** [`logs/1204782422.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1204782422.tar)
- **Manuscript:** RQ2 Finding 3; Discussion §5.2. Figure 4 includes the pair in its aggregates.
- **Evidence summary:** In the late failure, Copilot exits with code 0, but validation rejects a changeset to a disallowed output path. The early failure has a different cause.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `30007682520` | 1 | RQ2 early failure (position 2/6) | 2026-07-23T12:36:47Z | `workflow_dispatch` / `failure` | `30007682520/attempt-1.zip` |
| `33741264288` | 1 | RQ2 late failure (position 6/6); RQ3 last failure | 2026-09-03T09:52:47Z | `workflow_dispatch` / `failure` | `33741264288/attempt-1.zip` |
| `33809572445` | 1 | RQ3 next decisive success | 2026-09-03T21:44:41Z | `workflow_dispatch` / `success` | `33809572445/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `30007682520` / attempt 1: `3_agent.txt` L4184, L4188 (frozen coding evidence).
- RQ2 late failure `33741264288` / attempt 1: `3_agent.txt` L4203, L8164, L8327–8328 (frozen coding evidence).
- Run `33741264288` / attempt 1, `3_agent.txt` L4203: Copilot harness exits normally.
- Run `33741264288` / attempt 1, `3_agent.txt` L8164–8328: Changeset validation rejects a disallowed path.
- The RQ3 follow-up is present in the frozen data. The manuscript example uses the late RQ2 failure.

## S005

- **Repository:** [HackYourFuture/dojo](https://github.com/HackYourFuture/dojo) (ID `743100982`)
- **Workflow:** PR Security Review (`.github/workflows/pr-security-review.lock.yml`)
- **Pinned archive:** [`logs/743100982.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/743100982.tar)
- **Manuscript:** RQ2 Finding 3; Discussion §5.2. Figure 4 includes the pair in its aggregates.
- **Evidence summary:** Copilot requests receive HTTP 429 until the harness exhausts its retries. The manuscript compares the early failure with S054.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `35471406920` | 1 | RQ2 early failure (position 1/5) | 2026-09-19T21:46:26Z | `pull_request` / `failure` | `35471406920/attempt-1.zip` |
| `35582890865` | 1 | RQ2 late failure (position 5/5) | 2026-09-21T09:22:17Z | `pull_request` / `failure` | `35582890865/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `35471406920` / attempt 1: `3_agent.txt` L1782, L1912, L1915, L1926 (frozen coding evidence).
- RQ2 late failure `35582890865` / attempt 1: `3_agent.txt` L1779, L1832, L1835, L1845 (frozen coding evidence).
- Run `35471406920` / attempt 1, `3_agent.txt` L1915–1926: Model-service HTTP 429 and exhausted retries.

## S054

- **Repository:** [srinitude/pi-until-done](https://github.com/srinitude/pi-until-done) (ID `1211121979`)
- **Workflow:** Pi upstream lockstep repair (`.github/workflows/pi-upstream-lockstep.lock.yml`)
- **Pinned archive:** [`logs/1211121979.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1211121979.tar)
- **Manuscript:** RQ2 Finding 3; Discussion §5.2. Figure 4 includes the pair in its aggregates.
- **Evidence summary:** The early run reports HTTP 429 after reaching the workflow inference call budget. The late failure concerns a blocked compiler version.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `30074380649` | 1 | RQ2 early failure (position 1/60) | 2026-07-24T07:06:45Z | `workflow_dispatch` / `failure` | `30074380649/attempt-1.zip` |
| `35601234989` | 1 | RQ2 late failure (position 60/60) | 2026-09-21T12:43:54Z | `workflow_dispatch` / `failure` | `35601234989/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `30074380649` / attempt 1: `3_agent.txt` L1295, L1306, L1335 (frozen coding evidence).
- RQ2 late failure `35601234989` / attempt 1: `4_activation.txt` L420, L439 (frozen coding evidence).
- Run `30074380649` / attempt 1, `3_agent.txt` L1295–1335: Internal inference call budget rejects further calls.

## S084

- **Repository:** [MaxMood96/xamarin-android](https://github.com/MaxMood96/xamarin-android) (ID `387406065`)
- **Workflow:** Nightly Fix Finder (`.github/workflows/nightly-fix-finder.lock.yml`)
- **Pinned archive:** [`logs/387406065.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/387406065.tar)
- **Manuscript:** RQ2 Finding 4; Discussion §5.2. Figure 4 includes the pair in its aggregates.
- **Evidence summary:** The early run has no configured provider credential. The late run reaches provider authentication and receives HTTP 403.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `29630527469` | 1 | RQ2 early failure (position 25/82) | 2026-07-18T04:25:23Z | `schedule` / `failure` | `29630527469/attempt-1.zip` |
| `35570150354` | 1 | RQ2 late failure (position 82/82) | 2026-09-21T06:49:47Z | `schedule` / `failure` | `35570150354/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `29630527469` / attempt 1: `3_agent.txt` L1321, L1330 (frozen coding evidence).
- RQ2 late failure `35570150354` / attempt 1: `3_agent.txt` L1889, L1890, L1906, L1917, L1950 (frozen coding evidence).
- Run `29630527469` / attempt 1, `3_agent.txt` L1321–1330: No provider credential is configured.
- Run `35570150354` / attempt 1, `3_agent.txt` L1889–1950: Provider-side authentication rejection.

## S014

- **Repository:** [fabulous-dev/Fabulous](https://github.com/fabulous-dev/Fabulous) (ID `120334619`)
- **Workflow:** Repo Assist (`.github/workflows/repo-assist.lock.yml`)
- **Pinned archive:** [`logs/120334619.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/120334619.tar)
- **Manuscript:** RQ3 Finding 6. Figure 5 includes the ending in its aggregates.
- **Evidence summary:** The last failure records artifact validation failure. The next success filters out a comment that lacks the expected command and skips the main agent.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `34978141108` | 1 | RQ2 early failure (position 2/4) | 2026-09-15T13:55:08Z | `schedule` / `failure` | `34978141108/attempt-1.zip` |
| `35272564346` | 1 | RQ2 late failure (position 4/4); RQ3 last failure | 2026-09-17T20:43:49Z | `issue_comment` / `failure` | `35272564346/attempt-1.zip` |
| `35273726119` | 1 | RQ3 next decisive success | 2026-09-17T20:55:46Z | `issue_comment` / `success` | `35273726119/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `34978141108` / attempt 1: `6_pre_activation.txt` L118, L120, L121, L122, L136 (frozen coding evidence).
- RQ2 late failure `35272564346` / attempt 1: `4_agent.txt` L2371, L4179, L4191 (frozen coding evidence).
- Run `35272564346` / attempt 1, `4_agent.txt` L4178–4191: Validation fails because the expected notes artifact is missing.
- Run `35273726119` / attempt 1, `6_pre_activation.txt` L87–89: Expected command does not match the triggering comment.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_logs/S014/next_success.supplement.json#/jobs`: Job records confirm the main agent was skipped.

## S010

- **Repository:** [baizhiheizi/mixin_bot](https://github.com/baizhiheizi/mixin_bot) (ID `148621169`)
- **Workflow:** Agentic Wiki Writer (`.github/workflows/agentic-wiki-writer.lock.yml`)
- **Pinned archive:** [`logs/148621169.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/148621169.tar)
- **Manuscript:** RQ3 Finding 6; Discussion §5.3. Figure 5 includes the ending in its aggregates.
- **Evidence summary:** Model inference resumes after the changed workflow removes token steering and disables the maximum-credit constraint.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `30148521052` | 1 | RQ2 early failure (position 1/6) | 2026-07-25T07:00:31Z | `schedule` / `failure` | `30148521052/attempt-1.zip` |
| `30245362243` | 1 | RQ2 late failure (position 6/6); RQ3 last failure | 2026-07-27T07:13:29Z | `workflow_dispatch` / `failure` | `30245362243/attempt-1.zip` |
| `30246420757` | 1 | RQ3 next decisive success | 2026-07-27T07:30:51Z | `workflow_dispatch` / `success` | `30246420757/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `30148521052` / attempt 1: `6_activation.txt` L219, L220, L1458, L1461, L1463, L1464, L1465 (frozen coding evidence).
- RQ2 late failure `30245362243` / attempt 1: `5_agent.txt` L1448, L1470, L1478, L1503 (frozen coding evidence).
- Run `30245362243` / attempt 1, `5_agent.txt` L1691: Prior request fails because model pricing is unavailable.
- Run `30246420757` / attempt 1, `5_agent.txt` L1459–1460: Main agent starts and initializes.
- Run `30246420757` / attempt 1, `5_agent.txt` L1743–1745: Main agent process exits normally.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_annotation_materials/S010/workflow.diff:L8–10,L22–23`: Token-steering configuration removed and maximum credits set to −1.

## S015

- **Repository:** [popey/mojinav](https://github.com/popey/mojinav) (ID `1222656079`)
- **Workflow:** Repo Assist (`.github/workflows/repo-assist.lock.yml`)
- **Pinned archive:** [`logs/1222656079.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1222656079.tar)
- **Manuscript:** RQ3 Finding 6; Discussion §5.3. Figure 5 includes the ending in its aggregates.
- **Evidence summary:** The last failure hits the effective-token limit. The next success keeps the 25,000,000 effective-token limit and uses 21,899,640 effective tokens.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `29689942939` | 1 | RQ2 early failure (position 1/2) | 2026-07-19T13:59:36Z | `schedule` / `failure` | `29689942939/attempt-1.zip` |
| `29716305206` | 1 | RQ2 late failure (position 2/2); RQ3 last failure | 2026-07-20T04:12:10Z | `schedule` / `failure` | `29716305206/attempt-1.zip` |
| `29751445176` | 1 | RQ3 next decisive success | 2026-07-20T14:37:12Z | `schedule` / `success` | `29751445176/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `29689942939` / attempt 1: `4_agent.txt` L2179, L2188, L2217; `1_safe_outputs.txt` L689, L692, L694, L698; `0_conclusion.txt` L356 (frozen coding evidence).
- RQ2 late failure `29716305206` / attempt 1: `4_agent.txt` L2278, L2287, L2316; `1_safe_outputs.txt` L675, L678, L680, L684; `0_conclusion.txt` L355 (frozen coding evidence).
- Run `29716305206` / attempt 1, `4_agent.txt` L2278–2287: Effective-token limit reached.
- Run `29751445176` / attempt 1, `4_agent.txt` L2179–2188: Main agent exits normally.
- Run `29751445176` / attempt 1, `0_conclusion.txt` L298–300: Actual and configured effective-token totals.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_annotation_materials/S015/workflow.diff:L1`: Compared workflow definitions did not change.

## S024

- **Repository:** [remix-run/react-router](https://github.com/remix-run/react-router) (ID `19872456`)
- **Workflow:** /review pull request (`.github/workflows/aw-command-review-pull-request.lock.yml`)
- **Pinned archive:** [`logs/19872456.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/19872456.tar)
- **Manuscript:** RQ3 Finding 6. Figure 5 includes the ending in its aggregates.
- **Evidence summary:** The last failure cannot find threat-detect. The next success installs and runs it with inspection input. The original no-input branch remains unexercised.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `34881068410` | 2 | RQ2 early failure (position 1/2) | 2026-09-14T18:29:00Z | `pull_request` / `failure` | `34881068410/attempt-2.zip` |
| `34892250438` | 1 | RQ2 late failure (position 2/2); RQ3 last failure | 2026-09-14T20:19:49Z | `workflow_dispatch` / `failure` | `34892250438/attempt-1.zip` |
| `34893197666` | 1 | RQ3 next decisive success | 2026-09-14T20:29:10Z | `pull_request` / `success` | `34893197666/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `34881068410` / attempt 2: `4_activation.txt` L292–293, L301 (frozen coding evidence).
- RQ2 late failure `34892250438` / attempt 1: `2_detection.txt` L406, L424–425 (frozen coding evidence).
- Run `34892250438` / attempt 1, `2_detection.txt` L307–310: Original no-input branch.
- Run `34892250438` / attempt 1, `2_detection.txt` L424–425: The required program is absent from PATH.
- Run `34893197666` / attempt 1, `2_detection.txt` L526–531: The required program is installed or located.
- Run `34893197666` / attempt 1, `2_detection.txt` L1061–1073: Inspection input is present and the detection result is parsed.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_logs/S024/next_success.workflow.lock.yml:L1636–1643,L1748–1754`: Configuration and conditions for the distinct Detection branches.

## S031

- **Repository:** [salmanmkc/superset-2](https://github.com/salmanmkc/superset-2) (ID `1317506241`)
- **Workflow:** Devin remediate (`.github/workflows/devin-remediate.lock.yml`)
- **Pinned archive:** [`logs/1317506241.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1317506241.tar)
- **Manuscript:** RQ3 Finding 7; Discussion §5.3. Figure 6b depicts this case; Figure 5 includes the ending in its aggregates.
- **Evidence summary:** The changed authentication path bypasses the old token precheck. The model process exits with code 1 after a missing finish_reason. The harness accepts an existing no-op and exits with code 0.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `30576840097` | 1 | RQ2 early failure (position 1/2) | 2026-07-30T19:54:24Z | `issues` / `failure` | `30576840097/attempt-1.zip` |
| `30576840427` | 1 | RQ2 late failure (position 2/2); RQ3 last failure | 2026-07-30T19:54:24Z | `issues` / `failure` | `30576840427/attempt-1.zip` |
| `30577251349` | 1 | RQ3 next decisive success | 2026-07-30T20:00:11Z | `issues` / `success` | `30577251349/attempt-1.zip` |

**Evidence locations**

- RQ2 early failure `30576840097` / attempt 1: `5_activation.txt` L256–257 (frozen coding evidence).
- RQ2 late failure `30576840427` / attempt 1: `5_activation.txt` L255–256 (frozen coding evidence).
- Run `30576840427` / attempt 1, `5_activation.txt` L255–258: Classic PAT is rejected at the original precheck.
- Run `30577251349` / attempt 1, `4_agent.txt` L1246–1261: Missing finish_reason, process exit 1, accepted no-op, and harness exit 0.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_annotation_materials/S031/workflow.diff:L29–38,L43–45,L57–60`: Old precheck removed and token source changed.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_logs/S031/next_success.supplement.json#/jobs`: Agent Job success.

## S016

- **Repository:** [miketsprague/super-basketball-league](https://github.com/miketsprague/super-basketball-league) (ID `1135804481`)
- **Workflow:** Repo Assist (`.github/workflows/repo-assist.lock.yml`)
- **Pinned archive:** [`logs/1135804481.tar`](https://huggingface.co/datasets/jaykay9999/GHAWTrace/blob/f50c109e3ebd832169f1035079943afe23c30dd7/logs/1135804481.tar)
- **Manuscript:** RQ3 Finding 7; Discussion §§5.1 and 5.3. Figure 6c depicts this case; Figure 5 includes the ending in its aggregates.
- **Evidence summary:** The model request passes at the same observable service route and model. Separate GitHub MCP repository reads fail with HTTP 401. Safe Outputs accepts an incomplete work report and the workflow succeeds.

| Run ID | Actual attempt | Role | Created (UTC) | Trigger / conclusion | ZIP member inside TAR |
| --- | ---: | --- | --- | --- | --- |
| `33326070899` | 1 | RQ2 early failure (position 1/8) | 2026-08-30T17:44:01Z | `schedule` / `failure` | `33326070899/attempt-1.zip` |
| `34045314081` | 1 | RQ2 late failure (position 8/8); RQ3 last failure | 2026-09-06T16:24:03Z | `schedule` / `failure` | `34045314081/attempt-1.zip` |
| `34151287423` | 2 | RQ3 next decisive success | 2026-09-07T18:21:20Z | `schedule` / `success` | `34151287423/attempt-2.zip` |

**Evidence locations**

- RQ2 early failure `33326070899` / attempt 1: `4_agent.txt` L4885–4886, L4924 (frozen coding evidence).
- RQ2 late failure `34045314081` / attempt 1: `4_agent.txt` L4885–4886, L4924 (frozen coding evidence).
- Run `34045314081` / attempt 1, `4_agent.txt` L4833–4839: Original visible client configuration and model.
- Run `34045314081` / attempt 1, `4_agent.txt` L4877–4886: Original model authentication fails with HTTP 401.
- Run `34151287423` / attempt 2, `4_agent.txt` L4833–4839: Subsequent visible client configuration and model.
- Run `34151287423` / attempt 2, `4_agent.txt` L4877–4880: Subsequent model call proceeds at the visible endpoint.
- Run `34151287423` / attempt 2, `4_agent.txt` L4889–4900: Separate GitHub MCP reads fail with HTTP 401.
- Run `34151287423` / attempt 2, `4_agent.txt` L4917–4918: Agent emits an incomplete work report.
- Run `34151287423` / attempt 2, `4_agent.txt` L4940–4944: Main agent exits normally.
- Run `34151287423` / attempt 2, `1_safe_outputs.txt` L1287–1296: Safe Outputs accepts the incomplete work report.
- Run `34151287423` / attempt 2, `0_conclusion.txt` L1369: Conclusion records incomplete work.
- `4_agent.txt:L4760,L8134–8138` (same archived run listed above): Earlier recorded model and service endpoint.
- `4_agent.txt:L4760,L8606–8610` (same archived run listed above): Subsequent model and service endpoint.
- [Auxiliary record](auxiliary_records.json), frozen locator `RQ3_logs/S016/next_success.supplement.json#/jobs`: Observed job conclusions after local error containment.
- The model comparison is scoped to the visible client-to-service route and model. The underlying credentials and upstream back end are unresolved.
