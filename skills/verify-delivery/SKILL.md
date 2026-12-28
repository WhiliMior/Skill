---
name: verify-delivery
description: Independently verify a frozen candidate with actual checks and evidence, then gate delivery. Use when accepting software, design assets or release artifacts; do not claim success from producer self-reports.
---

# Verify delivery

Use `tools/skillflow.py` from this repository and the [README](../../README.md) for exact CLI examples.

- Check the actual candidate independently, with the project's real entry point and declared requirements; save evidence of concrete actions, observations and artifact version. Use separate workspace or fresh test state, not the producer's assertion.
- For implemented local adapters, use `record-proof TASK --verifier ID --check CHECK --artifact PATH` for every required check. The ledger rejects producer self-attestation, unsupported arbitrary commands and stale artifact fingerprints. It re-executes checks at `verify TASK --artifact PATH`.
- Missing evidence, wrong output, invalidated candidate or unsupported real verification is a blocker, not a pass. Report checks actually run, failures and anything untested. Don't infer independent identity from role strings or trust a mutable ledger as a cryptographic signature.
- For long-running or costly-to-recreate work, use [durable checkpoints](../../docs/lessons/checkpoint-durability-v1.md) before review/long tests; independently re-read exact received bytes. A prior fingerprint cannot replace a missing candidate.
- After a fix, freeze the revised artifact and repeat affected verification. Use actual remote tooling to verify publication separately; local state never proves deployment.
- If the delivery mechanism lacks a suitable executable adapter, perform the real project checks and report the scope and limit; propose a trusted adapter rather than inventing a successful check. Do not record fictional evidence.

## 独立固定验收环境的资格（适用多轮产品迭代）

- **先资格验收，再交给制作**：在授权范围选择稳定的独立 QA 环境、隔离测试档/数据和实际支持的目标平台，不在制作者正在变化的工作区或真实用户状态里盲测。以项目现成、已知版本产物，从正常用户入口先做短而真实的基线操作；核实运行依赖、必要交互/网络接口、预期请求回执以及原始录制和取证链。任务确需真实外部模型或服务时，仅凭合法授权与可接受的成本条件做限定实际调用，分别核验服务调用与具体业务结果。有合法离线或受控替身时用于其适用功能，但不能替代真正要求真实供应方的资格或验收。环境未具资格时按实际能完成的独立低风险工作重排，不用未经授权设备或额外付费补齐资格。
- **制作与验收交接**：制作工作区保留可变源码与内部自测，独立验收者从冻结的成品、版本身份、哈希/资源清单、入口、测试状态、要求映射和实际验收范围开始；不临时改成品或测试业务状态造通过。按[持久检查点](../../docs/lessons/checkpoint-durability-v1.md)接收并回读实际字节，同一成品变更重新签收和复验受影响项。固定的 QA 环境是可复验的测试基线，不是所有后续版本或不同设备的永久通行证；依赖、授权、入口或状态改变时重新核对应资格。
- **匿名正反与最低验法**：已有应用A能从正式包打开一项只读记录，在同一隔离环境真实操作可见、数据匹配并留原录；作者提交B后独立接收其哈希一致成品，按同一入口复查变化和负例，保留实际版本、网络或权威状态及画面。反例：使用制作中工作区代替B、拿A的通过记录签B、受控返回冒称真实服务、目标平台或录制不可用却宣布完整验收，或定位错误且根本没发请求却报告供应方故障。出现可自主消除的可逆阻碍先主动核实际环境/测试/产品阶段并有限解决；未知请求不重复发，无法解除主动报告缺口。环境故障按[真实环境预检与有界恢复](../../docs/lessons/checkpoint-durability-v1.md#执行环境故障的主动恢复适用时)处理，定位/可用性按[交互就绪](../../docs/lessons/behavior-contracts-v1.md#interaction-readiness)。最小复验记录A资格、B接收与入口操作、实际成功/失败/未测；只有受控证据时在最终报告明确标记。上述为通用验证设计和人工可观察合同，未宣称新增运行过的测试、真实模型、外部费用或目标设备通过。

## Multi-lane product closeout

- The coordinating producer governs the complete deliverable, not just the number of returned tasks. Keep the approved original requirement/version linked in each private task card. Verify what was realized, whether the actual experience improved under the same comparison conditions, and whether the complete user journey works across affected systems. Pursue worthwhile polish within the authorized scope, not feature creep.
- Every required lane must have real independent proof against the current integrated candidate. A pass on a prior artifact, a blocked verifier, a design illustration or a production self-report does not clear the lane. Review evidence and record actual pass/fail/not-run; scope changes need a separately traceable decision, not a hidden omission.
- An independent integrated reviewer exercises the real end-to-end entry point. The assigned coordinating producer, separate from production owners, makes the overall go/no-go decision on that same exact candidate from the evidence and actual outcome. If anything fails, route the correction to its owner, freeze the revision, and reverify affected checks before delivery.
- Check [delivery closeout](../../templates/delivery-checkup.md) with `python3 -B tools/check-delivery-closeout.py <private-closeout.json>` when available. This is an additional declaration-completeness gate, not identity verification or proof of real observations. Ready for delivery and actual delivery are distinct; close only after actual verified receipt (or an explicit user stop, recorded as such, not as success).

For scoped selection, versioned artifacts, readiness-dependent transactions, or rendered rigs, use the relevant [behavioral probes](../../docs/lessons/behavior-contracts-v1.md). The fixtures do not replace actual product tests.

对于异步导航、转场及触发外部供应方的交互，按[导航完成不等于交互可用](../../docs/lessons/behavior-contracts-v1.md#interaction-readiness)从真实入口验证就绪、实际点击、请求／响应和业务状态；无请求不得误判为供应方失败。

For visible interactions and continuous rendered output, apply [separate visual acceptance](../../docs/lessons/visual-acceptance-v1.md) where relevant. An accepted route or correct business state alone does not clear a visual defect; the synthetic example is not a measurement of a user device or a universal frame threshold.
