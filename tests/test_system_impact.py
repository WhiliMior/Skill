import copy
import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if 'CHECK_MAP' not in globals():
    CHECK_MAP = runpy.run_path(str(ROOT / 'tools' / 'check-system-impact.py'))['check_map']
    EXAMPLE = json.loads((ROOT / 'examples' / 'system-impact.json').read_text(encoding='utf-8'))


class SystemImpactTests(unittest.TestCase):
    def setUp(self):
        self.plan = copy.deepcopy(EXAMPLE)

    def test_complete_lifecycle_passes(self):
        self.assertEqual(CHECK_MAP(self.plan), [])

    def test_omitted_preview_fails(self):
        self.plan['resources'][0]['stages'].pop('preview')
        self.assertTrue(any('preview' in e for e in CHECK_MAP(self.plan)))

    def test_isolated_downstream_fails(self):
        self.plan['links'].pop()
        self.assertTrue(any('relationship' in e for e in CHECK_MAP(self.plan)))

    def test_missing_use_and_restore_fails(self):
        stages = self.plan['resources'][0]['stages']
        del stages['use'], stages['persist_restore']
        errors = CHECK_MAP(self.plan)
        self.assertTrue(any('use' in e for e in errors))
        self.assertTrue(any('persist_restore' in e for e in errors))

    def test_no_actual_entry_plan_fails(self):
        self.plan['journeys'][0]['entry'] = ''
        self.assertTrue(any('entry' in e for e in CHECK_MAP(self.plan)))

    def test_split_lifecycle_without_complete_journey_fails(self):
        journey = self.plan['journeys'][0]
        journey['systems'] = ['asset', 'catalog']
        self.plan['journeys'].append({**journey, 'systems': ['ownership', 'viewer']})
        self.assertTrue(any('complete lifecycle journey' in e for e in CHECK_MAP(self.plan)))

    def test_reasoned_not_applicable_passes(self):
        self.plan['resources'][0]['stages']['preview'] = {
            'not_applicable': 'The resource is private processing input and not shown to the user.'
        }
        self.assertEqual(CHECK_MAP(self.plan), [])

    def test_blank_not_applicable_fails(self):
        self.plan['resources'][0]['stages']['preview'] = {'not_applicable': ''}
        self.assertTrue(any('preview' in e for e in CHECK_MAP(self.plan)))

    def test_duplicate_id_fails(self):
        self.plan['systems'].append(copy.deepcopy(self.plan['systems'][0]))
        self.assertTrue(any('duplicate system' in e for e in CHECK_MAP(self.plan)))

    def test_unknown_lifecycle_system_fails(self):
        self.plan['resources'][0]['stages']['use']['system'] = 'unknown'
        self.assertTrue(any('use' in e for e in CHECK_MAP(self.plan)))

    def test_small_single_system_change_without_resource_passes(self):
        self.plan['systems'] = [{'id': 'output', 'impact': 'Correct output punctuation', 'owner': 'editor'}]
        self.plan['links'] = []
        self.plan['resources'] = []
        self.plan['no_resources_reason'] = 'No data or assets changed.'
        self.plan['journeys'][0]['systems'] = ['output']
        self.plan['journeys'][0]['entry'] = 'Open the actual corrected output.'
        self.plan['coverage'] = {key: 'The single output is checked; no other dependencies.' for key in self.plan['coverage']}
        self.assertEqual(CHECK_MAP(self.plan), [])


if __name__ == '__main__':
    unittest.main()
