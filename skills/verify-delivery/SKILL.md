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

## Multi-lane product closeout

- The coordinating producer governs the complete deliverable, not just the number of returned tasks. Keep the approved original requirement/version linked in each private task card. Verify what was realized, whether the actual experience improved under the same comparison conditions, and whether the complete user journey works across affected systems. Pursue worthwhile polish within the authorized scope, not feature creep.
- Every required lane must have real independent proof against the current integrated candidate. A pass on a prior artifact, a blocked verifier, a design illustration or a production self-report does not clear the lane. Review evidence and record actual pass/fail/not-run; scope changes need a separately traceable decision, not a hidden omission.
- An independent integrated reviewer exercises the real end-to-end entry point. The assigned coordinating producer, separate from production owners, makes the overall go/no-go decision on that same exact candidate from the evidence and actual outcome. If anything fails, route the correction to its owner, freeze the revision, and reverify affected checks before delivery.
- Check [delivery closeout](../../templates/delivery-checkup.md) with `python3 -B tools/check-delivery-closeout.py <private-closeout.json>` when available. This is an additional declaration-completeness gate, not identity verification or proof of real observations. Ready for delivery and actual delivery are distinct; close only after actual verified receipt (or an explicit user stop, recorded as such, not as success).

For scoped selection, versioned artifacts, readiness-dependent transactions, or rendered rigs, use the relevant [behavioral probes](../../docs/lessons/behavior-contracts-v1.md). The fixtures do not replace actual product tests.

对于异步导航、转场及触发外部供应方的交互，按[导航完成不等于交互可用](../../docs/lessons/behavior-contracts-v1.md#interaction-readiness)从真实入口验证就绪、实际点击、请求／响应和业务状态；无请求不得误判为供应方失败。

For visible interactions and continuous rendered output, apply [separate visual acceptance](../../docs/lessons/visual-acceptance-v1.md) where relevant. An accepted route or correct business state alone does not clear a visual defect; the synthetic example is not a measurement of a user device or a universal frame threshold.
