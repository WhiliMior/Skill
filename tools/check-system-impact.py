#!/usr/bin/env python3
"""Check an impact-map plan's completeness, not its factual truth or actual delivery."""
import argparse
import json
from pathlib import Path

VERSION = 1
STAGES = (
    'produce', 'validate', 'register', 'preview', 'acquire',
    'use', 'persist_restore', 'failure_recovery',
)
COVERAGE = (
    'upstream', 'downstream', 'entry_ux', 'data_production',
    'data_consumption', 'resource_lifecycle', 'compatibility',
    'failure_rollback', 'real_journey',
)


def check_map(plan):
    """Return a list of missing/invalid planning declarations."""
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)
    def has_text(value):
        return isinstance(value, str) and bool(value.strip())

    if not isinstance(plan, dict):
        return ['plan must be an object']
    require(plan.get('schema_version') == VERSION, 'unknown impact-map version')
    require(has_text(plan.get('goal')), 'goal is required')
    require(has_text(plan.get('scope')), 'scope and boundaries are required')
    nodes = plan.get('systems')
    links = plan.get('links')
    if not isinstance(nodes, list) or not nodes:
        return errors + ['systems must be a nonempty list']
    if not isinstance(links, list):
        return errors + ['links must be a list']
    ids = set()
    graph = {}
    for row in nodes:
        if not isinstance(row, dict) or not has_text(row.get('id')):
            errors.append('system id is required')
            continue
        key = row['id']
        require(key not in ids, f'duplicate system: {key}')
        ids.add(key)
        graph.setdefault(key, set())
        require(has_text(row.get('impact')), f'{key}: impact is required')
        require(has_text(row.get('owner')), f'{key}: owner is required')
    for row in links:
        if not isinstance(row, dict):
            errors.append('link must be an object')
            continue
        start, end = row.get('from'), row.get('to')
        if not has_text(start) or not has_text(end) or start not in ids or end not in ids or start == end:
            errors.append('link must join two declared systems')
            continue
        graph[start].add(end)
        graph[end].add(start)
        require(has_text(row.get('contract')), f'{start}->{end}: data/resource contract is required')
        require(has_text(row.get('compatibility')), f'{start}->{end}: compatibility is required')
        require(has_text(row.get('failure')), f'{start}->{end}: failure handling is required')
    if ids:
        seen = set()
        pending = [next(iter(ids))]
        while pending:
            key = pending.pop()
            if key not in seen:
                seen.add(key)
                pending.extend(graph[key] - seen)
        require(seen == ids, 'one or more impacted systems have no declared relationship')
    coverage = plan.get('coverage')
    if not isinstance(coverage, dict):
        return errors + ['coverage is required']
    for name in COVERAGE:
        require(has_text(coverage.get(name)), f'coverage.{name}: state impact or reason not applicable')

    journeys = plan.get('journeys')
    valid_journeys = []
    if not isinstance(journeys, list) or not journeys:
        errors.append('at least one real-entry acceptance journey is required')
        journeys = []
    for j, row in enumerate(journeys):
        if not isinstance(row, dict):
            errors.append(f'journey {j}: expected object')
            continue
        for field in ('entry', 'actions', 'observable', 'failure_test', 'recovery'):
            require(has_text(row.get(field)), f'journey {j}: {field} is required')
        path = row.get('systems')
        if not isinstance(path, list) or not path or any(not has_text(key) or key not in ids for key in path):
            errors.append(f'journey {j}: declare its actual system path')
            continue
        valid_journeys.append(set(path))
    visited = set().union(*valid_journeys) if valid_journeys else set()
    require(visited == ids, 'real-entry journey plan does not cover every impacted system')

    resources = plan.get('resources')
    if not isinstance(resources, list):
        return errors + ['resources must be an array (empty only with a reason)']
    if not resources:
        require(has_text(plan.get('no_resources_reason')), 'no resources: explain why')
    resource_ids = set()
    for i, row in enumerate(resources):
        if not isinstance(row, dict) or not has_text(row.get('id')):
            errors.append(f'resource {i}: stable id is required')
            continue
        rid = row['id']
        require(rid not in resource_ids, f'{rid}: duplicate resource')
        resource_ids.add(rid)
        require(has_text(row.get('version_contract')), f'{rid}: version contract is required')
        stages = row.get('stages')
        if not isinstance(stages, dict):
            errors.append(f'{rid}: lifecycle stages are required')
            continue
        on_path = set()
        for stage in STAGES:
            item = stages.get(stage)
            if not isinstance(item, dict):
                errors.append(f'{rid}: missing lifecycle stage {stage}')
                continue
            if set(item) == {'not_applicable'} and has_text(item['not_applicable']):
                continue
            key = item.get('system')
            if not has_text(key) or key not in ids or not has_text(item.get('check')):
                errors.append(f'{rid}/{stage}: declare system and observable check, or reason not applicable')
                continue
            on_path.add(key)
        if on_path:
            require(any(on_path <= path for path in valid_journeys),
                    f'{rid}: a complete lifecycle journey must cover all declared stages')
        else:
            errors.append(f'{rid}: no applicable lifecycle stage; omit resource and explain why')
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    args = parser.parse_args(argv)
    try:
        plan = json.loads(args.plan.read_text(encoding='utf-8'))
        errors = check_map(plan)
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    if errors:
        print('PLAN INCOMPLETE')
        for error in errors:
            print('-', error)
        return 2
    print('PLAN STRUCTURE COMPLETE; factual review and real product acceptance still required')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
