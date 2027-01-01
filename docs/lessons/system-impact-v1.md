# Whole-system impact and resource lifecycle

- Experience ID / version: `system-impact-v1`, check schema 1.
- Status: reusable planning rule explicitly requested; synthetic structural check verified; improvement on real production tasks must be measured separately.
- Applicability: each new or revised product requirement; use a concise impact scan for a confirmed single-system change, a detailed map for multi-system, data, asset, transaction or release changes.
- Symptom: a new resource is implemented in one component, but an upstream catalog, preview, downstream consumer, ownership transition or reload still uses old data. Individual unit tests may pass while the product journey fails.
- Likely cause: planning focused on the changed component, rather than the dependency graph, shared data contract, resource lifecycle and actual user journey. Assess the cause against real project evidence rather than presume it.
- Entry reason: an explicitly requested reusable workflow correction qualifies immediately; no artificial repetition count.
- Action: before production, identify scope, real entry and exit, upstream/downstream and owners, production/consumption contracts, resource stages, compatibility, failure and rollback. Map shared file/contract ownership and predefine a complete journey acceptance check. After production, verify the same candidate from its real entrance, including failed/missing/late resources, retry and persisted state. Update impacted tasks when the requirement changes.
- Positive example (synthetic): an animated illustration is produced and validated, registered with a stable asset identifier and version, truthfully previewed, acquired once, applied in the real viewer, restored after restart and recoverable after failure. Catalog, grant and viewer consume the same verified version.
- Negative examples (synthetic): only the final viewer is updated, while preview uses obsolete assets; an art file exists but the resource cannot be acquired/applied; a retry increments ownership twice; two partial tests touch every node but neither exercises the complete resource lifecycle; a missing stage is hidden under a blank non-applicability field.
- Minimum verification: `python3 -B tools/check-system-impact.py examples/system-impact.json` for the plan, with `python3 -B -m unittest discover -s tests -p test_system_impact.py -v` for positive and injected-fault cases; the production reviewer must challenge omitted real systems, status/contract accuracy, and perform the actual complete user journey from the supported entry.
- Validation result: 11 synthetic tests of the Python structural checker passed in a cloud Python process using the exact checker, test class and fixture bytes before publication. Complete lifecycle and reasoned single-system cases pass; omitted preview/use/restore, isolated system, no real-entry declaration, split lifecycle and malformed references are rejected. This validates declared structure only; no measured production improvement, external service call or actual product acceptance is claimed.
- Boundaries: check scope before implementation; do not create speculative features or require excessive documentation for a simple task. Genuine not-applicable stages require explicit reasons. Human/independent review still decides whether the map reflects actual code and whether the planned tests prove the real outcome. After a change, outdated assertions or unknown dependencies require renewed verification. If this check generates false passes or pointless friction, revise the rule and rerun same positive/negative fixtures.

## 需求追踪与共享交互组件（适用时）

