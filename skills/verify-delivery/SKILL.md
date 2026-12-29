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

### 真实供应方端到端验收的环境门（适用时）

- **资格必须与用途匹配**：对需要真实模型或第三方服务的可复用 QA 环境，先核当前合法身份、可使用的实际供应方与模型、用户批准的费用／配额边界及正常入口。登录成功、模型列表可见、连接检测、离线脚本、替身和源码检查分别记录，均不能单独签为真实端到端环境就绪。成本或权限不明即停在真实调用前，不为验收扩大授权。
- **先准备正确的连接方式，再启动正式跑测**：记录可公开的连接机制类型与验证状态，而非授权秘密。官方服务的原生设备授权／客户端登录和第三方网关的 OAuth（例如 PKCE）是不同入口、授权主体、续期及费用路径；只凭一个已登录的页面不能推断另一方式已经授权。预检时核实实际运行环境的配置选择、有效授权、可用供应方及真实请求来源。已有授权通过正规原生会话复用或续期仍有效时，先自行准备，不重复打断用户；只有正常授权流程确需用户操作才提供安全的官方授权入口并等待确认，随后重新核对实际状态。不将设备码、带授权参数的链接、令牌、密钥、私人身份或凭据位置写入经验、日志或仓库。匿名正例：当前原生连接可用且费用边界已核，真实应用请求收到对应来源回执；反例：网关登录成功却走未授权的另一供应方，或把模型列表、旧设备授权、过期会话当实际调用，均不得放行。实际模型调用失败须记录为失败或阻塞，不能计入通过。
- **正式 QA 与开发验证分账**：若产品验收明确要求真实模型，每轮正式 QA 都先在实际运行的获准验收宿主中准备连接，并通过产品正常入口确认至少一次与选定供应方匹配的真实模型回复且已被产品接受。通过此资格预检才开始计正式跑测；开发期单元测试、模拟、预写离线、直接文本演示和连接资格本身均另计，不可充作真实 QA。正式每轮保留同候选、运行身份、实际来源及所需回复的证据；遇断连、退化为替身或应生成而没有真实回复时，标失败、阻塞或未测，按真正完成的阶段报告，不把这轮算入真实成功。需要单独验收离线能力时，按原需求另设离线验收项，而不替代真实模型必验项。
- **同一冻结版本的代表性完整闭环**：在独立匿名测试状态，从正常用户入口完成至少一条确实依赖该供应方的代表性用户旅程，保留与本次实际请求匹配的供应方来源及回执、应用实际接受和使用结果的证据、权威状态变化，以及正常退出、冷启和恢复后的一致性。需要录制和独立评审时，先核真实录制可解码、可依法持久保存和回读，随后由非制作者复查该实际过程和结果。单次真实回执可证明对应调用，不证明完整业务闭环；通过一条代表路径不证明所有路径或所有设备。
- **会过期的资格与跟进**：资格记录绑定实际环境代次、候选版本、供应方、授权与成本条件、测试输入范围。环境重建、依赖或版本改变、授权撤回／到期、供应方连接失效或证据不能回读时，暂停受影响的真实验证并复核相应资格；不把旧登录、旧回执或另一版本结果沿用为当前许可。在持续任务约定的真实检查周期核对这一状态，先处理可逆的正常环境问题、保全原在途请求与实际证据；未知请求不自动重复，不绕开拒绝或费用边界。其余合法受控工作可继续，但报告清楚区分环境未就绪、入口失败、供应方失败、业务失败和未运行项。
- **最小正反对照与范围**：在同候选、同入口与输入范围下，正例是获准的真实请求有匹配回执，完整代表旅程的应用结果及冷恢复均成立，独立评审所需原证可取。反例是仅登录成功、仅替身生成、真实请求成功但应用结果未接受、恢复后丢失结果或重复扣费、凭据已到期仍沿用旧证、录制不可回读却声明已评审。分别记录当前资格和实际运行结果；无合法真实调用资格的样本只能检验分类和停止行为，不要求真正发请求。此条是已有实际验收中的通用证据边界补充，不宣称本仓新运行外部模型、录制或新增可执行验证器。

- For features that add or change a shared business capability, verify the [capability reuse contract](../../docs/lessons/system-impact-v1.md#共用业务能力与接口复用门适用时) at all affected real consumers before merging. Exercise the authoritative state, authorization, resource and idempotency boundaries; keep legitimate role/version differences intact, and do not infer equivalence from shared labels or identical bytes alone.

## Multi-lane product closeout

- The coordinating producer governs the complete deliverable, not just the number of returned tasks. Keep the approved original requirement/version linked in each private task card. Verify what was realized, whether the actual experience improved under the same comparison conditions, and whether the complete user journey works across affected systems. Pursue worthwhile polish within the authorized scope, not feature creep.
- Every required lane must have real independent proof against the current integrated candidate. A pass on a prior artifact, a blocked verifier, a design illustration or a production self-report does not clear the lane. Review evidence and record actual pass/fail/not-run; scope changes need a separately traceable decision, not a hidden omission.
- An independent integrated reviewer exercises the real end-to-end entry point. The assigned coordinating producer, separate from production owners, makes the overall go/no-go decision on that same exact candidate from the evidence and actual outcome. If anything fails, route the correction to its owner, freeze the revision, and reverify affected checks before delivery.
- Check [delivery closeout](../../templates/delivery-checkup.md) with `python3 -B tools/check-delivery-closeout.py <private-closeout.json>` when available. This is an additional declaration-completeness gate, not identity verification or proof of real observations. Ready for delivery and actual delivery are distinct; close only after actual verified receipt (or an explicit user stop, recorded as such, not as success).

For scoped selection, versioned artifacts, readiness-dependent transactions, or rendered rigs, use the relevant [behavioral probes](../../docs/lessons/behavior-contracts-v1.md). The fixtures do not replace actual product tests.

对于异步导航、转场及触发外部供应方的交互，按[导航完成不等于交互可用](../../docs/lessons/behavior-contracts-v1.md#interaction-readiness)从真实入口验证就绪、实际点击、请求／响应和业务状态；无请求不得误判为供应方失败。

For visible interactions and continuous rendered output, apply [separate visual acceptance](../../docs/lessons/visual-acceptance-v1.md) where relevant. An accepted route or correct business state alone does not clear a visual defect; the synthetic example is not a measurement of a user device or a universal frame threshold.
