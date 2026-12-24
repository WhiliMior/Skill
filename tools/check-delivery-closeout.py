#!/usr/bin/env python3
"""Validate declarations for a multi-task delivery; never replace real verification."""
import argparse
import json
from pathlib import Path


def check_closeout(plan):
    errors = []
    def need(ok, message):
        if not ok:
            errors.append(message)
    def text(value):
        return isinstance(value, str) and bool(value.strip())

    if not isinstance(plan, dict):
        return ['closeout must be an object']
    need(plan.get('schema_version') == 1, 'unknown schema version')
    phase = plan.get('phase')
    need(phase in ('ready', 'closed'), 'phase must be ready or closed')
    candidate = plan.get('candidate_fingerprint')
    coordinator = plan.get('producer')
    need(text(candidate), 'final frozen candidate fingerprint required')
    need(text(coordinator), 'assigned coordinating producer required')
    need(plan.get('blockers') == [], 'unresolved or undeclared blockers')
    required = plan.get('required_task_ids')
    lanes = plan.get('tasks')
    if not isinstance(required, list) or not required or any(not text(x) for x in required):
        return errors + ['required scope must list task IDs']
    need(len(set(required)) == len(required), 'duplicate required task ID')
    if not isinstance(lanes, list):
        return errors + ['tasks must be a list']
    observed = set()
    owners = set()
    for task in lanes:
        if not isinstance(task, dict) or not text(task.get('id')):
            errors.append('invalid task ID')
            continue
        tid = task['id']
        need(tid not in observed, f'{tid}: duplicate task record')
        observed.add(tid)
        owner = task.get('owner')
        need(text(owner), f'{tid}: owner required')
        if text(owner):
            owners.add(owner)
        need(owner != coordinator, f'{tid}: coordinating producer must not self-accept own production')
        for field in ('requirement_ref', 'current_requirement_version', 'experience_intent'):
            need(text(task.get(field)), f'{tid}: {field} required')
        need(task.get('status') == 'independent-pass', f'{tid}: not independently accepted')
        need(task.get('blockers') == [], f'{tid}: unresolved or undeclared blockers')
        proof = task.get('proof')
        if not isinstance(proof, dict):
            errors.append(f'{tid}: missing independent proof')
            continue
        need(proof.get('candidate_fingerprint') == candidate, f'{tid}: stale or different candidate')
        reviewer = proof.get('reviewer')
        need(text(reviewer) and reviewer != owner, f'{tid}: independent reviewer required')
        for field in ('entry', 'evidence_ref', 'requirement_outcome',
                      'baseline_comparison', 'whole_journey_and_experience'):
            need(text(proof.get(field)), f'{tid}: proof.{field} required')
        need(proof.get('required_checks') == 'pass', f'{tid}: required checks unresolved or failed')
    need(observed == set(required), 'task records do not exactly cover required scope')

    final = plan.get('integrated_review')
    if not isinstance(final, dict):
        return errors + ['missing integrated review']
    reviewer = final.get('reviewer')
    need(text(reviewer) and reviewer not in owners and reviewer != coordinator,
         'integrated reviewer must be separate from production owners and producer')
    need(final.get('candidate_fingerprint') == candidate, 'integrated review is stale')
    need(final.get('status') == 'pass', 'integrated review did not pass')
    need(text(final.get('evidence_ref')) and text(final.get('real_journey')),
         'integrated evidence and actual journey required')
    decision = plan.get('producer_decision')
    if not isinstance(decision, dict):
        return errors + ['producer decision required']
    need(decision.get('by') == coordinator, 'assigned producer must issue final decision')
    need(decision.get('candidate_fingerprint') == candidate, 'producer decision is stale')
    need(decision.get('status') == 'accept' and text(decision.get('rationale')),
         'producer must explicitly accept with reasons')
    if phase == 'closed':
        delivery = plan.get('delivery')
        if not isinstance(delivery, dict):
            errors.append('closed requires real delivery receipt')
        else:
            need(delivery.get('candidate_fingerprint') == candidate,
                 'delivered artifact differs from accepted candidate')
            need(text(delivery.get('receipt')) and delivery.get('status') == 'verified',
                 'closed requires verified delivery receipt')
    return errors


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('record', type=Path)
    args = p.parse_args(argv)
    try:
        plan = json.loads(args.record.read_text(encoding='utf-8'))
        errors = check_closeout(plan)
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    if errors:
        print('DECLARED CLOSEOUT INCOMPLETE')
        for issue in errors:
            print('-', issue)
        return 2
    print('CLOSEOUT STRUCTURE COMPLETE; independently verify identities, evidence and actual delivery')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
