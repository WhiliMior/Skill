import copy
import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if 'CHECK_CLOSEOUT' not in globals():
    CHECK_CLOSEOUT = runpy.run_path(str(ROOT / 'tools' / 'check-delivery-closeout.py'))['check_closeout']
    EXAMPLE = json.loads((ROOT / 'examples' / 'delivery-closeout.json').read_text(encoding='utf-8'))


class DeliveryCloseoutTests(unittest.TestCase):
    def setUp(self):
        self.plan = copy.deepcopy(EXAMPLE)

    def rejected(self, message):
        self.assertTrue(any(message in e for e in CHECK_CLOSEOUT(self.plan)))

    def test_pass_complete(self):
        self.assertEqual(CHECK_CLOSEOUT(self.plan), [])

    def test_missing_lane(self):
        self.plan['tasks'].pop()
        self.rejected('required scope')

    def test_blocked_lane(self):
        self.plan['tasks'][0]['blockers'] = ['resource unavailable']
        self.rejected('blockers')

    def test_self_review(self):
        task = self.plan['tasks'][0]
        task['proof']['reviewer'] = task['owner']
        self.rejected('independent reviewer')

    def test_stale_lane_proof(self):
        self.plan['tasks'][0]['proof']['candidate_fingerprint'] = 'old'
        self.rejected('stale')

    def test_untraced_requirement(self):
        self.plan['tasks'][0]['requirement_ref'] = ''
        self.rejected('requirement_ref')

    def test_no_experience_evidence(self):
        del self.plan['tasks'][0]['proof']['baseline_comparison']
        self.rejected('baseline_comparison')

    def test_missing_integrated_review(self):
        del self.plan['integrated_review']
        self.rejected('missing integrated review')

    def test_producer_no_joint_accept(self):
        self.plan['producer_decision']['status'] = 'pending'
        self.rejected('explicitly accept')

    def test_wrong_delivery_identity(self):
        self.plan['delivery']['candidate_fingerprint'] = 'different'
        self.rejected('delivered artifact differs')

    def test_ready_before_delivery(self):
        self.plan['phase'] = 'ready'
        del self.plan['delivery']
        self.assertEqual(CHECK_CLOSEOUT(self.plan), [])

    def test_closed_without_delivery_receipt(self):
        del self.plan['delivery']
        self.rejected('receipt')


if __name__ == '__main__':
    unittest.main()
