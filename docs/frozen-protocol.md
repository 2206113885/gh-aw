# P02 连续失败实证研究：预先冻结的数据筛选与分析口径

冻结日：2026-11-28。本文固定研究对象、分母、时间边界和两项稳健性分析；后续只允许修复实现错误并记录版本差异，不根据结果更改阈值。

## 1. 数据与观察边界

- 使用 GH-AWTrace 发布修订 `f50c109e3ebd832169f1035079943afe23c30dd7` 的 `repositories`、`workflows` 和 `runs` 表。Run 与工作流按 `(repo_id, workflow_path/path)` 关联；独立 Run 按 `(repo_id, run_id)` 去重，工作流按 `(repo_id, path)` 定义。不以名称合并不同路径，也不按历史 YAML 版本拆开同一路径。
- 只用发布快照中 `created_at` 落在 UTC 闭区间 `[2026-06-23T20:38:22Z, 2026-09-21T20:38:22Z]` 的 Run。这个秒级边界由已审计的固定发布表推得，复现论文和数据卡片声称的 2,453,263 条 90 天日志窗口 Run；作者只公开了日级日期，因此秒级边界为**重建口径**，不是作者明示的采集时钟。记录这一限制，不随 API 当前数据调整边界。
- 保留 Fork 仓库、所有 Trigger 和所有 Stars 水平；不限定默认分支、PR 类型、日志可得性、Agent Job 是否实际执行或工作流任务类型。Stars 使用固定发布表中的快照数值，`Stars ≥100` 只作为稳健性子集。
- `runs.conclusion` 是主实验唯一成败标签：`success`=成功；`failure` 与 `startup_failure`=失败；其余状态（包括缺失值）不进入明确成败序列，也不打断相邻两次明确失败。主实验不以 API 当前结论替换发布快照的最终结论。

## 2. 主实验筛选与连续失败定义

按次记录筛选：固定版全部仓库、工作流、Run → 90 天窗口 Run → 结论明确的 Run → 窗口内至少两条明确成败 Run 的工作流及其 Run。每步给出仓库、工作流、Run 数，以及状态排除数。保留未达两条的工作流数量，避免幸存者分母含混。

在每个合格工作流内按 `created_at, run_id` 稳定排序。相邻失败 Run 构成一个失败片段；至少 2 条失败 Run 的片段是 CWF。工作流只要含至少一个 CWF 即为 CWF 工作流。主要比例的分母是所有合格工作流，分子是 CWF 工作流；片段数另报，不把片段当独立工作流。

对每个 CWF 片段保存长度、首末失败 Run 的 `created_at`、首末失败时间跨度。跨度是可观察的失败触发间隔，不是 Agent 实际执行耗时。若片段前后均可在窗口内观察到成功 Run，记为**完整**，另报首失败至下一次成功 Run 的触发间隔；若缺少前侧、后侧或两侧成功，则分别记为左截断、右截断、双侧截断。这些边界片段仍计入 CWF 主比例和片段总数，但不把其长度或时间解释为完整寿命。对于完整片段也不将成功结论直接解释为 Agent 恢复。

报告 CWF 工作流数/比例；完整与三类不完整片段数；长度和时间跨度的中位数、90 分位、最大值；完整片段的首失败到下一次成功间隔。可同时给出全部失败片段（包括长度 1）作为核查量，但不混入 CWF 片段分母。

## 3. 两项预指定稳健性分析

1. **Stars ≥100。** 在发布快照 Stars 达阈值的仓库上，完全重复主实验的成败、资格、排序、CWF 和片段统计。报告该子集的仓库、工作流、Run 与 CWF 分母，并将比例与全体结果并列。Stars 缺失者留在主实验，不进入该子集。
2. **Run 与 Attempt。** 在上述窗口内所有声明 `run_attempts>1` 的 Run 上，原研究使用只读 GitHub API 建立历史缓存以保存发布快照所声明的第 `1..run_attempts-1` 次历史 Attempt 的结论、`run_started_at` 和校验用 `head_sha`。最终 Attempt 使用发布快照的结论和原始 JSON 中的 `run_started_at`。绝不请求或加入当前 API 中比快照 `run_attempts` 更多的 Attempt；开始于窗口之后的 Attempt 也不进入比较。只在**该工作流窗口内所有 Run 的相关 Attempt 历史完整、时间非空、SHA 一致且没有结论明确的窗口后最终 Attempt**时纳入同一工作流比较集合。缺失、404、权限拒绝、时间缺失、SHA 不符、窗口后 Attempt 各自计数。若某工作流有一条缺史 Run，整条工作流从成对比较排除，主实验不受影响。对相同工作流集合，Run 级仍按独立 Run 的 `created_at, run_id` 和快照最终结论计算；Attempt 级按实际 `run_started_at, run_id, attempt` 排序，应用同一成败和 CWF 定义。报告两个比例、片段数、工作流分类转变及差值。Attempt 比较是条件子集，不外推为全体 Run 的无偏重运行效应。

## 4. 数据取得、复现与后续边界

API 缓存只保存标量字段和请求状态，按 `(repo_id,run_id,attempt)` 去重，允许断点续采；原始发布表和日志不改写。固定版清单及文件哈希保存在既有数据资产中。API 当前返回值只作为历史 Attempt 佐证，不用于重写主实验的快照结论。采集覆盖率以**预期历史 Attempt 数**为分母；工作流级完整覆盖另报。因 GitHub 留存、权限、删除和速率限制，未取得的历史不推断为未执行。

P02 只研究**报告结论的时间连续性**。失败原因、Activation/Agent/工具调用阶段以及成功是否真实恢复，留给后续 RQ2/RQ3，须结合日志可得性与人工核查分析。

## 方法依据

- [GH-AWTrace](https://arxiv.org/abs/2611.06866)：固定数据源及日志窗口。
- [Test Alert Snooze, ESEM 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.24/LIPIcs.ESEM.2026.24.pdf)：相邻**明确**结果的连续性；其分析单位是测试方法，本研究是工作流 Run，不能直接比较发生率。
- [Stuck on Red?](https://arxiv.org/abs/2610.41863)：Run 级失败片段、边界截断及历史 Attempt 对序列的影响；本研究有意保留 Fork 与全部 Trigger，且将不完整片段单列。
- [Why Do GitHub Actions Workflows Fail?, TOSEM 2026](https://doi.org/10.1145/3749371)：成败序列不足以判定根因，故原因分析后置。
- [On the Reruns of GitHub Actions Workflows, TOSEM 2026](https://doi.org/10.1145/3795771)：重运行可能改变最终结论，须区分 Run 与 Attempt。
- [The Fault in Our Stars, ECOOP 2024](https://doi.org/10.4230/LIPIcs.ECOOP.2024.27)：大规模仓库筛选的可复现性与 Stars 选择偏差；因此保留低 Stars 仓库并做阈值子集分析。


本复现包沿用上述冻结口径。历史 Attempt 来自已保留的标量投影，复算不会请求 GitHub Actions API。
