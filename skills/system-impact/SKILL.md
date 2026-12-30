---
name: system-impact
description: Trace the whole-product effect of a new requirement before work, including inputs, downstream consumers, entry UX, resource lifecycle, compatibility, failure recovery, and real end-to-end acceptance.
---

# System impact

A feature is a change to an existing product and its relationships, not an isolated implementation. Apply this check whenever a new or revised requirement arrives. Scale the detail to the actual impact: a verified single-system edit can have a very short map, while cross-system changes need explicit boundaries and contracts. Do not expand the authorized scope merely because an impact was discovered.

1. State the user's outcome and authorized boundary. Read current product code, data, interfaces and actual entry paths, rather than rely on remembered architecture. Mark facts, assumptions and unknowns separately.
2. Map upstream and downstream systems and the affected user journey. For each node identify its owner, observable impact and input/output contract. For each dependency, record producer/consumer, stable identity or version, compatibility and failure handling. Include all real user entrances, feedback and return/recovery paths.
3. Trace every affected resource: produce, validate, register, preview, acquire, use, persist/restore, failure/recovery. For stages that do not apply, give a concrete reason. Explain how the same authorized asset/data reach each consumer; avoid independent divergent catalogs. Do not assume that a produced resource is visible, owned, usable or recoverable merely because it exists.
4. Turn mapped impacts into scoped task cards with nonoverlapping owners, a shared contract before parallel production, dependencies that must be delivered first, and acceptance at the actual user entry. Protect existing behavior, stored records, old versions, transactions, authorization, error recovery and rollback. Plan negative cases (missing/invalid/late resources, repeat commands, stale versions), including how the old outcome remains recoverable.
5. Run the planning completeness check on a filled [example-shaped map](../../examples/system-impact.json) when there is an execution environment:

   ```sh
   python3 -B tools/check-system-impact.py path/to/impact-map.json
   ```

   It checks structure and reachability of declared nodes, lifecycle stage declarations, and whether one planned journey covers all applicable stages of a resource. It cannot discover unlisted systems or infer whether a declared edge, non-applicability reason, or test expectation is true. The coordinator and an independent reviewer must inspect the real product and test the complete user journey. A structurally complete plan is not an accepted product.
6. After production, verify the same resource/version at producer and consumer, and exercise the end-to-end journey and failure/rollback path on the same candidate. Preserve pass/fail/not-run as separate facts. Refresh the impact map when requirements change or a dependency moves, and repeat affected checks before merging or delivery.

对于多页面或重复交互，开工时先读取现有原始需求版本、设计与实际共享代码，按[需求追踪与共享交互组件](../../docs/lessons/system-impact-v1.md#需求追踪与共享交互组件适用时)补可机读的验收映射和组件/调用者清单；明确共用 token、API、动效及语义不同的返回/关闭/确认契约，以单一实现和有序迁移避免逐页复制。实际用户入口跨页复验，静态表格不证明共用层已接入。

对后端与跨系统业务能力，开工前也按[共用业务能力与接口复用门](../../docs/lessons/system-impact-v1.md#共用业务能力与接口复用门适用时)查现有能力、共同所有者、全部真实调用者、唯一权威状态和授权契约；同语义复用，确有语义或信任边界差异才新增适配器，保留版本和角色兼容。合并前由独立验收者从各受影响真实入口检验，不以接口名称或哈希代替行为。

涉及持久新能力与预览后确认的任务，在设计和分工阶段选择相应的[跨版本拒写](../../docs/lessons/behavior-contracts-v1.md#downgrade-compatibility)与[共享真实可用依据](../../docs/lessons/behavior-contracts-v1.md#shared-readiness-proof)验收门。明确恢复前的版本边界、真实消费端、缓存身份及一次性副作用；不是为没有持久或可用状态变化的简单任务额外加门。

Keep actual project maps, raw requirements, private artifacts and credentials out of a public skill repository. Publish only generic methods and synthetic examples. See the [experience entry](../../docs/lessons/system-impact-v1.md) for the verification scope.
