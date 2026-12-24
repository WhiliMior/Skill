# System impact map template

Use [examples/system-impact.json](../examples/system-impact.json) as the machine-readable starting point. Read [system-impact](../skills/system-impact/SKILL.md) for the workflow.

| Field | Record |
|---|---|
| Goal and scope | User outcome, authorized boundary, non-goals |
| Systems | Stable ID, impact, responsible owner |
| Links | Source → consumer; data/asset contract, version and compatibility, failure handling |
| Coverage | upstream, downstream, entry_ux, data_production, data_consumption, resource_lifecycle, compatibility, failure_rollback, real_journey; each explicitly considered |
| Resources | Stable ID + version contract; system and observable check for each stage: produce, validate, register, preview, acquire, use, persist_restore, failure_recovery. Use a concrete `not_applicable` reason where appropriate; no resources needs a reason |
| Journeys | Real entry, sequence, systems involved, observable outcome, negative test, recovery. For each resource one journey must span all applicable lifecycle system nodes |

A valid structural map is a planning artifact, never proof of truth, actual running behavior or product release. Keep production observations and private project data in the correct authorized project. At acceptance, record the actual candidate SHA/version, entry, actions, observed results, failed/unrun checks, rollback and independent reviewer.

```sh
python3 -B tools/check-system-impact.py path/to/impact-map.json
python3 -B -m unittest discover -s tests -p test_system_impact.py -v
```