- **适用**：新增或修改会触及多个页面、组件或交互状态的需求，尤其是返回、关闭、确认、通用按钮和转场。单一静态文案修订确认无共享影响后不必建立复杂组件账。
- **开工输入**：在授权项目记录中先读实际原始需求及最新修正、现行设计与已经验证的经验；再读当前实际源码、调用入口及既有实现。区别原话、解释、已验证事实和未证假设。以稳定需求/验收 ID 形成可机读的影响与验收映射：`requirement_ref, subsystem, entry, preconditions, state, action, expected_observation, forbidden_effect, dependency_ids, owner, check_id`（项目可用等价字段）。包含正常、未准备/禁止、取消、失败和恢复状态及跨系统资源或事务依赖；没有适用项写实证理由。校验 ID 唯一、引用与依赖可解析、每个要求可追踪到实际入口和可观察验收，验收必须可区分错误。现有 schema 1 检查器只保证其声明的生命周期与可达性，不自动验证这组新增建议字段，按需补项目受信检查，不伪造已运行。
- **共用组件先盘点、后分工**：列实际组件/模块路径与各调用者，记录各页语义、输入/输出、状态、变体、复用界面、已有重复实现及其原因；跨页相同语义优先复用现有稳定组件与共享设计 token/API。若需新共用实现，先冻结接口、主题/尺寸/禁用/焦点与键鼠触控语义、动效开始/终止/取消/减弱策略，再由单一所有者实现，其他页面依契约迁移。先小范围接入验证使用者，按依赖迁移再删除已确认无调用的旧实现，保留可逆版本。不同语义允许显式变体或不同组件；不为「全部共用」而合并不相容的业务，也不把局部样式复制到每个页面作为通用方案。
- **返回动作与动效责任**：区分离开页面、关闭浮层、取消未提交编辑和确认事务等不同意图；共享外观可共用组件，但由明确的调用契约决定相应目标、草稿/事务处理、回到谁的焦点和滚动位置。不要让所有返回/关闭共用一次无类型副作用。共享动效层统一持续时间、曲线、层级与中断/完结信号；系统或产品的减少动态效果可以跳过非必要视觉播放，但必须保留应发生的业务动作与最终可操作状态。不要让页面等待固定时长来猜共享动效完成。
- **视觉文案层级**：在共享组件和页面设计确定前，标记标题／对象／详细内容／真实状态／操作的语义角色与必要性，避免用分隔符把异义文案压成一行或为同一状态写重复解释。共用相同语义的组件和样式，不强行合并不同业务。按[UI 文案分层与换行准则](visual-acceptance-v1.md#ui-文案按语义分层与换行设计准则)在实际消费者验收，保留必要警示、可访问性和长文本适配。
- **匿名正反例**：设置页的返回按钮回父页且不提交，弹窗的关闭按钮关闭本层并把焦点还给触发者；编辑页未提交取消不写数据，明确确认才产生一次更新。四处按钮可共享图标、尺寸、焦点和动效 token，但各自的意图类型、目标和状态契约不同。反例一：复制四套按钮和转场，修复只在一页生效；反例二：共用一个“关闭”回调，取消编辑也写数据或过渡结束时把焦点送到旧页面；反例三：减弱动效后状态永远停在等待；即使静态画面相同或单页测试通过，也应失败。
- **最小验证**：在实际代码中追踪共享组件及全部范围内调用者，检查已移除的重复实现/硬编码 token 是否仍有有效引用。中断和恢复、正常返回、确认与取消、授权不足、减动分别从真实入口验证；按风险选择实际支持的窄/宽视口、键盘/触控和焦点，核对对应一次业务效果或应当零效果。录制实际操作前、中、落稳、返回的原始连续画面，单列视觉与权威状态结论，见[交互就绪](behavior-contracts-v1.md#interaction-readiness)及[视觉门禁](visual-acceptance-v1.md)。最小对照是在两个真实调用页用同一冻结版本检查共享样式/动效，并用上述不同返回语义的正反对照证明没有串行为。
- **边界**：这些匿名例子是待执行的验收设计，不是新增运行过的可执行测试、可访问性认证或实际性能提升数据。真实用户入口、调用关系和状态决定如何抽象；不要因清理组件扩大需求、移除重要授权确认或重做已正确的局部实现。仅发布普适字段、方法与合成示例，不公开原始需求、私有代码路径、资源或证据。

## 共用业务能力与接口复用门（适用时）

- **先找能力，不先造接口**：新需求进入设计时，按业务意图查已有系统、公共函数、组件、服务端入口、状态存储及全部真实调用者；不仅比较名称、路径或代码哈希。记录可复核的能力清单：`capability_id, owner, callers, entry, authoritative_state, data_contract, authorization_scope, version_or_role, effects, errors, idempotency, verification`（可用项目等价字段）。确认谁作权威读写、谁负责授权与回执、谁消费其结果。已具备同业务语义的能力应复用现有共同实现，新的入口只扩展调用用途；不要让同一能力平行运行多个互不一致的状态机、授权发起器或资源栈。没有实际消费者的接口不能靠未来可能会用证明其必要性。
- **有差异才分流**：现有接口不足时，先评估扩展其契约与兼容性；只有已证明业务语义、信任边界、角色、版本或外部协议不同且不能安全共享实现时，才建立明确的适配器或独立能力。标注差异、调用者、权威来源、授权范围及迁移／撤回计划。已有连接和会话仅在实际主体、供应方、用途权限及成本条件允许时复用；共享框架不自动扩大授权。合法不同角色与历史只读兼容适配器不算冗余，不能为合一删除实际隔离、已接受事务或历史读取路径。
- **合并门**：在同一冻结候选追踪每个受影响的真实调用者至权威实现，复核原入口和新入口的正常状态、错误／拒绝、授权、重试幂等、冷恢复、资源生命周期，以及可见交互的动效与焦点（适用时）；确认同一逻辑事务只按其真实语义产生一次副作用。保留负对照：没有授权、响应不确定、旧版本或错误角色、错误资源和不同语义不串流。逐步迁移后仅移除已证明无调用者且无历史兼容需求的重复实现。独立验收观察真正请求／状态／资源和画面，不以文件数减少、哈希相同、关键词校验或反复替换单词推断业务语义一致。
- **匿名正反例**：已有一个连接能力，新的报表生成入口在授权范围内复用它的会话状态和请求回执；两个入口的正常、过期、拒绝和重试结果在同一权威边界核对。另一角色的只读历史适配器不取得新写权限，保留独立访问控制及原记录。这两种是合理设计。反例：同主体同用途另造一套签发接口，既无消费者又重复授权；同一事务从不同页面进入独立账本或状态机；为旧适配器强行共享可写会话；相同哈希或文字通过却实际权限、状态或结果不同。最小验证按此对照检查调用图、实际入口、权威状态与唯一副作用，并用真实错权限／旧版本及迟到回执验证不串行为。此次按是否同意图、同一权威、真实消费者、授权保持、可观察结果和副作用唯一性，执行了 6 个匿名手写声明对照：2 个合理设计接受、4 个上述故障拒绝。仅是对照判定逻辑的合成验证，不是新增可执行仓库检查器，不宣称自动发现重复代码或新生产测试已运行。

## 制作阶段的真实小闭环与合流门（适用时）

**目的**：让开发自己发现首次接口接线、格式或资源消费错误，而不是将第一次生产者到消费者的贯通留给最终 QA。不替代上面接口复用门或 [verify-delivery](../../skills/verify-delivery/SKILL.md) 的独立正式验收。仅按真实影响扩展；经验证无共享影响的单域小改只需相关实际检查。

- **策划时冻结可失败的联合合同**：按已有能力与实际调用者明确每阶段输入、输出、唯一权威读写者、真实消费者、版本/身份及验收判定，预先记录代表输入、可观察产物、应有和禁止的最终状态。生成型资源特别要把意图/设计、逐项产出或合法复用、装配/校验、登记、实际显示/使用和持久恢复的身份贯通；不把外观类似、返回成功、拥有记录或生产者自报当成消费者真的可用。共同字段/长度、枚举、范围、索引和版本限制必须由同一权威合同约束生产者和消费者，独立业务语义或历史兼容才显式分流。并行制作前分配单一公共接口所有者，其余调用者按契约接入。
- **早做一条小而真实的纵向切片**：在最早可集成版本，作者经正常用户入口操作实际界面和权威业务状态，贯通至少一项代表输入至其真实消费者、完成结果及适用的退出/冷恢复；不要只调函数、看预览、测库存数或拼接各模块的单测。开发阶段需真实外部服务时，在合法权限与费用已核且不扩大授权的条件下尽早运行一个最小实际业务样本，区分连接成功、生成结果到达、业务已接受与后续真正使用。受控、离线或静态验证是有效开发方法，但有真实依赖未验证时标缺口，不能将其当成真实供应方闭环。稳定 QA 环境预检与制作并行启动，按 verify-delivery 的现有环境门复用合法授权、核容量及录制/回读能力。
- **内容语义和故障前移**：按 [生成式跨情境复验](generative-generalization-v1.md) 预先选通常输入、未参与拟合的不同机制/组合、合法部分完成或合理歧义及实际反例；核主体、对象、条件、所处阶段、前后状态和消费者实际行为，而非只查关键词或补单例特判。让针对失败的拒绝、修复与接受都有结构化理由：记录不含私人值的操作、阶段门、字段、原因码、当前尝试和允许重试范围、接受状态；明确未发、已发但未知、已接受而下游失败。未知请求先查其权威状态，不因诊断缺失重复派发；只在已授权且明确安全时按原合同执行有界修复，不降低验证标准或把未知写成事实。
- **作者交接与合流自验**：提交候选前，作者保存上述实际切片、关键正反、可回读证据及已知缺口。单一整合所有者使用明确的依赖版本、公共接口和角色边界，把生产者与所有受影响消费者合在同一候选；先重新运行实际小闭环及受影响的正反、恢复/重复副作用和跨入口回归，检查包内实际文件/资源与源码身份一致。若合流或局部修复改变任何相关合同，旧证据只作历史，重新核受影响入口与状态，不将不同版本的部分通过拼成完整通过。生产者小样或合流自验不通过，先回负责者修复，若缺真实资源则明确阻塞；不能把未做的首次集成当作完成交接。
- **独立验收不被替换**：开发自验是候选进入独立验收的前置筛选，非作者仍以同一冻结可运行成品、独立状态和实际目标服务/环境按原要求做完整流程，并核对原始动作、实际界面、权威结果及副作用。记录作者开发、合流工程验证、独立受控验收、独立真实外部完整验收和未测范围；前四类只在各自适用条件内成立。缺真实服务资格或完整结果时不得称正式通过，发布仍需制作人签收和实际交付核验。
- **匿名正反与最小验证**：一个配置器生成可替换的彩色零件，正例须能在实际界面确认零件与权威身份、所需槽位匹配，再取下、重新装入并冷启恢复；一个报告生成器引用已经记录的句子，应以精确原文位置与正确阶段关联，相关字段范围与实际消费者一致。反例为仅有漂亮预览但不能实际替换，状态显示成功而权威未登记，只跑拟合输入，替身结果冒称实际供应方、无授权仍发请求，拼接不同版本或合并后未复验，失败不明却重发，以及没有有效负对照。此次以十个匿名合成声明实际执行最小判定，接受两个合理方案（完整授权小闭环、确认无共享影响的单域小改），拒绝八项上述遗漏；这是声明分类的合成探针，不是新增仓库执行器、真实浏览器或供应方运行，也不度量产品质量。实际开发以真实动作、消费者结果、证据版本和失败原因核对，并保留独立验收门。
