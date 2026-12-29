# Continuous delivery checkup and producer closeout

For an authorized ongoing task, keep this record in the actual project, not the public skill repo.

## At each agreed checkup

Use actual task/CI APIs or scheduled events; if a tool cannot schedule, state that limitation. At each due check, ask current owners, reviewers and dependency providers, and update:

| Task ID | Current requirement source/version | Current stage / candidate | Real evidence | Actual completion / before-after / whole journey | Resource/blocked dependency | Next action / owner |
|---|---|---|---|---|---|---|

A task receipt, mockup or passed local check does not by itself justify a finished status. Route blockers to the appropriate owner; track actual state until delivery. For new instructions, preserve the old source and record the superseding version. Keep original user words private, separate from the proposed improvement and observed proof.

## Visible design work (when applicable)

Attach the filled [approved visual design contract](visual-contract.md): exact accepted source and current skill/project receipt at dispatch, early real-consumer self-check, integrated same-candidate real screenshots/recordings and a non-producer's independent side-by-side verdict. Confirm required supported viewport/state and critical CTA coverage; design-review, structural and provider checks cannot replace actual visual evidence. A material unapproved deviation or untested required visual outcome prevents successful closeout. Track the approved replacement source if changed. This is a human gate in addition to the structural checker below.

## Ready and closed are different

Use [examples/delivery-closeout.json](../examples/delivery-closeout.json) for a synthetic structure demonstration. The checker requires a frozen integrated candidate, exact required scope, independent proof and requirement traceability for each task, independently verified integrated experience, and explicit assigned producer acceptance. `ready` records the independently accepted candidate before delivery; `closed` additionally requires the verified actual delivery receipt on that same candidate.

```sh
python3 -B tools/check-delivery-closeout.py examples/delivery-closeout.json
python3 -B -m unittest discover -s tests -p test_delivery_closeout.py -v
```

The check is structural only: an independent responsible person or agent verifies the actual artifact, evidence, identities, current scope, and real integrated user experience. It is not a scheduler, external send operation, cryptographic proof or automatic product acceptance. A canceled/deferred task is not a successful task.
