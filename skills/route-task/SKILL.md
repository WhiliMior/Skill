---
name: route-task
description: Define and hand off a complex agent task with scoped work, explicit dependencies, deliverables, acceptance and independent verification. Use for multi-agent design, production, bugfix or release work; skip needless splitting of simple requests.
---

# Route task

Use the repository's `tools/skillflow.py` and task schema in `../../README.md` (or the available checkout path). Do not assume tool availability from this instruction: check the execution environment and actual tool.

1. Identify the user outcome, authorized environment/changes, artifacts, dependencies and observable acceptance. Read existing project guidance and mature references before design; use competitive small prototypes only for high-cost decisions.
2. Write a small typed task card (see `../../examples/task.json`). Choose the matching route, producer and checks. Only use a built-in check when it observes what matters; if unsupported, plan the real project verification separately rather than substitute a file existence check.
3. Open the card and start production with the CLI. Allocate independent tasks by artifact boundary and keep an independent verifier available; coordinator tracks capacity and communication, not specific production. No overlapping writes.
4. Request the actual artifact and proof at handoff. Call `ready` only with a frozen candidate; verify dependencies from the real artifact, not a status message. Use the native platform task mechanism for actual scheduling and keep its receipt. A local event or card does not automatically dispatch anything.
5. Preserve user intent and authorization. If work is blocked, record the blocker and possible alternatives; distinguish an unavailable capability from a failed check.

Use `verify-delivery` for acceptance, and `left-shift` to turn repeated errors into checked experience.
