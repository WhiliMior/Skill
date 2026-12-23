---
name: left-shift
description: Convert explicit remembered rules and repeated corrections into testable lesson candidates, evaluate positive and negative examples, and retain verified improvements without blindly accumulating instructions.
---

# Left Shift

Use the repository's [README](../../README.md) for `learn` and `promote` CLI entry points.

1. Classify the specific error and context; identify a stable category and unique feedback event. Count distinct instances only. Explicit instructions to remember create a candidate on the first event; otherwise the third similar event qualifies.
2. Capture a narrow correction, a counterexample, and an observable check. Prefer a mechanical check where appropriate. Don't universalize project-specific cases or silently rewrite the user's rules.
3. Freeze two independently checked fixture tasks using the same check definition: normal example that passes and fault example that fails. The `promote` gate requires current evidence and replays the adapter checks. Keep check version and artifact fingerprints.
4. Compare old/new procedures on the same inputs and predeclared criteria, with held-out examples where possible. Distinguish a controlled synthetic experiment from model A/B and from production measurements. Track wrong passes, wrong failures and reproducibility.
5. A promoted local candidate is not a changed global instruction or remote publication. Apply only within existing task authorization, with rollback and independent evidence; keep private cases out of a public skill library.

Keep corrections minimal and testable. A useful rule should prevent the failure without adding irrelevant steps to unrelated tasks.
