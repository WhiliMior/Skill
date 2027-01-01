---
name: verify-delivery
description: Independently verify a frozen candidate with actual checks and evidence, then gate delivery. Use when accepting software, design assets or release artifacts; do not claim success from producer self-reports.
---

# Verify delivery

Use `tools/skillflow.py` from this repository and the [README](../../README.md) for exact CLI examples.

- Require the producer and integration owner's [pre-handoff vertical-slice evidence](../../docs/lessons/system-impact-v1.md#制作阶段的真实小闭环与合流门适用时) where applicable. Independent QA is a separate gate, not the first time the combined product is exercised; missing or blocked producer evidence must remain explicit, not silently waived by a later unit-test count.
- Check the actual candidate independently, with the project's real entry point and declared requirements; save evidence of concrete actions, observations and artifact version. Use separate workspace or fresh test state, not the producer's assertion.
- For implemented local adapters, use `record-proof TASK --verifier ID --check CHECK --artifact PATH` for every required check. The ledger rejects producer self-attestation, unsupported arbitrary commands and stale artifact fingerprints. It re-executes checks at `verify TASK --artifact PATH`.
- For visible work with a defined design source, enforce the [approved visual design contract](../../templates/visual-contract.md) and [visual acceptance lesson](../../docs/lessons/visual-acceptance-v1.md#确定设计源的派发制作与真机对照适用时). Independently open the exact authorized design revision and compare real candidate captures side by side at matching supported viewports/states, including actual asset-success, loading, missing, error, first screen and essential CTAs as applicable. Structural and interface success, design review, images of a mockup, generated-but-unused assets or captures of another build are not visual acceptance. Require separate visual/functional and any needed real-provider provenance gates before integrated release. Hold material unsanctioned deviation or missing required evidence; do not count it as accepted/complete.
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

### 无浏览器 QA 宿主的官方 CLI 授权准备步骤（仅适用获准的原生设备授权）

先按上节复用合法且有效的现有连接；下面是原生远程登录／正常状态目录发生 I/O 故障时的可重复流程，不是更换账号或绕开权限的办法。

1. **锁定环境**：在实际将运行冻结成品的、经过授权的远程 QA 宿主核对环境身份、独立测试数据、工作目录与可用空间。实查应用运行用户、CLI 状态目录和数据库所需位置是否可正常读写，而不是只验证测试控制端的登录。保留非敏感探测结果。
2. **核对官方工具和当前授权**：执行 `codex --version`、`codex login --help`、`codex login status`，检查当前版本支持的原生授权及运行服务模式；核对组织／用户允许该方式、供应方、模型与本轮费用范围。凭据存在或 CLI 显示已登录而应用服务仍不能打开状态数据库，应记为运行前置故障，不算连接成功。
3. **合法隔离本地状态故障**：若确认为文件系统／数据库状态问题，且获准宿主允许新的测试状态目录，在该宿主创建仅测试运行用户可访问的干净、可写目录，将测试 CLI 与产品所启动的 app-server 统一指向该 `CODEX_HOME`（示例变量，而非实际目录：`CODEX_HOME="$QA_CODEX_HOME" codex login status`）。保留原状态不改；不复制凭据、私人配置或授权缓存，不改组织策略、证书、信任或安全设置。观察独立状态是否确实未登录并能正常写入；存在可直接恢复的有效会话则优先复用。
4. **原生设备确认**：在允许设备认证且确需登录时，用同一测试状态运行 `CODEX_HOME="$QA_CODEX_HOME" codex login --device-auth`（先核当前 CLI 支持该参数）。由该次官方流程发起安全的一次性用户确认，用户自行在核对官方域名后的设备页完成登录、核对请求并输入当次码。等待原 CLI 进程返回实际授权成功；不在复盘、仓库、命令示例或录屏中记录任何一次性码、完整授权 URL、令牌或身份信息，不跨主体转移认证。设备认证未启用、管理员禁止、TLS 校验失败或出现安全警告时停止，按官方正常授权流程解决，不绕过。
5. **从授权到真实调用逐级验收**：用同一状态和运行用户执行 `codex login status`，再核实际 app-server 可启动、身份类型与允许额度可查、应用正常连接界面能读取对应模型目录。仅选用户已许可且适合测试的低成本模型／推理档和已许可额度；普通订阅状态并不自动证明额外费用绝无可能，费用不明则先停。通过实际产品正常连接／业务入口发一个最小获准请求，取得真实、匹配的来源回执且产品接受实际回复。如果前几级通过而真实回复未完成，状态为“授权或目录已就绪，真实请求资格待验”。
6. **复用、冷启和留证**：按同一合法宿主的安全认证存储方式复用有效会话，启动正式 QA 前重新核同一运行环境、配置和正常真实入口；冷重启或环境代次变化复查必要资格。记录版本、检查编号、成功／失败阶段、实际非敏感回执和后续结果。严格区分真实正式 QA、离线验收与受控开发测试；连接一次成功或一份账号状态不能签完整业务流程。遇未知请求先查权威结果再决定后续操作，不自动重发。第三方网关若走 OAuth 等独立路线，应按其官方允许机制单独建立并核验，不能互换认证或自动转为另一计费路径。

官方参考：[认证方式与远程设备登录](https://developers.openai.com/codex/auth)、[CLI 命令参考](https://developers.openai.com/codex/cli/reference)、[配置参考](https://developers.openai.com/codex/config-reference)。命令以现场官方版本的帮助和管理员权限为准。正例：普通状态目录 I/O 故障经允许的干净测试状态与官方确认恢复，真实应用入口取得对应回复后才进入正式 QA。反例：登录状态或目录列表成功但服务数据库仍打不开、TLS／管理权限拒绝、只有替身回执或真实回复尚未到达，均不得签真实 QA。此流程来自实际连接阶段的复盘；不宣称本仓已新运行外部模型或完整产品验收。

- For features that add or change a shared business capability, verify the [capability reuse contract](../../docs/lessons/system-impact-v1.md#共用业务能力与接口复用门适用时) at all affected real consumers before merging. Exercise the authoritative state, authorization, resource and idempotency boundaries; keep legitimate role/version differences intact, and do not infer equivalence from shared labels or identical bytes alone.

## Multi-lane product closeout

- The coordinating producer governs the complete deliverable, not just the number of returned tasks. Keep the approved original requirement/version linked in each private task card. Verify what was realized, whether the actual experience improved under the same comparison conditions, and whether the complete user journey works across affected systems. Pursue worthwhile polish within the authorized scope, not feature creep.
- Every required lane must have real independent proof against the current integrated candidate. A pass on a prior artifact, a blocked verifier, a design illustration or a production self-report does not clear the lane. Review evidence and record actual pass/fail/not-run; scope changes need a separately traceable decision, not a hidden omission.
- When accepting one integrated release, use the [batched acceptance rule](../../docs/lessons/continuous-delivery-v1.md#integrated-release-acceptance-in-batches-when-the-deliverable-is-one-product): plan independent reachable paths and lawful isolated states before testing, continue unaffected lanes on the same freeze, collect the round's confirmed defects, then reverify the revised integration. Keep blocked or untested scope distinct from passed checks; avoid a release per isolated fix. For historical display regressions apply [read-only historical recovery](../../docs/lessons/behavior-contracts-v1.md#historical-read-tolerance) rather than imposing new-completion or payment verification on already completed local content.
- An independent integrated reviewer exercises the real end-to-end entry point. The assigned coordinating producer, separate from production owners, makes the overall go/no-go decision on that same exact candidate from the evidence and actual outcome. If anything fails, route the correction to its owner, freeze the revision, and reverify affected checks before delivery.
- Check [delivery closeout](../../templates/delivery-checkup.md) with `python3 -B tools/check-delivery-closeout.py <private-closeout.json>` when available. This is an additional declaration-completeness gate, not identity verification or proof of real observations. Ready for delivery and actual delivery are distinct; close only after actual verified receipt (or an explicit user stop, recorded as such, not as success).

For scoped selection, versioned artifacts, readiness-dependent transactions, or rendered rigs, use the relevant [behavioral probes](../../docs/lessons/behavior-contracts-v1.md). The fixtures do not replace actual product tests.

对于异步导航、转场及触发外部供应方的交互，按[导航完成不等于交互可用](../../docs/lessons/behavior-contracts-v1.md#interaction-readiness)从真实入口验证就绪、实际点击、请求／响应和业务状态；无请求不得误判为供应方失败。

For visible interactions and continuous rendered output, apply [separate visual acceptance](../../docs/lessons/visual-acceptance-v1.md) where relevant. An accepted route or correct business state alone does not clear a visual defect; the synthetic example is not a measurement of a user device or a universal frame threshold.

### 逐功能分支持续验收（适用可独立运行的多项改动）

- **减少等待而非降低标准**：从同一已知可回滚母版本按真正独立的功能和共享接口划分改动。每项制作完成后冻结对应改动、精确源码/产物身份、依赖与原验收范围；如果可实际运行，独立生成该功能的可测候选，不等待其他无关任务全部合包。并行受独立验收能力与共享冲突限制；不能独立运行或依赖尚未具备的功能明确阻塞，不为增加分支而拆坏用户旅程。
- **各支真实入口、独立状态**：分支包包含实际运行入口、版本和产物清单、原验收范围、失败／未知状态和回滚说明。每支及其角色使用唯一测试数据命名域并校验实际身份，不接受旧包、旁支、错误角色、别名或改名旧数据目录混用；共享外部授权及费用只在获准条件下使用。同设备资源或端口冲突须另环境或独立调度。独立 QA 不修改冻结产物，不覆盖生产或正在验收的旧版本。
- **三类结果并行分账**：功能隔离验收证明该分支从真实适用入口到可观察业务结果、关键负控、恢复和一次副作用；真实供应方专项证明合法真实调用、匹配回执、产品接受及实际消费；成品集成验收在每项合流后的同一冻结版本复查变化、共享合同的语义冲突、完整真实用户旅程和旧版本回滚。前两类通过不替代第三类；各项独立通过即可进入该项的集成判定，通过后逐步合入，失败保留原分支返工，其它不相关支继续验收。整体验收依据实际版本结果，不以累计分支通过数、没有文本冲突或旧包的通过冒充当前集成成功。
- **最小正反与验证边界**：一次实际私有工作流的匿名化基础验证中，冻结母包逐文件与精确源码匹配；隔离候选的真实启动器小型替身试验，两种角色各四次正常／冷启动、同实例安全复用，各十八个旧路径、旁支、错误角色、未封旧状态、别名及忙实例等拒绝全部符合预期，原对照数据未动。该小试只证明隔离启动机制和负控，不证明真实产品 GUI、供应方或分支业务完整通过。普通正例是可独立使用的新功能冻结后立即由非作者验收，旁支不必等待；反例是同一旧档混测、多支用不同版本结果拼成整体通过、或无冲突合并后不再检查语义和真实结果。记录实际用时、返工、失败阶段和是否仍阻塞，后续才能评价周期是否确实改善。
