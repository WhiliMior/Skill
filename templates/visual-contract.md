# Approved visual design contract — task handoff and acceptance

Use for tasks changing an existing visible UI, scene, rendered asset or motion with a specified reference or accepted design. Keep the filled record, source images and captures in the authorized project. This template is a human verification contract, not an automated visual comparator.

## Kickoff — coordinator and recipient
- Requirement and current project guidance: exact private references and revisions; user outcome and scope.
- Relevant skill receipt: current authorized source revision, relevant skill/lesson path(s), concrete requirements applied to this task; recipient confirms actual read of those versions and the project requirements before production. If remote cannot be read, record the available verified revision and unresolved difference; do not assert current synchronization.
- Design source decision: exact approved/or otherwise authorized image, frame, motion/state board, version and original dimensions; persistent identifier or hash; approval or delegated design decision and its scope; obsolete alternatives and actual supersession. Separate illustrative content from required visual/behavioral features. If sources conflict or design approval is pending, stop only the affected production and resolve the design decision. Do not use an unapproved alternate, a verbal style summary or a new mockup as the agreed source.
- Map required screens and states: each decision has expected hierarchy, visible resources, content density, layout, system-specific labels, interaction and motion/CTA, viewport and entry. Include short/portrait and wide viewport(s) if supported; use the actual supported size(s). Mark allowed adaptive differences and necessary deviations.
- UI copy hierarchy (where applicable): identify the title, object/subtitle, detailed semantic groups, essential state/result and actual action; remove nonessential repeated or internal descriptions. Follow [the copy and line-break guideline](../docs/lessons/visual-acceptance-v1.md#ui-文案按语义分层与换行设计准则). Review actual wrapped text, necessary warnings, supported localizations and viewports, accessible names/focus and action meaning, not merely separator characters.
- Producer receipt: has actually opened the source and named distinct concrete design decisions, confirmed the task/branch/frozen baseline, scope and resource dependencies; no new design selection or hidden replacement.

| Decision ID | Source frame/dimensions | Required outcome and permitted adaptations | Real entry and state, viewport | Resource/consumer dependency |
|---|---|---|---|---|
| D01 | | | | |

Where a substantive redesign would change a source the user has expressly chosen or requires to review first, submit a comparison and obtain the required decision before implementation; authorized routine adaptations and corrections stay autonomous. Preserve the old and new source and update the decision list and affected checks; never confuse an internal design review with user approval.

## First runnable slice — producer
- Render through the actual product at the intended consumer. Show success with the actual visible asset (not description text in the asset area), loading, missing/unavailable, and error/retry states as applicable. Distinguish controlled assets/model responses from real generated ones.
- Capture actual entry, first viewport, choices/switching, every required primary CTA and navigation, layout overflow and relevant transitions. Run on the declared viewports. Keep source and actual capture side by side at equivalent aspect/size. Preserve originals/capture metadata. For motion also retain the ordered original frames or original recording. Never treat a source image inserted into a demo as product pixels.
- Check required resource identity and semantic relation; input-to-asset-to-display must be evidenced, and failure must preserve honest visible status, without disguised placeholders/false success or harmful duplicate actions.
- Fix obvious deviations before transferring to the integrator. A model/layout simulation or DOM/HTTP pass is functional evidence only.

## Frozen integrator and independent reviewer
Candidate identity, producer/integration receipt, actual launch/entry and isolated test state; source revision (unchanged or approved superseding link); independent reviewer identity, render/record metadata (actual app, viewport, candidate and state), captured screenshots/recording. Review source and actual captures independently; rerun the real entry. Compare without the producer's verdict. Do not annotate the original into an alleged runtime screenshot or let a beautiful mockup count as shipped pixels.

| Decision ID | Candidate/state/viewport | Actual screenshot or video timestamp (source alongside) | Concrete comparison / interaction result | Pass / fail / blocked / untested | Owner, follow-up |
|---|---|---|---|---|---|
| D01 | | | | | |

For each required size/state, record what was actually seen and done, including true first screen, asset-present success, loading, unavailable/missing, failure and all critical actions (as applicable). Functional, visual and provider/asset provenance verdicts are independent; pass requires all applicable required contracts on that frozen current version. Re-review any changed candidate at its affected visual and integration scopes. Missing visual verification or unexplained material deviation is HOLD for product acceptance/merge; do not label it as complete. Internal checkpoints may remain isolated and labeled. No unapproved device or external service use to clear an acceptance gate.

## Outcome
- Demonstrated visual decisions:
- Remaining failures / missing evidence / actual scope:
- Superseding decisions (if any) and responsible approver:
- Independent QA gate and integration closeout:
