# 通用经验索引

仅纳入可以公开且具有实测依据的经验；候选与已验收条目区分。新反馈先匹配已有类别和验证，再新增条目。没有变化不提交。

| 经验 ID | 适用场景 | 状态 | 验证版本 | 经验文档 |
|---|---|---|---|---|
| system-impact-v1 | 新需求的整体系统影响、共用能力与资源生命周期 | 已核合成门禁；能力复用需实际调用者复验 | impact-map schema 1；11 个合成测试；能力复用人工门补充 | [经验](../docs/lessons/system-impact-v1.md) / [能力复用](../docs/lessons/system-impact-v1.md#共用业务能力与接口复用门适用时) / [Skill](../skills/system-impact/SKILL.md) |
| checkpoint-durability-v1 | 长时研发候选及关键证据可恢复、接收端校验 | 已核合成正反例，真实存储恢复另计 | 字节恢复探针 v1；6 个合成测试 | [经验与检查](../docs/lessons/checkpoint-durability-v1.md) |
| continuous-delivery-v1 | 长时多任务跟进、原需求溯源、固定验收环境资格与制作人整体验收 | 已核合成门禁；完整批次另有实际独立闭环观察，真实供应方资格和运行范围须分别实测 | closeout schema 1；12 个合成测试；真实环境资格、原生远程授权步骤、正式 QA 来源与同候选完整矩阵／集中修复人工门补充 | [经验](../docs/lessons/continuous-delivery-v1.md) / [完整批次](../docs/lessons/continuous-delivery-v1.md#integrated-release-acceptance-in-batches-when-the-deliverable-is-one-product) / [跟进签收模板](delivery-checkup.md) / [验收环境资格](../skills/verify-delivery/SKILL.md#真实供应方端到端验收的环境门适用时) |
| selection-scope-v1 | 自然语言选择、前态与约束作用域 | 合成正反例通过，产品实测另计 | 探针 v1；4 个测试 | [经验](../docs/lessons/behavior-contracts-v1.md#scope) |
| asset-lineage-v1 | 持久制品来源、渲染隔离、迁移与已完成旧内容的温和读取 | 合成正反例通过；旧档读取另有独立受控及目标系统正反实测，其他历史范围另验 | 探针 v1；3 个测试；旧完成内容／当前事务区分的人工门补充 | [经验](../docs/lessons/behavior-contracts-v1.md#lineage) / [历史只读恢复](../docs/lessons/behavior-contracts-v1.md#historical-read-tolerance) |
| ready-commit-v1 | 实际可用状态、导航后真实交互与幂等提交 | 3 个合成提交正反例通过；交互就绪另有实际独立正反对照，其它产品须复验 | 探针 v1；3 个合成测试；真实入口/请求/业务状态补充 v1；最简恢复合成探针 | [提交经验](../docs/lessons/behavior-contracts-v1.md#readiness) / [交互就绪](../docs/lessons/behavior-contracts-v1.md#interaction-readiness) / [最简恢复](../docs/lessons/behavior-contracts-v1.md#minimal-visible-recovery) |
| visible-rig-v1 | 实际可见像素、骨架、动作、多档显示和既定设计源的兑现 | 原合成正反例通过；文案分层为明确设计准则，产品实际复验另记；固定设计源交接、实际产品视觉对照为人工门 | 探针 v1；3 个测试；设计源／同候选图像合同与多档视觉人工门；运行时重排/命中几何对照（18断言合成探针含恢复；产品实测另记）；UI 文案层级及语义换行人工门 | [经验](../docs/lessons/behavior-contracts-v1.md#rig) / [视觉门禁](../docs/lessons/visual-acceptance-v1.md) / [文案分层](../docs/lessons/visual-acceptance-v1.md#ui-文案按语义分层与换行设计准则) |
| generative-generalization-v1 | 生成式跨情境复验、阶段证据与完整链 | 已有真实正负对照和独立整链复验；其它输入另测 | 证据范围与完整链复核补充 v1；可空创作说明与独立订单边界（2 个合成对照） | [经验](../docs/lessons/generative-generalization-v1.md) |
| example-only | 合成示例，不代表实际经验 | 示例 | 未验收 | [模板](lesson.md) |

公开索引不记录私人案例或原反馈事件标识。
