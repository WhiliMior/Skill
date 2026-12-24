---
name: route-task
description: Define and hand off a complex agent task with scoped work, explicit dependencies, deliverables, acceptance and independent verification. Use for multi-agent design, production, bugfix or release work; skip needless splitting of simple requests.
---

# Route task

Use the repository's `tools/skillflow.py` and task schema in `../../README.md` (or the available checkout path). Do not assume tool availability from this instruction: check the execution environment and actual tool.

1. Identify the user outcome, authorized environment/changes, artifacts, dependencies and observable acceptance. Before splitting any new or changed requirement, trace the whole-product impact using [system-impact](../system-impact/SKILL.md): upstream/downstream, actual entry, resource and data production/consumption, compatibility, failure/rollback and complete real-entry acceptance; use a concise map for a verified single-system edit. Read existing project guidance and mature references before design; use competitive small prototypes only for high-cost decisions.
2. Write a small typed task card (see `../../examples/task.json`). Choose the matching route, producer and checks. Only use a built-in check when it observes what matters; if unsupported, plan the real project verification separately rather than substitute a file existence check.
3. For an authorized end-to-end task, continue autonomously from plan through implementation, independent verification, rework and delivery; routine choices and phase transitions are not approval gates. For a standalone plan-only request, deliver the plan without starting production. Open the card and use the CLI to track the authorized stages. Allocate nonoverlapping artifacts, retain an independent verifier, and have the coordinator assign a repository or project specialist when a worker needs missing project context; resolve reversible blockers locally.
4. Request the actual artifact and proof at handoff. Call `ready` only with a frozen candidate; verify dependencies from the real artifact, not a status message. Use the native platform task mechanism for actual scheduling and keep its receipt. A local event or card does not automatically dispatch anything.
5. Preserve user intent and authorization. Ask for a decision only on a genuinely new permission, unapproved expense, or consequential change outside the task's approved scope; continue independent authorized work. If a blocker remains, record it and alternatives, distinguishing unavailable capability from a failed check.

Use `verify-delivery` for acceptance, and `left-shift` to turn repeated errors into checked experience.
