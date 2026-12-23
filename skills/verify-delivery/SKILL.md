---
name: verify-delivery
description: Independently verify a frozen candidate with actual checks and evidence, then gate delivery. Use when accepting software, design assets or release artifacts; do not claim success from producer self-reports.
---

# Verify delivery

Use `tools/skillflow.py` from this repository and the [README](../../README.md) for exact CLI examples.

- Check the actual candidate independently, with the project's real entry point and declared requirements; save evidence of concrete actions, observations and artifact version. Use separate workspace or fresh test state, not the producer's assertion.
- For implemented local adapters, use `record-proof TASK --verifier ID --check CHECK --artifact PATH` for every required check. The ledger rejects producer self-attestation, unsupported arbitrary commands and stale artifact fingerprints. It re-executes checks at `verify TASK --artifact PATH`.
- Missing evidence, wrong output, invalidated candidate or unsupported real verification is a blocker, not a pass. Report checks actually run, failures and anything untested. Don't infer independent identity from role strings or trust a mutable ledger as a cryptographic signature.
- After a fix, freeze the revised artifact and repeat affected verification. Use actual remote tooling to verify publication separately; local state never proves deployment.
- If the delivery mechanism lacks a suitable executable adapter, perform the real project checks and report the scope and limit; propose a trusted adapter rather than inventing a successful check. Do not record fictional evidence.
